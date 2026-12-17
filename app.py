#!/usr/bin/env python3
"""primo: check primes, factor numbers, list prime ranges, find neighbours."""
import json
import math
import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

MAX_N = 10 ** 18          # largest number accepted for check/factor/next/prev
MAX_RANGE_HI = 10 ** 12   # upper bound for range listing
MAX_SPAN = 2_000_000      # widest range we will sieve
MAX_SHOWN = 5000          # primes printed before truncating the display
HISTORY_LIMIT = 25
SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def config_dir():
    if sys.platform.startswith("win"):
        return os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "primo")
    return os.path.join(os.path.expanduser("~"), ".config", "primo")


def is_prime(n):
    """Deterministic Miller-Rabin; the first 12 primes are exact below 3.3e24."""
    if n < 2:
        return False
    for p in SMALL_PRIMES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in SMALL_PRIMES:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard_rho(n):
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        x = y = 2
        d = 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = math.gcd(abs(x - y), n)
        if d != n:
            return d
        c += 1


def factorize(n):
    """Return {prime: exponent} for n >= 2."""
    out = {}
    for p in SMALL_PRIMES:
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            out[m] = out.get(m, 0) + 1
            continue
        d = pollard_rho(m)
        stack.extend((d, m // d))
    return dict(sorted(out.items()))


def next_prime(n):
    n += 1
    while not is_prime(n):
        n += 1
    return n


def prev_prime(n):
    """Largest prime below n, or None if there is none."""
    n -= 1
    while n >= 2:
        if is_prime(n):
            return n
        n -= 1
    return None


def primes_in_range(lo, hi):
    """Segmented sieve of Eratosthenes over [lo, hi]."""
    lo = max(lo, 2)
    if hi < lo:
        return []
    root = math.isqrt(hi)
    seg = bytearray([1]) * (hi - lo + 1)
    base = bytearray([1]) * (root + 1)
    for p in range(2, root + 1):
        if not base[p]:
            continue
        base[p * p::p] = bytearray(len(range(p * p, root + 1, p)))
        start = max(p * p, ((lo + p - 1) // p) * p)
        seg[start - lo::p] = bytearray(len(range(start - lo, hi - lo + 1, p)))
    return [lo + i for i, f in enumerate(seg) if f]


def parse_int(text, label, low=0, high=MAX_N):
    text = text.replace(",", "").replace("_", "").strip()
    if not text.isdigit():
        raise ValueError("%s must be a whole number (digits only)." % label)
    v = int(text)
    if not low <= v <= high:
        raise ValueError("%s must be between %s and %s." % (label, format(low, ","), format(high, ",")))
    return v


def fmt_factors(f):
    return " x ".join(str(p) if e == 1 else "%d^%d" % (p, e) for p, e in f.items())


class Primo(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("primo")
        self.minsize(560, 460)
        self.path = os.path.join(config_dir(), "history.json")
        self.history = self.load_history()
        self.build()
        self.refresh_history()
        self.focus_number()

    def build(self):
        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")
        ttk.Label(top, text="Number").grid(row=0, column=0, sticky="w")
        self.n_var = tk.StringVar()
        self.entry = ttk.Entry(top, textvariable=self.n_var, width=28)
        self.entry.grid(row=0, column=1, padx=6, sticky="we")
        ttk.Button(top, text="Analyze", command=self.analyze).grid(row=0, column=2)
        ttk.Button(top, text="Next prime", command=lambda: self.neighbour(1)).grid(row=0, column=3, padx=4)
        ttk.Button(top, text="Previous prime", command=lambda: self.neighbour(-1)).grid(row=0, column=4)
        ttk.Label(top, text="Range").grid(row=1, column=0, sticky="w", pady=(8, 0))
        rng = ttk.Frame(top)
        rng.grid(row=1, column=1, columnspan=3, sticky="w", pady=(8, 0), padx=6)
        self.lo_var, self.hi_var = tk.StringVar(), tk.StringVar()
        ttk.Entry(rng, textvariable=self.lo_var, width=13).pack(side="left")
        ttk.Label(rng, text=" to ").pack(side="left")
        ttk.Entry(rng, textvariable=self.hi_var, width=13).pack(side="left")
        ttk.Button(rng, text="List primes", command=self.do_range).pack(side="left", padx=6)
        top.columnconfigure(1, weight=1)
        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, padx=10, pady=(0, 6))
        right = ttk.Frame(body)
        right.pack(side="right", fill="y", padx=(8, 0))
        self.out = tk.Text(body, wrap="word", height=14, width=50, state="disabled", font=("TkFixedFont", 11))
        self.out.pack(side="left", fill="both", expand=True)
        ttk.Label(right, text="History (double-click to reuse)").pack(anchor="w")
        self.hist = tk.Listbox(right, width=26, activestyle="none")
        self.hist.pack(fill="both", expand=True)
        for seq in ("<Double-Button-1>", "<Return>"):
            self.hist.bind(seq, self.reuse)
        self.status = tk.StringVar(value="Type a number and press Enter.")
        ttk.Label(self, textvariable=self.status, padding=(10, 0, 10, 8)).pack(fill="x")
        self.entry.bind("<Return>", lambda e: self.analyze())
        keys = {"n": lambda: self.neighbour(1), "p": lambda: self.neighbour(-1), "r": self.do_range,
                "l": self.focus_number, "q": self.destroy}
        for key, fn in keys.items():
            self.bind("<Control-%s>" % key, lambda e, fn=fn: fn())
        self.bind("<F6>", lambda e: self.clear_history())

    def focus_number(self):
        self.entry.focus_set()
        self.entry.select_range(0, "end")

    def show(self, text):
        self.out.configure(state="normal")
        self.out.replace("1.0", "end", text)
        self.out.configure(state="disabled")

    def error(self, msg):
        self.status.set(msg)
        self.show(msg)

    def get_n(self):
        try:
            return parse_int(self.n_var.get(), "Number")
        except ValueError as exc:
            self.error(str(exc))

    def analyze(self):
        n = self.get_n()
        if n is None:
            return
        if n < 2:
            self.show("%d is not prime and has no prime factorization." % n)
            self.record("%d: neither" % n, n)
        elif is_prime(n):
            self.show("%s is prime." % format(n, ","))
            self.record("%d: prime" % n, n)
        else:
            f = factorize(n)
            self.show("%s is composite.\n\n%d = %s\n\n%d prime factors with multiplicity, %d distinct."
                      % (format(n, ","), n, fmt_factors(f), sum(f.values()), len(f)))
            self.record("%d = %s" % (n, fmt_factors(f)), n)
        self.status.set("Done.")

    def neighbour(self, step):
        n = self.get_n()
        if n is None:
            return
        p = next_prime(n) if step > 0 else prev_prime(n)
        if p is None:
            return self.error("There is no prime below %d." % n)
        word = "next" if step > 0 else "prev"
        self.show("%s prime of %s:\n\n%s" % (word.capitalize(), format(n, ","), format(p, ",")))
        self.record("%s(%d) = %d" % (word, n, p), n)
        self.status.set("Done.")

    def do_range(self):
        try:
            lo = parse_int(self.lo_var.get(), "Range start", 0, MAX_RANGE_HI)
            hi = parse_int(self.hi_var.get(), "Range end", 0, MAX_RANGE_HI)
            if hi < lo:
                raise ValueError("Range end must not be below the start.")
            if hi - lo + 1 > MAX_SPAN:
                raise ValueError("Range too wide: at most %s numbers at a time." % format(MAX_SPAN, ","))
        except ValueError as exc:
            return self.error(str(exc))
        ps = primes_in_range(lo, hi)
        shown = ps[:MAX_SHOWN]
        more = "\n\n... %d more not shown." % (len(ps) - MAX_SHOWN) if len(ps) > MAX_SHOWN else ""
        self.show("%d prime(s) in [%s, %s]\n\n%s%s" % (len(ps), format(lo, ","), format(hi, ","),
                                                      ", ".join(map(str, shown)), more))
        self.record("[%d, %d]: %d primes" % (lo, hi, len(ps)), None, (lo, hi))
        self.status.set("Done.")

    def record(self, label, n, rng=None):
        self.history = ([{"label": label, "n": n, "range": rng}] + self.history)[:HISTORY_LIMIT]
        self.refresh_history()
        self.save_history()

    def refresh_history(self):
        self.hist.delete(0, "end")
        for item in self.history:
            self.hist.insert("end", item["label"])

    def reuse(self, _event=None):
        sel = self.hist.curselection()
        if not sel:
            return
        item = self.history[sel[0]]
        if item.get("range"):
            self.lo_var.set(str(item["range"][0])), self.hi_var.set(str(item["range"][1]))
        elif item.get("n") is not None:
            self.n_var.set(str(item["n"]))
        self.entry.focus_set()

    def clear_history(self):
        if self.history and messagebox.askyesno("primo", "Clear all history?"):
            self.history = []
            self.refresh_history()
            self.save_history()

    def load_history(self):
        try:
            with open(self.path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            return [h for h in data if isinstance(h, dict) and isinstance(h.get("label"), str)][:HISTORY_LIMIT]
        except (OSError, ValueError, TypeError):
            return []

    def save_history(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as fh:
                json.dump(self.history, fh)
        except OSError:
            self.status.set("Could not save history.")


def main():
    Primo().mainloop()


if __name__ == "__main__":
    main()
