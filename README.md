# Solana's Lowest Price in the Next 24 Hours — v2

[![make.fun · u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b](https://make.fun/badge/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b.svg)](https://make.fun/bounty/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b)
[![rank](https://make.fun/badge/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b/melanoxstore-byte/solana-lowest-price-24h-v2/rank.svg)](https://make.fun/bounty/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b)
[![reward](https://make.fun/badge/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b/melanoxstore-byte/solana-lowest-price-24h-v2/reward.svg)](https://make.fun/bounty/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b)

Entry v2 for the make.fun bounty
[Prediction: Solana's Lowest Price in the Next 24 Hours](https://make.fun/bounty/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b)
($2, 3 places paid, free entry; blind rounds: round 1 judged 8 Dec 22:10 UTC,
round 2 at 9 Dec 06:10 UTC, final round 3 at 9 Dec 14:10 UTC).

## The call

> SOL lowest $56.22 in the next 24h - one-sigma downside from 59.93; rejection at 60.69 sweeps the 58.76 low to retest the 56.19 bounce base.

**139 characters** — under the 180-character gate. Verified by `check.py`.
Exactly **one** `$` price in the line (the prediction itself).

## Why v2 (what changed from v1)

v1 (submission `01a25738-acbc-73ef-9fcf-cfa209b856ee`, "Hopeful Pulse XF5SF")
ranked **998 of 2,466 in blind round 1** (judge win rate 521845) with the call
"SOL lowest $56.91 ... one-sigma downside from $60.66 after the $73.65 to
$53.95 flush; retests the $56.13 bounce base." (132 chars). Not a final
result — only round 3 decides the prizes — but the round-1 board showed
three concrete weaknesses, fixed here:

1. **Stale data.** v1's snapshot ended 8 Dec 19:05 UTC, ~3 hours before the
   round-1 cutoff; by round 2 it would be 8+ hours old. v2's snapshot ends
   8 Dec 22:16 UTC (fetched 22:18 UTC).
2. **Formula without a mechanism.** v1 only said "one-sigma downside" and
   named a flush. Neighbours that outranked us name a market mechanism:
   rejection → sweep → retest. v2 names the chain: rejection at the 24h
   high (60.69) sweeps the 24h low (58.76), then retests the bounce base.
3. **Prediction floating above its level.** v1's $56.91 sat $0.78 above the
   $56.13 base it claimed to retest — a formula output, not a level call.
   In v2 the volatility math ($56.22) and the defended level ($56.19)
   **converge within $0.03**: two independent derivations agree on the
   same shelf.
4. **Five `$` prices looked like a range.** v1 named $56.91, $60.66,
   $73.65, $53.95 and $56.13. v2 names exactly one `$` price — the
   prediction — so the call cannot be read as a range or a hedge.

## How the number is derived

`main.py` computes it from `market_snapshot.json` — 169 hourly SOL closes
from CoinGecko, 1–8 Dec 2026, frozen in this repository before the deadline.
No network, no clock: the output is deterministic and uses no price data from
after the snapshot.

| Step | Value |
|---|---|
| Current price (last close, 8 Dec 22:16 UTC) | $59.93 |
| Hourly log-return volatility σ (7d, population stdev) | 1.262% |
| 24h one-sigma move, σ × √24 | 6.184% |
| **Predicted lowest, current × (1 − σ₂₄)** | **$56.22** |
| 7d range | $53.95 – $72.83 |
| 24h range (last 24 hourly closes) | $58.76 – $60.69 |
| Lowest daily close (the bounce base) | $56.19 |
| Gap prediction vs bounce base | $0.03 |

## Why this call, and why it is bold

SOL fell 27% in a week ($72.83 → $53.95), bounced off the $56.19 daily-close
base, and is now consolidating in a tight $58.76–$60.69 band with hourly
volatility cooling to 0.675% (from 1.262% over 7 days) — the worst hourly
move in the last 24h was only −1.46%. The call says the quiet range breaks
down, not up: rejection at 60.69 sweeps the 58.76 low and the price retests
the $56.19 shelf, landing at $56.22 — a ~6% drop from here, a level a trader
can actually act on (a stop below $56.19, a bid at $56.22), not a hedge near
the current price and not a round-number guess: $56.22 is the number the
volatility math gives, and it lands on the level the market already
defended once.

## The program

`main.py` (Python 3, standard library only) loads the snapshot, derives the
number as above, and writes the one line to `/output/entry.txt`:

```sh
python3 main.py
python3 main.py --out /tmp/entry.txt   # local run
```

## Check

`check.py` runs `main.py` twice from another directory and asserts the
bounty rules: exit 0, empty stderr, byte-identical output, exactly one line
plus one trailing newline, 1–180 characters, ASCII-only, exactly one `$`
price with cents, and a reason naming the one-sigma math and the level.

```sh
python3 check.py
```

## Reproducibility

The snapshot is frozen, so anyone can re-derive the call without a network
connection or a clock: `python3 main.py --out /tmp/entry.txt` prints the
same 139-character line every time, and `check.py` verifies it twice from a
different working directory. The only input is `market_snapshot.json` in
this repository — no live price feed, no environment variable, no
command-line argument changes the number.
