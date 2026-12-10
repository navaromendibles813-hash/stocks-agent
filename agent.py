#!/usr/bin/env python3
"""
Stocks Agent — Tokenized Stock Research on Base (Agentic Stock Finance track)
Base Stocks Maxxing Builder Quest. Research + simulated/paper analysis ONLY.
No trading, no onchain execution, no trading access for US users.

Data (all live, free, no keys):
  1. Coinbase Tokenized Stocks API — 478 listed tokens (structure, supply, multiplier, tenure)
  2. DexScreener API — live DEX market data per token (price, change, volume, liquidity)
  3. Yahoo Finance chart API — underlying US share price (premium/discount signal)

Outputs data.json consumed by the static dashboard (index.html).
"""
import json, math, time, urllib.request, urllib.error
from datetime import datetime, timezone, date

OUT = "data.json"
UA = {"User-Agent": "stocks-research-agent/1.0 (Base Stocks Maxxing research demo)"}

def get_json(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

# ---------------------------------------------------------------- 1. Coinbase
def fetch_coinbase():
    base = "https://api.coinbase.com/v1/tokenized-stocks"
    toks, url = [], base
    while url:
        d = get_json(url)
        toks.extend(d.get("tokens", []))
        nxt = d.get("next_page_token")
        url = f"{base}?page_token={nxt}" if nxt else None
        time.sleep(0.2)
    return toks

# ---------------------------------------------------------------- 2. DexScreener (best pair per token by liquidity)
def fetch_dexscreener(addresses):
    best = {}
    for i in range(0, len(addresses), 30):
        chunk = ",".join(addresses[i:i + 30])
        try:
            d = get_json(f"https://api.dexscreener.com/latest/dex/tokens/{chunk}")
        except Exception as e:
            print("dex batch err", i, e)
            continue
        for p in (d.get("pairs") or []):
            addr = (p.get("baseToken") or {}).get("address", "").lower()
            if not addr:
                continue
            liq = (p.get("liquidity") or {}).get("usd") or 0
            if addr not in best or liq > ((best[addr].get("liquidity") or {}).get("usd") or 0):
                best[addr] = p
        time.sleep(0.2)
    return best

# ---------------------------------------------------------------- 3. Yahoo underlying price
def fetch_underlying(symbol):
    # token symbol NVDAc -> underlying NVDA ; BRK.B -> BRK-B
    base = symbol[:-1] if symbol.endswith("c") else symbol
    ysym = base.replace(".", "-")
    try:
        d = get_json(f"https://query1.finance.yahoo.com/v8/finance/chart/{ysym}?range=1d&interval=1d", timeout=15)
        meta = (d.get("chart") or {}).get("result", [{}])[0].get("meta", {})
        price = meta.get("regularMarketPrice")
        chg = meta.get("regularMarketChangePercent")
        return (float(price) if price else None, float(chg) if chg is not None else None)
    except Exception:
        return (None, None)

# ---------------------------------------------------------------- sector classification
# ---------------------------------------------------------------- sector classification
# NOTE: API descriptions are 100% legal boilerplate (identical for every token),
# so classification uses the company NAME only.
SECTORS = [
    ("Semiconductors", ["semiconductor", "nvidia", "amd", "intel", "broadcom", "qualcomm", "micron", "texas instruments", "analog devices", "marvell", "applied materials", "lam research", "arm holdings", "taiwan semiconductor", "nxp", "on semiconductor", "monolithic power", "lattice semiconductor", "microchip", "skyworks", "qorvo", "entegris", "teradyne", "asml", "globalfoundries", "advanced micro devices", "sk hynix", "sandisk", "western digital", "lumentum", "applied optoelectronics", "hesai", "nokia"]),
    ("Software & Cloud", ["microsoft", "oracle", "adobe", "salesforce", "servicenow", "palantir", "crowdstrike", "intuit", "autodesk", "workday", "datadog", "snowflake", "mongodb", "zscaler", "fortinet", "palo alto", "synopsys", "cadence design", "ansys", "zoom", "shopify", "cloudflare", "unity software", "hubspot", "twilio", "akamai", "verisign", "gen digital", "tyler technologies", "appfolio", "take-two interactive", "anthropic", "circle internet", "coreweave", "quantum computing", "sap se", "roblox", "duolingo", "infosys", "baidu", "weride"]),
    ("Financials", ["jpmorgan", "goldman sachs", "morgan stanley", "visa", "mastercard", "berkshire hathaway", "blackrock", "american express", "charles schwab", "capital one", "wells fargo", "citigroup", "bank of america", "metlife", "aig", "prudential", "paypal", "block, inc", "fiserv", "global payments", "s&p global", "moody", "cme group", "intercontinental exchange", "nasdaq, inc", "t. rowe", "franklin resources", "allstate", "progressive", "travelers", "chubb", "aflac", "marsh &", "coinbase global", "robinhood", "strategy inc"]),
    ("Healthcare", ["johnson & johnson", "pfizer", "eli lilly", "unitedhealth", "amgen", "abbvie", "merck", "gilead", "thermo fisher", "danaher", "abbott", "medtronic", "intuitive surgical", "vertex", "regeneron", "bristol-myers", "astrazeneca", "novartis", "sanofi", "boston scientific", "stryker", "zimmer biomet", "edwards lifesciences", "illumina", "biogen", "moderna", "zoetis", "cigna", "humana", "hca healthcare", "cvs health", "hims", "novo nordisk", "novavax"]),
    ("Energy", ["exxon", "chevron", "conocophillips", "eog resources", "schlumberger", "halliburton", "marathon", "occidental", "valero", "oneok", "williams companies", "plug power", "hydrogen", "enphase", "first solar", "nextera energy", "duke energy", "southern company", "exelon", "dominion energy", "phillips 66", "devon energy", "diamondback", "coterra", "baker hughes", "bloom energy"]),
    ("Consumer", ["apple", "amazon", "tesla", "walmart", "costco", "nike", "starbucks", "mcdonald", "home depot", "target corporation", "coca-cola", "pepsico", "procter & gamble", "lululemon", "booking holdings", "airbnb", "marriott", "chipotle", "general motors", "ford motor", "rivian", "lucid", "ferrari", "toyota", "carnival", "royal caribbean", "las vegas sands", "mgm resorts", "wynn", "delta air", "united airlines", "southwest airlines", "american airlines", "hilton", "hyatt", "darden", "yum! brands", "dominos", "etsy", "ebay", "wayfair", "chewy", "gap", "ross stores", "tjx", "dollar general", "estee lauder", "gamestop", "uber technologies", "nio inc", "li auto", "unilever", "anheuser-busch", "wendy", "sea limited", "pdd holdings"]),
    ("Industrials", ["boeing", "caterpillar", "honeywell", "lockheed martin", "ge aerospace", "general electric", "3m company", "united parcel", "fedex", "deere", "raytheon", "northrop grumman", "general dynamics", "union pacific", "emerson", "l3harris", "howmet", "transdigm", "parker-hannifin", "eaton", "ingersoll", "johnson controls", "carrier global", "otis worldwide", "cummins", "paccar", "csx", "norfolk southern", "space exploration", "rocket lab"]),
    ("Media & Comms", ["alphabet", "meta platforms", "netflix", "disney", "comcast", "verizon", "t-mobile", "spotify", "electronic arts", "warner bros", "paramount", "fox corporation", "news corp", "pinterest", "snap inc", "roku", "trump media", "at&t", "sony group", "reddit", "bilibili"]),
    ("Real Estate", ["prologis", "american tower", "equinix", "crown castle", "simon property", "digital realty", "public storage", "opendoor", "zillow", "redfin", "realty income", "weyerhaeuser", "host hotels", "ventas", "welltower", "extra space storage", "avalonbay", "equity residential"]),
    ("Materials", ["freeport-mcmoran", "newmont", "barrick", "sherwin-williams", "ecolab", "air products", "lincoln electric", "steel dynamics", "nucor", "lyondellbasell", "dupont", "vulcan materials", "martin marietta", "ball corporation", "vale s.a."]),
]

def classify(name, desc):
    hay = (name or "").lower()
    for sector, keys in SECTORS:
        for k in keys:
            if k.lower() in hay:
                return sector
    return "Diversified / Other"

# ---------------------------------------------------------------- scoring helpers
def log_scale(v, vmax, cap):
    if not v or v <= 0 or not vmax or vmax <= 0:
        return 0.0
    return cap * math.log10(v + 1) / math.log10(vmax + 1)

def fmt_usd(v):
    if v is None: return "n/a"
    if v >= 1e9: return f"${v/1e9:.2f}B"
    if v >= 1e6: return f"${v/1e6:.2f}M"
    if v >= 1e3: return f"${v/1e3:.1f}K"
    return f"${v:,.2f}"

def fmt_num(v):
    if v is None: return "n/a"
    return f"{v:,.2f}" if abs(v) >= 100 else f"{v:,.4f}"

def main():
    now = datetime.now(timezone.utc)
    print("fetching coinbase...")
    toks = fetch_coinbase()
    print("tokens:", len(toks))
    addrs = [t["contract_address"] for t in toks]
    print("fetching dexscreener...")
    market = fetch_dexscreener(addrs)
    print("tokens with dex pair:", len(market))

    live = [t for t in toks if t["contract_address"].lower() in market]
    watch = [t for t in toks if t["contract_address"].lower() not in market]

    max_liq = max(((market[t["contract_address"].lower()].get("liquidity") or {}).get("usd") or 0) for t in live)
    max_vol = max(((market[t["contract_address"].lower()].get("volume") or {}).get("h24") or 0) for t in live)
    max_sup = max((t.get("total_supply") or 0) for t in toks)

    # tenure
    def tenure_days(t):
        d = t.get("first_mint_date")
        if not d: return 0
        try:
            return max(0, (now.date() - date.fromisoformat(d[:10])).days)
        except Exception:
            return 0

    print("fetching underlying prices (yahoo)...")
    scored = []
    for t in live:
        p = market[t["contract_address"].lower()]
        vol = p.get("volume") or {}
        chg = p.get("priceChange") or {}
        liq = (p.get("liquidity") or {}).get("usd") or 0
        vol24 = vol.get("h24") or 0
        tx24 = ((p.get("txns") or {}).get("h24") or {})
        txns = (tx24.get("buys") or 0) + (tx24.get("sells") or 0)
        price = float(p.get("priceUsd") or 0)
        c24 = chg.get("h24"); c6 = chg.get("h6"); c1 = chg.get("h1")
        supply = t.get("total_supply") or 0
        mult = t.get("multiplier") or 1
        tenure = tenure_days(t)
        sector = classify(t.get("name", ""), t.get("description", ""))

        uprice, uchg = fetch_underlying(t["symbol"])
        premium = None
        if uprice and price:
            premium = (price / uprice - 1) * 100
        time.sleep(0.12)

        # ---- 5 signals, 0-20 each
        s_liq = log_scale(liq, max_liq, 20)
        s_act = 0.7 * log_scale(vol24, max_vol, 20) + 0.3 * log_scale(txns, 50000, 20)
        mom = ((c24 if c24 is not None else 0) + (c6 if c6 is not None else 0)) / 2
        s_mom = max(0.0, min(20.0, (mom + 15) / 30 * 20))
        s_adp = 0.5 * log_scale(supply, max_sup, 20) + 0.5 * min(tenure, 365) / 365 * 20
        if premium is None:
            s_val = 10.0
        else:
            a = abs(premium)
            s_val = 20 if a <= 1 else 15 if a <= 3 else 10 if a <= 5 else 5
        if mult and mult > 1.005:
            s_val = min(20.0, s_val + 2)  # dividend reinvestment drift
        total = s_liq + s_act + s_mom + s_adp + s_val

        if total >= 75: verdict, vclass = "Strong", "strong"
        elif total >= 60: verdict, vclass = "Watch", "watch"
        elif total >= 45: verdict, vclass = "Early", "early"
        else: verdict, vclass = "Thin", "thin"

        # ---- brief: bulls / bears from real numbers
        bulls, bears = [], []
        if liq >= 1e6: bulls.append(f"Deep onchain liquidity ({fmt_usd(liq)}) — sizeable orders can fill with limited slippage.")
        elif liq > 0: bulls.append(f"Live liquidity of {fmt_usd(liq)} on Base DEXs.")
        if vol24 >= 1e6: bulls.append(f"Heavy 24h volume ({fmt_usd(vol24)}) — the most actively traded tokenized stock in its cohort.")
        if c24 is not None and c24 > 0: bulls.append(f"Positive 24h momentum (+{c24:.2f}%).")
        if premium is not None and abs(premium) <= 1: bulls.append(f"Token tracks the underlying tightly ({premium:+.2f}% vs the share) — no meaningful premium.")
        if premium is not None and premium < -2: bulls.append(f"Trading at a {abs(premium):.2f}% discount to the underlying share — a value entry on paper.")
        if mult and mult > 1.005: bulls.append(f"Multiplier {mult:.4f} — distributions have been reinvested into the token ratio.")
        if supply and supply > 1000: bulls.append(f"Wide onchain float ({supply:,.0f} tokens minted).")
        if tenure >= 30: bulls.append(f"Live on Base for {tenure} days — one of the earlier listings.")
        if c24 is not None and c24 < 0: bears.append(f"Down {c24:.2f}% in the last 24h — short-term momentum is negative.")
        if liq < 1e5: bears.append(f"Thin liquidity ({fmt_usd(liq)}) — larger orders will move the price.")
        if vol24 < 1e5: bears.append(f"Low 24h volume ({fmt_usd(vol24)}) — few counterparties right now.")
        if premium is not None and premium > 3: bears.append(f"Trading at a {premium:.2f}% premium to the underlying — you pay more than the share.")
        if txns < 500: bears.append(f"Only {txns:,} trades in 24h — activity is sparse.")
        if not bulls: bulls.append("Token is listed and has a live DEX pair — the market exists, even if thin.")
        if not bears: bears.append("No major red flags in the live data — the main risk is the tokenized-stock structure itself (custody, issuer, regulation).")

        thesis = (
            f"{t.get('name','')} ({t['symbol']}) scores {total:.0f}/100 — {verdict.lower()}. "
            f"Price ${price:,.2f} ({c24:+.2f}% 24h) on {fmt_usd(vol24)} of daily volume and {fmt_usd(liq)} liquidity."
            if c24 is not None else
            f"{t.get('name','')} ({t['symbol']}) scores {total:.0f}/100 — {verdict.lower()}. Price ${price:,.2f} on {fmt_usd(vol24)} of daily volume."
        )
        scored.append({
            "rank": 0, "symbol": t["symbol"], "name": t.get("name", ""),
            "contract": t["contract_address"], "isin": t.get("isin"),
            "sector": sector, "icon": t.get("icon_url"),
            "price": price, "chg24": c24, "chg6": c6, "chg1": c1,
            "vol24": vol24, "vol6": vol.get("h6"), "liq": liq, "txns24": txns,
            "fdv": p.get("fdv"), "mcap": p.get("marketCap"),
            "supply": supply, "multiplier": mult, "tenure": tenure,
            "underlying": uprice, "underlying_chg": uchg, "premium": premium,
            "dex": p.get("dexId"), "pair_url": p.get("url"),
            "score": round(total, 1),
            "signals": [
                {"name": "Liquidity", "score": round(s_liq, 1), "detail": f"{fmt_usd(liq)} on DEXs"},
                {"name": "Activity", "score": round(s_act, 1), "detail": f"{fmt_usd(vol24)} vol / {txns:,} trades (24h)"},
                {"name": "Momentum", "score": round(s_mom, 1), "detail": f"{c24:+.2f}% 24h / {c6 if c6 is not None else float('nan'):+.2f}% 6h" if c24 is not None else "no change data"},
                {"name": "Adoption", "score": round(s_adp, 1), "detail": f"{supply:,.0f} minted · {tenure}d live"},
                {"name": "Fair value", "score": round(s_val, 1), "detail": (f"{premium:+.2f}% vs underlying" if premium is not None else "underlying price unavailable")},
            ],
            "verdict": verdict, "vclass": vclass,
            "thesis": thesis, "bulls": bulls[:3], "bears": bears[:3],
        })

    scored.sort(key=lambda x: -x["score"])
    for i, s in enumerate(scored, 1):
        s["rank"] = i

    # watchlist: listed, no pair — rank by supply then tenure
    wl = []
    for t in watch:
        tenure = tenure_days(t)
        wl.append({
            "symbol": t["symbol"], "name": t.get("name", ""),
            "contract": t["contract_address"], "isin": t.get("isin"),
            "sector": classify(t.get("name", ""), t.get("description", "")),
            "icon": t.get("icon_url"), "supply": t.get("total_supply") or 0,
            "multiplier": t.get("multiplier") or 1, "tenure": tenure,
        })
    wl.sort(key=lambda x: (-x["supply"], -x["tenure"]))

    gainers = sorted([s for s in scored if s["chg24"] is not None], key=lambda x: -x["chg24"])[:5]
    losers = sorted([s for s in scored if s["chg24"] is not None], key=lambda x: x["chg24"])[:5]
    most_active = sorted(scored, key=lambda x: -x["vol24"])[:5]

    out = {
        "generated_at_utc": now.strftime("%Y-%m-%d %H:%M UTC"),
        "generated_at_cst": now.astimezone().strftime("%Y-%m-%d %H:%M"),
        "counts": {"listed": len(toks), "trading": len(scored), "watchlist": len(wl)},
        "live": scored,
        "watchlist": wl[:120],
        "watchlist_total": len(wl),
        "gainers": [{"symbol": s["symbol"], "chg24": s["chg24"], "price": s["price"]} for s in gainers],
        "losers": [{"symbol": s["symbol"], "chg24": s["chg24"], "price": s["price"]} for s in losers],
        "most_active": [{"symbol": s["symbol"], "vol24": s["vol24"], "price": s["price"]} for s in most_active],
        "method": "Score 0-100 = Liquidity + Activity + Momentum + Adoption + Fair value (20 each). Liquidity/Activity log-scaled vs universe max. Momentum = mean of 24h/6h change clamped to ±15%. Adoption = log supply + tenure (max 365d). Fair value = token price vs underlying share (Yahoo) + multiplier drift bonus. Research only — paper/simulated analysis, no trading.",
        "sources": ["Coinbase Tokenized Stocks API (api.coinbase.com/v1/tokenized-stocks)", "DexScreener API (api.dexscreener.com)", "Yahoo Finance (underlying share price)"],
    }
    json.dump(out, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}: live={len(scored)} watchlist={len(wl)}")
    for s in scored[:10]:
        print(f"  #{s['rank']:2d} {s['symbol']:8s} {s['score']:5.1f} {s['verdict']:6s} ${s['price']:>10,.2f} {s['chg24']:+.2f}% vol {fmt_usd(s['vol24'])} liq {fmt_usd(s['liq'])} prem {s['premium'] if s['premium'] is None else round(s['premium'],2)}")

if __name__ == "__main__":
    main()
