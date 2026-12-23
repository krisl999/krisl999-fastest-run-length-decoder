"""Local benchmark for main.decode.  Run: python3 bench.py

Simulates inputs whose decoded output is around two million characters
(plus two ~2M-character encoded inputs), timing decode() in-process over
several rounds and reporting median/min.  These numbers are this
machine only; the grader's CPU time is measured on its own hardware,
net of a null-entry control, so they are not comparable to board times.
"""

import platform
import random
import statistics
import sys
import time

sys.path.insert(0, ".")
from main import decode


def gen(rng, pairs, max_count):
    return "".join(
        chr(rng.randint(97, 122)) + str(rng.randint(1, max_count))
        for _ in range(pairs)
    ).encode()


def main():
    print(f"python {platform.python_version()} on {platform.machine()}")
    rng = random.Random(20261224)
    scenarios = [
        ("output~2M, counts 1-9, 400k pairs", 400_000, 9),
        ("output~2M, counts 1-99, 40k pairs", 40_000, 99),
        ("output~2M, counts 1-999, 4k pairs", 4_000, 999),
        ("input~2M, counts 1-9, 1M pairs", 1_000_000, 9),
        ("input~2M, counts 1-99, 700k pairs", 700_000, 99),
    ]
    for label, pairs, max_count in scenarios:
        data = gen(rng, pairs, max_count)
        out_len = len(decode(data))
        times = []
        for _ in range(7):
            start = time.perf_counter()
            decode(data)
            times.append((time.perf_counter() - start) * 1000)
        print(
            f"{label}: input {len(data)} chars, output {out_len} chars, "
            f"median {statistics.median(times):.2f} ms, "
            f"min {min(times):.2f} ms"
        )


if __name__ == "__main__":
    main()
