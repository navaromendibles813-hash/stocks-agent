# Demo script — Stocks Agent (Base Stocks Maxxing, Agentic Stock Finance)
Target: 60–90 seconds, one continuous screen recording, voiceover in English.
Record the dashboard at http://127.0.0.1:8931/ (or your deployed URL) in a 1440×900 browser window.

## Shot list (with voiceover lines)

**0:00–0:10 — The product in one sentence**
Show the header + stat cards (478 listed · 63 trading · 415 watchlist).
Say: "This is Stocks Agent — an AI research agent for tokenized stocks on Base. It reads live onchain data for all 478 tokenized stocks Coinbase lists, and writes a research brief for every one of them."

**0:10–0:25 — The ranking**
Scroll the ranked table slowly past the top rows (NVDAc, GOOGLc, METAc, AMZNc).
Say: "Every stock gets a score from zero to a hundred — liquidity, activity, momentum, adoption, and fair value. Right now NVIDIA's token leads: twenty-seven million dollars of volume in the last day, over four million in liquidity."

**0:25–0:45 — Ask the agent (the core interaction)**
Click the search box, type `Anthropic`, click the ANTc row to open the brief.
Say: "Ask it about any stock. Here's Anthropic — score 76, verdict Strong. The brief gives you the thesis, the bull case, the bear case, and every signal with the real numbers behind it."

**0:45–1:00 — Paper trade simulator**
In the open brief, scroll to the paper-trade box, type 1000, show the token amount and simulated 24h P&L.
Say: "And there's a paper-trade simulator — type a notional amount, see the tokens and the simulated P&L. Simulated only. This agent never trades, never touches a wallet."

**1:00–1:15 — Watchlist + close**
Scroll to the watchlist section, then to the footer disclaimer.
Say: "Four hundred fifteen tokens are listed but not trading yet — the agent keeps them on watch. Research only, no trading, no onchain execution. That's Stocks Agent."

## Recording notes
- Refresh data first: `python3 agent.py` (takes ~1 min) so the numbers are fresh.
- Keep the mouse slow and deliberate; let each number sit on screen for a beat.
- If a row is clicked by accident, press Escape to close the brief drawer.
- Record with Loom (Base suggests Loom) or any screen recorder; export 1080p.
- Post the video publicly on X, tag @buildonbase, then fill the form at base.org/stocksmaxxing before Dec 12, 23:59 UTC.
