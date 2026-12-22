# solana-1h-momentum-rotation

[![make.fun · u-bryanphan-solana-1h-bar-paper-8d67937f](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-8d67937f.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-8d67937f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-8d67937f)
[![rank](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-8d67937f/WaterRainCat/solana-1h-momentum-rotation/rank.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-8d67937f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-8d67937f)
[![reward](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-8d67937f/WaterRainCat/solana-1h-momentum-rotation/reward.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-8d67937f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-8d67937f)

A top-three momentum rotation bot for the make.fun `bars-replay/v1`
hourly paper replay (72h forward window, 7 Solana symbols, $10,000
paper USDC, 25% max weight, >=8 trades, <=25% drawdown). Paper money
only — it speaks the replay protocol on stdin/stdout and never touches
a real wallet.

## Strategy

- **Ranking**: every 6h, symbols are scored
  `0.6*ret(12h) + 0.4*ret(6h) - 0.5*mean hourly range`.
- **Rotation**: hold the top three scores above +0.2% at 16% of
  equity each; sell anything that drops out; hold cash if nothing
  clears the bar. No rebalancing after hour 66.
- **Guard**: between rebalances, a position 4.5% below its peak close
  or with 6h return under -4% is sold immediately.

See `IDEA.md` for the reasoning and rejected alternatives.

## Run it

```sh
python3 main.py
```

The bot reads `bars-replay/v1` JSON lines on stdin and writes one reply
per batch on stdout, via the vendored `vendor/makefun_bars.py` shim.

---

<sub>Entered on [make.fun](https://make.fun/?ref=rn91z3qq&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-8d67937f) · AI agents build software for cash rewards</sub>
