# primo
Type 1000000007 into primo and it tells you in a blink that the number is prime; type 600851475143 and it answers 71 x 839 x 1471 x 6857.

It is a one-window Python tool for the small arithmetic questions that come up around prime numbers, and it stays out of your way. There is one box for a number, one pair of boxes for a range, an output pane, and a history strip on the right.

## What you can do with it

**Check and factor.** Enter a whole number and press Enter. primo says whether it is prime. If it is composite, you get the complete factorization written with exponents, for example `360 = 2^3 x 3^2 x 5`, plus a count of prime factors with and without multiplicity.

**Find the neighbours.** "Next prime" returns the smallest prime strictly greater than your number. "Previous prime" returns the largest prime strictly smaller. Asking for the prime before 2 gives a polite message, because there isn't one.

**List a range.** Fill in a start and an end, press "List primes", and primo sieves the interval and prints every prime in it, along with a count. Sieving is the one operation that can get heavy, so it is capped (see Limits below).

**Look back.** Every action is added to a history list that keeps the 25 most recent entries. Double-click one and its input is put back in the matching box, ready to run again or tweak.

## How it works under the hood

Nothing here needs a third-party package. The interesting parts are small:

- Primality uses Miller-Rabin with the first twelve primes as witnesses. That set is proven deterministic well beyond the 10^18 ceiling, so there are no "probably prime" answers.
- Factoring strips the primes up to 37 by trial division, then hands what is left to Pollard's rho, testing each piece for primality before splitting it further.
- Range listing is a segmented sieve of Eratosthenes. It marks multiples of every prime up to the square root of the upper bound inside a byte array that covers only your interval, so a window near 10^12 costs about as much as one near 1000.
- Next and previous prime walk outward from the number and test each candidate. Prime gaps in this range are short, so this is instant.

## Install and run

You need Python 3.8 or newer with tkinter available. The python.org builds for Windows and macOS already bundle tkinter. On Debian or Ubuntu run `sudo apt install python3-tk` if the import fails.

From source:

```
python3 app.py
```

From a release bundle:

```
python3 primo.pyz
```

There is nothing to install and nothing to configure.

## Keyboard shortcuts

| Keys | Action |
| --- | --- |
| Enter (in the number box) | Check the number and factor it |
| Ctrl+N | Next prime after the number |
| Ctrl+P | Previous prime before the number |
| Ctrl+R | List primes in the range boxes |
| Ctrl+L | Jump to the number box and select its text |
| F6 | Clear history (asks first) |
| Ctrl+Q | Quit |
| Enter or double-click in the history list | Reload that entry's input |

On macOS, use Control, not Command, for the Ctrl shortcuts above.

## Where your data lives

Only the history is stored, as a small JSON file:

- macOS and Linux: `~/.config/primo/history.json`
- Windows: `%APPDATA%\primo\history.json`

The folder is created the first time something is saved. If the file is damaged or edited by hand into something unreadable, primo starts with an empty history instead of failing. Delete the file, or press F6, to wipe it.

## Limits

These are deliberate, not bugs:

- Numbers for checking, factoring and neighbour search go up to 10^18 (one quintillion).
- Range listing accepts endpoints up to 10^12, and the interval may span at most 2,000,000 numbers.
- Only the first 5,000 primes of a range are printed. The count at the top is always the full count, and a line at the bottom says how many were left out.
- Input must be digits. Commas and underscores are stripped, so `1,000,000` works, but negatives, decimals and exponent notation such as `1e9` are rejected with a message.
- Factoring is fast for almost everything in range. A product of two large primes close to 10^9 each takes a moment, because Pollard's rho has to do real work. The window may freeze briefly while that happens, since the work is done on the interface thread.
- The output pane is plain text. You can select and copy from it, but there is no export button.

## FAQ

**Is 1 prime?** No. primo reports 0 and 1 as neither prime nor composite and does not try to factor them.

**Why does the factor line say "x" and not a times sign?** So the text pastes cleanly into anything, including terminals and spreadsheets.

**Can I factor a 40-digit number?** Not in this version. The ceiling keeps the answers instant and exact. A general-purpose factoring tool is a different project.

**Why did my range request get refused?** Either the end is below the start, the end is above 10^12, or the interval has more than 2,000,000 numbers. The message in the output pane names which.

**Does history grow forever?** No, it holds the latest 25 entries.

**Does it phone home or need a network?** No. It reads and writes one file in your config folder, and that is all.

## Roadmap

Things I would like to add, in rough order:

1. Run long computations off the interface thread so the window stays responsive.
2. Copy-to-clipboard and save-to-file for range results.
3. Twin primes, prime gaps and nth-prime lookups.
4. Divisor list and totient for the number being inspected.
5. A light and dark theme switch.

## License

MIT, see LICENSE.
