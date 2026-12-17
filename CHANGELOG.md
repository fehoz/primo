# Changelog

## v0.1.0 - 2026-12-17

First release.

- Primality check for whole numbers up to 10^18, using deterministic Miller-Rabin.
- Prime factorization with exponents (trial division on small primes, Pollard's rho for the rest).
- Range listing with a segmented sieve of Eratosthenes: upper bound 10^12, at most 2,000,000 numbers per request, first 5,000 primes displayed.
- Next prime and previous prime for any accepted number.
- History of the last 25 actions, saved as JSON in `~/.config/primo/history.json` (`%APPDATA%\primo` on Windows); double-click an entry to reload its input.
- Keyboard shortcuts: Enter, Ctrl+N, Ctrl+P, Ctrl+R, Ctrl+L, F6, Ctrl+Q.
- Input validation with plain-language messages instead of crashes; thousands separators (commas, underscores) are accepted.
