let DATA = null;
let sortKey = "rank", sortDir = 1;

const $ = (s) => document.querySelector(s);
const fmtUSD = (v) => {
  if (v === null || v === undefined) return "—";
  if (v >= 1e9) return "$" + (v / 1e9).toFixed(2) + "B";
  if (v >= 1e6) return "$" + (v / 1e6).toFixed(2) + "M";
  if (v >= 1e3) return "$" + (v / 1e3).toFixed(1) + "K";
  return "$" + v.toFixed(2);
};
const fmtPrice = (v) => (v === null || v === undefined ? "—" : "$" + Number(v).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }));
const fmtChg = (v) => (v === null || v === undefined ? "—" : (v >= 0 ? "+" : "") + v.toFixed(2) + "%");
const chgCls = (v) => (v === null || v === undefined ? "muted" : v >= 0 ? "up" : "down");
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const icon = (s, cls) => `<img src="${esc(s.icon || "")}" alt="" onerror="this.style.display='none'" ${cls || ""}>`;

function renderStats() {
  $("#cListed").textContent = DATA.counts.listed;
  $("#cTrading").textContent = DATA.counts.trading;
  $("#cWatch").textContent = DATA.counts.watchlist;
  $("#cTop").textContent = DATA.live.length ? DATA.live[0].score.toFixed(0) + " / 100" : "—";
  $("#genTime").textContent = "updated " + DATA.generated_at_utc;
  $("#methodText").textContent = DATA.method;
  $("#sourcesText").textContent = "Sources: " + DATA.sources.join(" · ");
  $("#watchNote").textContent = `These ${DATA.counts.watchlist} tokens are listed by Coinbase but have no DEX pair yet. Showing the top ${DATA.watchlist.length} by minted supply. The agent keeps them on watch by supply and tenure.`;
}

function renderMovers() {
  const li = (arr, key, fmt) => arr.map((x) =>
    `<li data-sym="${esc(x.symbol)}"><span class="sym">${esc(x.symbol)}</span><span class="${chgCls(x[key])}">${fmt(x)}</span></li>`).join("");
  $("#gainers").innerHTML = li(DATA.gainers, "chg24", (x) => fmtChg(x.chg24) + ` <span class="muted">· ${fmtPrice(x.price)}</span>`);
  $("#losers").innerHTML = li(DATA.losers, "chg24", (x) => fmtChg(x.chg24) + ` <span class="muted">· ${fmtPrice(x.price)}</span>`);
  $("#active").innerHTML = li(DATA.most_active, "vol24", (x) => fmtUSD(x.vol24) + ` <span class="muted">· ${fmtPrice(x.price)}</span>`);
  document.querySelectorAll(".mover-card li").forEach((el) =>
    el.addEventListener("click", () => openDrawer(el.dataset.sym)));
}

function filteredRows() {
  const q = $("#q").value.trim().toLowerCase();
  let rows = DATA.live.slice();
  if (q) rows = rows.filter((s) => s.symbol.toLowerCase().includes(q) || s.name.toLowerCase().includes(q) || (s.sector || "").toLowerCase().includes(q));
  rows.sort((a, b) => {
    const av = a[sortKey], bv = b[sortKey];
    if (av === null || av === undefined) return 1;
    if (bv === null || bv === undefined) return -1;
    return (av > bv ? 1 : av < bv ? -1 : 0) * sortDir;
  });
  return rows;
}

function renderTable() {
  const rows = filteredRows();
  $("#noResults").hidden = rows.length > 0;
  $("#rankBody").innerHTML = rows.map((s) => `
    <tr data-sym="${esc(s.symbol)}">
      <td>${s.rank}</td>
      <td><div class="stockcell">${icon(s)}<div><div class="sym">${esc(s.symbol)}</div><div class="nm">${esc(s.name)}</div></div><span class="sector">${esc(s.sector)}</span></div></td>
      <td>${fmtPrice(s.price)}</td>
      <td class="${chgCls(s.chg24)}">${fmtChg(s.chg24)}</td>
      <td>${fmtUSD(s.vol24)}</td>
      <td>${fmtUSD(s.liq)}</td>
      <td>${s.supply ? Number(s.supply).toLocaleString("en-US", { maximumFractionDigits: 0 }) : "0"}</td>
      <td><div class="scorebar"><div class="bar"><i style="width:${s.score}%"></i></div><b>${s.score.toFixed(1)}</b></div></td>
      <td><span class="badge ${s.vclass}">${esc(s.verdict)}</span></td>
    </tr>`).join("");
  document.querySelectorAll("#rankBody tr").forEach((tr) =>
    tr.addEventListener("click", () => openDrawer(tr.dataset.sym)));
}

function renderWatch() {
  $("#watchBody").innerHTML = DATA.watchlist.map((w) => `
    <tr data-sym="${esc(w.symbol)}">
      <td><div class="stockcell">${icon(w)}<div><div class="sym">${esc(w.symbol)}</div><div class="nm">${esc(w.name)}</div></div><span class="sector">${esc(w.sector)}</span></div></td>
      <td>${esc(w.sector)}</td>
      <td>${w.supply ? Number(w.supply).toLocaleString("en-US", { maximumFractionDigits: 0 }) : "0"}</td>
      <td>${w.tenure}d</td>
      <td>${w.multiplier ? Number(w.multiplier).toFixed(4) : "1.0000"}</td>
      <td><span class="badge grey">Not trading yet</span></td>
    </tr>`).join("");
}

function openDrawer(sym) {
  const s = DATA.live.find((x) => x.symbol === sym);
  const w = !s && DATA.watchlist.find((x) => x.symbol === sym);
  const d = $("#drawer"), o = $("#overlay");
  let html = "";
  if (s) {
    const bsc = "https://basescan.org/token/" + s.contract;
    html = `
    <div class="d-head">${icon(s)}<div><h2>${esc(s.name)}</h2><div class="sub">${esc(s.symbol)} · ${esc(s.sector)} · ISIN ${esc(s.isin || "—")}</div></div></div>
    <div class="d-score">${s.score.toFixed(1)}<small> / 100</small> <span class="badge ${s.vclass}">${esc(s.verdict)}</span></div>
    <p class="d-thesis">${esc(s.thesis)}</p>
    <div class="d-sec">Agent signals</div>
    ${s.signals.map((g) => `<div class="sig"><div class="row"><b>${esc(g.name)}</b><span>${g.score.toFixed(1)} / 20</span></div><div class="bar"><i style="width:${g.score * 5}%"></i></div><div class="det">${esc(g.detail)}</div></div>`).join("")}
    <div class="d-sec">Bull case</div>
    <ul class="bb bull">${s.bulls.map((b) => `<li>${esc(b)}</li>`).join("")}</ul>
    <div class="d-sec">Bear case / risks</div>
    <ul class="bb bear">${s.bears.map((b) => `<li>${esc(b)}</li>`).join("")}</ul>
    <div class="d-sec">Key numbers</div>
    <div class="kv">
      <div><span>Token price</span><b>${fmtPrice(s.price)}</b></div>
      <div><span>Underlying share</span><b>${s.underlying ? fmtPrice(s.underlying) : "—"}</b></div>
      <div><span>Premium / discount</span><b class="${chgCls(s.premium === null ? null : -s.premium)}">${s.premium === null ? "—" : (s.premium >= 0 ? "+" : "") + s.premium.toFixed(2) + "%"}</b></div>
      <div><span>24h / 6h / 1h</span><b>${fmtChg(s.chg24)} / ${fmtChg(s.chg6)} / ${fmtChg(s.chg1)}</b></div>
      <div><span>24h volume</span><b>${fmtUSD(s.vol24)}</b></div>
      <div><span>Liquidity</span><b>${fmtUSD(s.liq)}</b></div>
      <div><span>24h trades</span><b>${s.txns24 ? s.txns24.toLocaleString() : "—"}</b></div>
      <div><span>Market cap / FDV</span><b>${fmtUSD(s.mcap || s.fdv)}</b></div>
      <div><span>Minted supply</span><b>${s.supply ? Number(s.supply).toLocaleString("en-US", { maximumFractionDigits: 0 }) : "0"}</b></div>
      <div><span>Multiplier</span><b>${s.multiplier ? Number(s.multiplier).toFixed(4) : "1.0000"}</b></div>
      <div><span>Days live</span><b>${s.tenure}d</b></div>
      <div><span>Top DEX</span><b>${esc(s.dex || "—")}</b></div>
    </div>
    <div class="d-sec">Paper trade simulator — simulated only</div>
    <div class="paper">
      <label>Hypothetical notional (USD) — no real money, no execution</label>
      <input id="paperAmt" type="number" value="1000" min="1" step="100">
      <div class="out" id="paperOut"></div>
      <p class="note">This simulator only does arithmetic on live prices. It never trades and never touches a wallet.</p>
    </div>
    <div class="d-sec">Onchain</div>
    <div class="kv">
      <div><span>Contract</span><b><a href="${bsc}" target="_blank" rel="noopener">${esc(s.contract.slice(0, 10))}…${esc(s.contract.slice(-6))}</a></b></div>
      <div><span>DEX pair</span><b><a href="${esc(s.pair_url || "#")}" target="_blank" rel="noopener">DexScreener ↗</a></b></div>
    </div>`;
    $("#drawerBody").innerHTML = html;
    const upd = () => {
      const amt = parseFloat($("#paperAmt").value) || 0;
      const tokens = s.price ? amt / s.price : 0;
      const pnl = (s.chg24 === null || s.chg24 === undefined) ? null : amt * s.chg24 / 100;
      $("#paperOut").innerHTML = `<b>${tokens.toLocaleString("en-US", { maximumFractionDigits: 2 })} ${esc(s.symbol)}</b> for $${amt.toLocaleString()} at ${fmtPrice(s.price)}` +
        (pnl === null ? "" : `<br>Simulated 24h P&amp;L at ${fmtChg(s.chg24)}: <b class="${chgCls(pnl)}">${pnl >= 0 ? "+" : "−"}$${Math.abs(pnl).toLocaleString("en-US", { maximumFractionDigits: 2 })}</b>`);
    };
    $("#paperAmt").addEventListener("input", upd);
    upd();
  } else if (w) {
    html = `
    <div class="d-head">${icon(w)}<div><h2>${esc(w.name)}</h2><div class="sub">${esc(w.symbol)} · ${esc(w.sector)} · ISIN ${esc(w.isin || "—")}</div></div></div>
    <div class="d-score"><span class="badge grey">Not trading yet</span></div>
    <p class="d-thesis">This token is listed by Coinbase but has no live DEX pair on Base yet, so the agent cannot score it on market data. It stays on the watchlist — ranked here by minted supply (${w.supply ? Number(w.supply).toLocaleString() : 0} tokens) and tenure (${w.tenure} days live). The moment a pair appears, the agent scores it like the rest.</p>
    <div class="d-sec">Key numbers</div>
    <div class="kv">
      <div><span>Minted supply</span><b>${w.supply ? Number(w.supply).toLocaleString("en-US", { maximumFractionDigits: 0 }) : "0"}</b></div>
      <div><span>Multiplier</span><b>${w.multiplier ? Number(w.multiplier).toFixed(4) : "1.0000"}</b></div>
      <div><span>Days live</span><b>${w.tenure}d</b></div>
      <div><span>Contract</span><b><a href="https://basescan.org/token/${w.contract}" target="_blank" rel="noopener">${esc(w.contract.slice(0, 10))}…${esc(w.contract.slice(-6))}</a></b></div>
    </div>`;
    $("#drawerBody").innerHTML = html;
  }
  d.hidden = false; o.hidden = false;
  document.body.style.overflow = "hidden";
}
function closeDrawer() {
  $("#drawer").hidden = true; $("#overlay").hidden = true;
  document.body.style.overflow = "";
}
$("#drawerClose").addEventListener("click", closeDrawer);
$("#overlay").addEventListener("click", closeDrawer);
document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDrawer(); });

document.querySelectorAll("#rankTable thead th").forEach((th) => {
  th.addEventListener("click", () => {
    const k = th.dataset.sort;
    if (sortKey === k) sortDir *= -1; else { sortKey = k; sortDir = k === "rank" ? 1 : -1; }
    renderTable();
  });
});
$("#q").addEventListener("input", renderTable);

fetch("data.json").then((r) => r.json()).then((d) => {
  DATA = d;
  renderStats(); renderMovers(); renderTable(); renderWatch();
}).catch((e) => {
  document.body.innerHTML = "<p style='padding:40px'>Failed to load live data (data.json). Run <code>python3 agent.py</code> first.</p>";
});
