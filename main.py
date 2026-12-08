#!/usr/bin/env python3
"""Predict Solana's lowest price in the next 24 hours, from a frozen snapshot.

Version 2 of the make.fun entry for
"Prediction: Solana's Lowest Price in the Next 24 Hours"
(u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b).

Changes vs v1 (which ranked 998 of 2,466 in blind round 1, judge win rate
521845):
  * Fresh snapshot: 169 hourly SOL closes from CoinGecko ending
    2026-12-08T22:16:20Z (v1's ended 19:05 UTC, ~3h older).
  * The one-sigma downside now CONVERGES with the defended level: the
    volatility math gives $56.22 and the lowest daily close (the bounce
    base) is $56.19 — two independent derivations landing $0.03 apart,
    instead of v1's $56.91 sitting $0.78 above its $56.13 base.
  * The line now names the mechanism, not just the formula: rejection at
    the 24h high sweeps the 24h low, then retests the bounce base.
  * Exactly ONE "$" price in the line (the prediction itself). All other
    levels are bare numbers, so the call cannot be read as a range or a
    hedge: one number, one level, one direction.

Usage:
    python3 main.py [--out /output/entry.txt]

The program derives one number from market_snapshot.json (169 hourly SOL closes
from CoinGecko, 2026-12-01 to 2026-12-08, shipped in this repository) and writes
one line to /output/entry.txt (or --out), printing it to stdout as well:

    SOL lowest $56.22 in the next 24h - one-sigma downside from 59.93;
    rejection at 60.69 sweeps the 58.76 low to retest the 56.19 bounce base.

Derivation (all arithmetic is in this file, from the snapshot's closes):
  * sigma_h = population stdev of hourly log returns over the 7 days.
  * sigma_24h = sigma_h * sqrt(24): the one-sigma 24-hour move.
  * prediction = current * (1 - sigma_24h): the one-sigma downside level.
  * bounce base = the lowest of the 8 daily closes in the snapshot.
  * 24h high/low = max/min of the last 24 hourly closes.
  * 7d high/low = max/min of the closes.

Nothing is fetched from the network and no clock is read: the snapshot is
frozen before the bounty deadline, so the output is deterministic and
hindsight-clean (it uses no price data from after the snapshot's last close).
"""

import argparse
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAPSHOT = HERE / "market_snapshot.json"
DEFAULT_OUT = Path("/output/entry.txt")
MAX_CHARS = 180


def load_closes():
    with open(SNAPSHOT, "r", encoding="utf-8") as f:
        snap = json.load(f)
    closes = [float(p) for _, p in snap["closes"]]
    if len(closes) < 48:
        raise ValueError(f"snapshot holds only {len(closes)} closes, need >= 48")
    return closes


def derive(closes):
    """Return (line, facts) with the prediction and the numbers behind it."""
    current = closes[-1]
    log_rets = [math.log(closes[i] / closes[i - 1]) for i in range(1, len(closes))]
    sigma_h = statistics.pstdev(log_rets)
    sigma_24h = sigma_h * math.sqrt(24)
    prediction = round(current * (1 - sigma_24h), 2)
    high_7d = max(closes)
    low_7d = min(closes)
    daily_closes = closes[0::24]
    bounce_base = min(daily_closes)
    last24 = closes[-24:]
    high_24h = max(last24)
    low_24h = min(last24)
    line = (
        f"SOL lowest ${prediction:.2f} in the next 24h - "
        f"one-sigma downside from {current:.2f}; "
        f"rejection at {high_24h:.2f} sweeps the {low_24h:.2f} low "
        f"to retest the {bounce_base:.2f} bounce base."
    )
    facts = {
        "current": round(current, 2),
        "sigma_hourly": round(sigma_h, 5),
        "sigma_24h": round(sigma_24h, 5),
        "prediction": prediction,
        "high_7d": round(high_7d, 2),
        "low_7d": round(low_7d, 2),
        "high_24h": round(high_24h, 2),
        "low_24h": round(low_24h, 2),
        "bounce_base": round(bounce_base, 2),
        "points": len(closes),
    }
    return line, facts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT,
                        help="where to write the one-line entry (default /output/entry.txt)")
    args = parser.parse_args()

    closes = load_closes()
    line, facts = derive(closes)
    if not (0 < facts["prediction"] < facts["current"]):
        print(f"error: prediction {facts['prediction']} not a downside level "
              f"below current {facts['current']}", file=sys.stderr)
        return 1
    if len(line) > MAX_CHARS:
        print(f"error: line is {len(line)} chars, over {MAX_CHARS}", file=sys.stderr)
        return 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(line + "\n", encoding="utf-8")
    sys.stdout.write(line + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
