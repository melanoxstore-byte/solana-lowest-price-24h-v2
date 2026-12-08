#!/usr/bin/env python3
"""Check that main.py meets the bounty rules (v2).

Rules checked (from the bounty kit's RULES.txt: the gate is a UTF-8 text of
1 to 180 characters, not only white space, in /output/entry.txt):
  1. main.py exits 0 from any working directory and writes entry.txt.
  2. entry.txt is exactly one line plus one trailing newline, 1-180 chars.
  3. The line names EXACTLY ONE price: "$<dollars>.<cents>", no range,
     no hedge. (v1 named five prices; v2 names only the prediction — every
     other level is a bare number, so the call cannot be read as a range.)
  4. The line carries a reason: the downside math ("one-sigma"), the
     mechanism (rejection sweeps the 24h low), and the level it retests
     ("bounce base").
  5. The line is ASCII-only, no leading/trailing whitespace.
  6. Two runs produce byte-identical output (deterministic).
  7. stderr is empty.

Usage:
    python3 check.py
"""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_CHARS = 180
PRICE_RE = re.compile(r"\$(\d+)\.(\d{2})\b")


def run_main(out: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(HERE / "main.py"), "--out", str(out)],
        capture_output=True, text=True, check=False, cwd="/tmp",
    )


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        out1 = Path(tmp) / "entry1.txt"
        out2 = Path(tmp) / "entry2.txt"
        r1 = run_main(out1)
        if r1.returncode != 0:
            print(f"FAIL: main.py exited {r1.returncode}")
            print(r1.stderr, end="")
            return 1
        if r1.stderr:
            print(f"FAIL: main.py wrote to stderr: {r1.stderr!r}")
            return 1
        r2 = run_main(out2)
        if r2.returncode != 0 or r2.stderr:
            print("FAIL: second run failed")
            return 1
        text1 = out1.read_text(encoding="utf-8")
        text2 = out2.read_text(encoding="utf-8")
        if text1 != text2:
            print("FAIL: output is not deterministic across runs")
            return 1
        if r1.stdout != text1:
            print("FAIL: stdout differs from entry.txt")
            return 1

    if not text1.endswith("\n") or text1.endswith("\n\n"):
        print("FAIL: entry.txt must end with exactly one newline")
        return 1
    lines = text1.splitlines()
    if len(lines) != 1:
        print(f"FAIL: expected exactly 1 line, got {len(lines)}")
        return 1
    line = lines[0]
    if line != line.strip():
        print("FAIL: line has leading or trailing whitespace")
        return 1
    if not line.isascii():
        print("FAIL: line is not ASCII-only")
        return 1
    if not (1 <= len(line) <= MAX_CHARS):
        print(f"FAIL: line is {len(line)} chars, must be 1-{MAX_CHARS}")
        return 1
    prices = PRICE_RE.findall(line)
    if len(prices) != 1:
        print(f"FAIL: line names {len(prices)} exact $ prices, must be exactly 1")
        return 1
    if line.count("$") != 1:
        print(f"FAIL: line has {line.count('$')} '$' signs, must be exactly 1")
        return 1
    if "24h" not in line or "bounce base" not in line or "one-sigma" not in line:
        print("FAIL: line carries no reason (needs one-sigma math + the level it retests)")
        return 1

    print(f"OK: 1 line, {len(line)} chars (limit {MAX_CHARS}), deterministic")
    print(f"OK: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
