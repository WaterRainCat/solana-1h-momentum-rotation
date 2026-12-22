# Idea

72h forward window, 7 hourly Solana symbols, $10,000 paper USDC, 25%
max weight, 10 bps fee + 5 bps slippage + pool impact, guardrails:
>=8 trades and <=25% drawdown, top 10 paid.

Chosen: relative-strength rotation. Instead of asking "is this symbol
going up?" it asks "which two symbols are going up most, per unit of
volatility?" — score = 0.6*ret(12h) + 0.4*ret(6h) - 0.5*mean range,
rebalanced every 6h into the top three at 16% each. In a 72h window
where a few names usually lead the complex, holding the leaders and
rotating out of laggards beats spreading evenly, while three names
spread the single-symbol reversal risk that two at 24% carried in
local grading. If no score clears +0.2%, it holds cash.

A per-bar guard (4.5% off the peak close, or 6h return under -4%)
exits between rebalances so a sudden reversal is not ridden for up to
6 hours. Rejected: single-symbol concentration (25% cap makes it
pointless), hourly rebalancing (fees and impact eat the edge), and
longer lookbacks that would not trade until the window is half over.
