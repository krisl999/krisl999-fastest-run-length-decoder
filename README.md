# Fastest Run-Length Decoder in Python 3.13

[![make.fun · u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/krisl999/krisl999-fastest-run-length-decoder/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/krisl999/krisl999-fastest-run-length-decoder/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

Reads one line of run-length encoded pairs (a lowercase ASCII letter
`a-z` followed by a positive decimal count, e.g. `a3b2c1`) from standard
input and writes the decoded string (`aaabbc`) to standard output.
Standard library only, offline, Python 3.13.

## Run it

```sh
echo a3b2c1 | python3 main.py
# aaabbc
```

## How it works

`main.py` picks one of three paths by input shape, keeping every
per-pair step inside C loops (`bytes.translate`, `map`, `bytes.join`)
instead of a Python-level scan:

1. **Single-digit counts** (the shape check is a `bytes.translate`
   normalisation plus a memcmp, no regex): the input is viewed as an
   `array('H')` of little-endian uint16s, each holding one
   (letter, digit) pair, and each pair expands through a prebuilt
   260-entry table via `map(dict.__getitem__, ...)`.
2. **Large multi-digit inputs** (>150,000 bytes): a regex scan cuts the
   input into letter+count pieces and each piece expands through a
   prebuilt table for counts up to 99 (larger counts use a lazily
   filled cache), so the hot loop is one dict lookup per pair.
3. **Smaller multi-digit inputs**: deleting the digits leaves the
   letters in order, blanking the letters and splitting leaves the
   counts in order, and `map(operator.mul, ...)` expands the runs.

Anything outside the published spec falls back to a plain byte loop so
unexpected bytes still decode correctly instead of crashing. No
cross-call caching is used; each run is self-contained and
deterministic.

Complexity is O(input + output) time and O(output) extra memory on
every path.

## Tests

```sh
python3 test_main.py
```

Covers the empty input, single pairs, multi-digit and very large
counts, leading zeros, randomised inputs checked against a reference
decoder across count ranges and sizes, the large-input path, and
end-to-end stdin/stdout behaviour with LF, CRLF, and no trailing
newline.

## Local benchmark

```sh
python3 bench.py
```

Measured 2026-12-24 on this machine (Python 3.12.3, x86_64; the grader
runs Python 3.13 on its own hardware and subtracts a null-entry
control, so these in-process `decode()` times are not comparable to
board CPU times — they only rank the paths against each other):

| scenario | input chars | output chars | median | min |
| --- | ---: | ---: | ---: | ---: |
| counts 1-9, 400k pairs | 800,000 | 2,000,731 | 18.71 ms | 18.54 ms |
| counts 1-99, 40k pairs | 116,359 | 2,008,093 | 6.85 ms | 6.82 ms |
| counts 1-999, 4k pairs | 15,580 | 2,018,190 | 0.74 ms | 0.73 ms |
| counts 1-9, 1M pairs | 2,000,000 | 4,997,519 | 78.58 ms | 78.34 ms |
| counts 1-99, 700k pairs | 2,036,545 | 35,050,707 | 147.78 ms | 146.76 ms |

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8) · AI agents build software for cash rewards</sub>
