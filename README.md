# Stocks Agent — Tokenized Stock Research on Base

Entry for the **Base Stocks Maxxing Builder Quest — Agentic Stock Finance track**
($20,000 track pool; $104,000+ total rewards). Submission deadline:
**Dec 12, 2026, 23:59 UTC (Dec 13, 07:59 CST)**.

## What it is

An AI research agent + web dashboard for the 478 tokenized US stocks Coinbase
lists on Base. Ask about any tokenized stock; get an agent research brief:
a 0–100 score, a one-line thesis, bull/bear cases, five explained signals,
and a paper-trade simulator.

**One clear story: ask about any tokenized stock, get an agent research brief.**

## Live data (no mocks, no keys)

- **Coinbase Tokenized Stocks API** (`api.coinbase.com/v1/tokenized-stocks`) —
  all 478 listed tokens: contract, symbol, name, total supply, multiplier,
  first-mint date, ISIN. Free, read-only, no key.
- **DexScreener API** (`api.dexscreener.com`) — live DEX market data per token:
  price, 24h/6h/1h change, 24h volume, liquidity, trade count, FDV.
  63 of the 478 tokens have a live pair today.
- **Yahoo Finance** — underlying US share price, for the token premium/discount
  signal (e.g. NVDAc trades ~1% below NVDA).

## How the agent scores (0–100, 20 points per signal)

1. **Liquidity** — onchain liquidity, log-scaled vs the universe max.
2. **Activity** — 24h volume + trade count, log-scaled.
3. **Momentum** — mean of 24h/6h price change, clamped to ±15%.
4. **Adoption** — log minted supply + days live (max 365).
5. **Fair value** — token price vs the underlying share; bonus for multiplier
   drift (reinvested distributions).

Verdicts: ≥75 Strong · 60–74 Watch · 45–59 Early · <45 Thin.
Tokens with no DEX pair go to the watchlist, ranked by supply and tenure.

## Compliance (per official rules)

- **Research + simulated/paper analysis ONLY.** No trading, no onchain
  execution, no wallet connection. The paper-trade box is arithmetic on live
  prices — it never trades.
- **Does not enable trading for US users** (which would make a project
  ineligible). There is no order form, no swap, no routing.
- Not financial advice. Data is live at generation time; refresh before judging.

## Run it

```bash
cd ~/workspace/base-stocks-maxxing
python3 agent.py        # refresh live data -> data.json (~1 min)
python3 -m http.server 8931
# open http://127.0.0.1:8931/
```

Files: `agent.py` (the agent), `index.html` + `app.js` + `styles.css`
(the dashboard), `data.json` (latest run output), `DEMO_SCRIPT.md`
(60–90s video shot list), `screenshots/` (dashboard captures).

## Submission checklist (what's left)

- [x] Working product (agent + dashboard, live data)
- [x] Demo script (DEMO_SCRIPT.md)
- [ ] Record the 60–90s demo video (user — Loom or screen recorder)
- [ ] Post the video publicly on X, tag @buildonbase (user — X account TBD)
- [ ] Fill the submission form at https://www.base.org/stocksmaxxing
      with the X post link + Agentic Stock Finance track (user)
- [ ] (Only if we win) Provide a Base wallet address for the USDC prize;
      winners do identity verification + W-8, reply within 7 days.
