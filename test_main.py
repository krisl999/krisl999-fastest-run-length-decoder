"""Correctness tests for main.py.  Run: python3 test_main.py"""

import random
import subprocess
import sys

sys.path.insert(0, ".")
from main import decode


def reference(data: bytes) -> bytes:
    out = bytearray()
    i = 0
    while i < len(data):
        byte = data[i]
        i += 1
        count = 0
        while i < len(data) and 48 <= data[i] <= 57:
            count = count * 10 + data[i] - 48
            i += 1
        out += bytes((byte,)) * count
    return bytes(out)


CASES = [
    (b"", b""),
    (b"a1", b"a"),
    (b"a3b2c1", b"aaabbc"),
    (b"z9", b"z" * 9),
    (b"a10", b"a" * 10),
    (b"a99b100c101", b"a" * 99 + b"b" * 100 + b"c" * 101),
    (b"a1000000", b"a" * 1000000),
    (b"q1q1q1", b"qqq"),
    (b"a1b1c1d1e1f1g1h1i1j1k1l1m1n1o1p1q1r1s1t1u1v1w1x1y1z1",
     b"abcdefghijklmnopqrstuvwxyz"),
    (b"a007b01", b"a" * 7 + b"b"),  # leading zeros, outside spec but safe
]


def main():
    for data, expected in CASES:
        got = decode(data)
        assert got == expected, (data, got[:50], expected[:50])

    rng = random.Random(20261224)
    for max_count, pair_counts in (
        (9, (1, 10, 1000, 50000)),
        (99, (1, 10, 1000, 20000)),
        (999, (1, 10, 1000, 4000)),
        (100000, (1, 10, 100)),
    ):
        for pairs in pair_counts:
            data = "".join(
                chr(rng.randint(97, 122)) + str(rng.randint(1, max_count))
                for _ in range(pairs)
            ).encode()
            assert decode(data) == reference(data), (max_count, pairs)

    # Large-input path (>150000 bytes) with counts above the prebuilt table.
    data = b"a100b250" * 30000
    assert decode(data) == reference(data)

    # End to end through stdin/stdout, with and without trailing newline.
    for payload in (b"a3b2c1\n", b"a3b2c1", b"a3b2c1\r\n", b"\n", b""):
        proc = subprocess.run(
            [sys.executable, "main.py"], input=payload, capture_output=True
        )
        assert proc.returncode == 0, proc.stderr
        expected = b"aaabbc\n" if b"a3" in payload else b"\n"
        assert proc.stdout == expected, (payload, proc.stdout)

    print("all tests passed")


if __name__ == "__main__":
    main()
