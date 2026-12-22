#!/usr/bin/env python3
"""Solana 1H bar paper sprint bot: top-three momentum rotation.

Every 6 hours the seven symbols are ranked by a volatility-penalised
momentum score and the portfolio rotates into the best three:

    score = 0.6 * ret(12h) + 0.4 * ret(6h) - 0.5 * mean hourly range

- Only symbols scoring above +0.2% are held; if nothing clears that
  bar the bot sits in cash rather than forcing a trade.
- Each of the top three is topped up toward 16% of equity, spreading
  single-name risk; anything held outside the top three is sold.
- Between rebalances a hard guard runs every bar: a position whose
  close falls 4.5% below its peak close, or whose 6h return drops
  under -4%, is sold immediately instead of waiting for the rotation.
- Rotation naturally clears the >=8-trade guardrail over 72h; a final
  rebalance is skipped after hour 66 so late fills are not churned.

Paper money only: orders go to the replay harness, never a real wallet.
Deterministic: no clock, no randomness, sorted symbol iteration.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

HISTORY = {}          # symbol -> list of closes (ints, price_scale units)
RANGES = {}           # symbol -> list of (high-low)/close ratios
PEAK = {}             # symbol -> peak close since entry
TARGET_FRAC = 0.16
REBALANCE_EVERY = 6
TOP_N = 3
LAST_REBALANCE_SEQ = 66


def mean(values):
    return sum(values) / len(values)


def ret(closes, bars):
    if len(closes) <= bars:
        return 0.0
    return closes[-1] / closes[-1 - bars] - 1.0


def score(symbol):
    closes = HISTORY[symbol]
    ranges = RANGES.get(symbol, [])
    vol = mean(ranges[-12:]) if ranges else 0.01
    return 0.6 * ret(closes, 12) + 0.4 * ret(closes, 6) - 0.5 * vol


def on_batch(state, batch):
    for bar in batch["bars"]:
        sym = bar["symbol"]
        close = int(bar["c"])
        HISTORY.setdefault(sym, []).append(close)
        if close > 0:
            RANGES.setdefault(sym, []).append((int(bar["h"]) - int(bar["l"])) / close)
    if state.warming_up:
        return []

    orders = []
    held = set(state.positions)
    for sym in sorted(held):
        close = state.close(sym)
        if close:
            PEAK[sym] = max(PEAK.get(sym, close), close)

    # --- per-bar guard -----------------------------------------------
    guarded = set()
    for sym in sorted(held):
        closes = HISTORY.get(sym, [])
        if len(closes) < 8:
            continue
        peak = PEAK.get(sym, closes[-1])
        if closes[-1] <= peak * 0.955 or ret(closes, 6) < -0.04:
            orders.append({
                "side": "sell", "symbol": sym,
                "qty": state.positions[sym].qty, "max_slippage_bps": 200,
            })
            guarded.add(sym)
            PEAK.pop(sym, None)

    # --- rotation ------------------------------------------------------
    if state.seq >= 12 and state.seq % REBALANCE_EVERY == 0 \
            and state.seq <= LAST_REBALANCE_SEQ:
        ranked = sorted(
            ((score(sym), sym) for sym in sorted(HISTORY)
             if len(HISTORY[sym]) >= 14),
            reverse=True,
        )
        targets = [sym for s, sym in ranked[:TOP_N] if s > 0.002]
        for sym in sorted(held - guarded):
            if sym not in targets:
                orders.append({
                    "side": "sell", "symbol": sym,
                    "qty": state.positions[sym].qty, "max_slippage_bps": 200,
                })
                PEAK.pop(sym, None)
        cash = state.cash
        for sym in targets:
            if sym in guarded:
                continue
            held_value = state.value(
                sym, state.positions[sym].qty) if sym in held else 0
            want = int(state.equity * TARGET_FRAC) - held_value
            amount = int(min(want, state.weight_room(sym), cash * 0.9))
            impact = state.impact_bps(sym, amount) if amount > 0 else None
            if amount < 1_000_000 or (impact is not None and impact > 80):
                continue
            orders.append({
                "side": "buy", "symbol": sym,
                "notional_quote_units": amount, "max_slippage_bps": 200,
            })
            cash -= amount

    return orders


if __name__ == "__main__":
    makefun_bars.run(on_batch)
