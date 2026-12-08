#!/usr/bin/env python3
"""One-line SOL 24h-low call from a frozen hourly snapshot (entry v2).

Reads market_snapshot.json (169 hourly SOL closes, CoinGecko, 1-8 Dec 2026),
turns it into a single prediction with the volatility math, and writes the
line to /output/entry.txt (or --out).

The call: the one-sigma 24h downside from the last close, which lands on
the lowest daily close in the snapshot (the shelf the market already
defended). The line also names the path there: rejection at the 24h high
sweeps the 24h low, then the price retests that shelf.

    SOL lowest $56.22 in the next 24h - one-sigma downside from 59.93;
    rejection at 60.69 sweeps the 58.76 low to retest the 56.19 bounce base.

Deterministic by construction: no network, no clock, the snapshot is frozen
in this repo, so every run prints the same 139 characters.
"""

import argparse
import json
import math
import statistics
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SNAP = BASE / "market_snapshot.json"
OUT_DEFAULT = Path("/output/entry.txt")
LIMIT = 180

LINE_TEMPLATE = (
    "SOL lowest ${pred} in the next 24h - one-sigma downside from {now}; "
    "rejection at {hi24} sweeps the {lo24} low to retest the {base} bounce base."
)


def read_prices(path=SNAP):
    """Load the snapshot's closes as floats, oldest first.

    Guards against a truncated or reordered snapshot: the declared point
    count must match the closes list, and the timestamps must rise.
    """
    with open(path, "r", encoding="utf-8") as handle:
        snap = json.load(handle)
    pairs = snap["closes"]
    if snap.get("points") is not None and snap["points"] != len(pairs):
        raise ValueError("snapshot declares %s points but holds %d"
                         % (snap["points"], len(pairs)))
    stamps = [pair[0] for pair in pairs]
    if any(stamps[i] <= stamps[i - 1] for i in range(1, len(stamps))):
        raise ValueError("snapshot timestamps are not strictly increasing")
    prices = [float(pair[1]) for pair in pairs]
    if len(prices) < 48:
        raise ValueError("snapshot too short: %d closes, need at least 48" % len(prices))
    return prices


def one_sigma_call(prices):
    """Derive the call line and the numbers behind it from the closes."""
    now = prices[-1]
    rets = [math.log(prices[i] / prices[i - 1]) for i in range(1, len(prices))]
    vol_h = statistics.pstdev(rets)
    vol_day = vol_h * math.sqrt(24)
    pred = round(now * (1 - vol_day), 2)
    hi_week, lo_week = max(prices), min(prices)
    base = min(prices[0::24])
    window = prices[-24:]
    hi24, lo24 = max(window), min(window)
    line = LINE_TEMPLATE.format(
        pred="%.2f" % pred,
        now="%.2f" % now,
        hi24="%.2f" % hi24,
        lo24="%.2f" % lo24,
        base="%.2f" % base,
    )
    info = {
        "now": round(now, 2),
        "vol_hourly": round(vol_h, 5),
        "vol_24h": round(vol_day, 5),
        "pred": pred,
        "hi_week": round(hi_week, 2),
        "lo_week": round(lo_week, 2),
        "hi24": round(hi24, 2),
        "lo24": round(lo24, 2),
        "base": round(base, 2),
        "n": len(prices),
    }
    return line, info


def main() -> int:
    parser = argparse.ArgumentParser(description="Write the SOL 24h-low entry line.")
    parser.add_argument("--out", type=Path, default=OUT_DEFAULT,
                        help="file to write the entry line to")
    args = parser.parse_args()

    prices = read_prices()
    line, info = one_sigma_call(prices)
    if not (0 < info["pred"] < info["now"]):
        print("error: %s is not a downside level below %s"
              % (info["pred"], info["now"]), file=sys.stderr)
        return 1
    if len(line) > LIMIT:
        print("error: line is %d chars, over the %d limit"
              % (len(line), LIMIT), file=sys.stderr)
        return 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(line + "\n", encoding="utf-8")
    sys.stdout.write(line + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
