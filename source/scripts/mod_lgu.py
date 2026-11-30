"""Upgrades tab: everything in the Lategame Upgrades store with price and effect per level (data from build_lgu.py)."""
import sys
S = sys.argv[1]
p = S + '/build/index.html'; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert a in s, 'MISSING: ' + a[:90]; s = s.replace(a, b, 1)

rep('''      <a href="#lore" data-tab="lore">Lore</a>''', '''      <a href="#upgrades" data-tab="upgrades">Upgrades</a>
      <a href="#lore" data-tab="lore">Lore</a>''')
rep('''  <section class="view" id="v-lore"></section>''', '''  <section class="view" id="v-lore"></section>
  <section class="view" id="v-lgu"></section>''')
rep('''  else if (h === "lore"){ $("#v-lore").classList.add("on"); renderLore(); }''',
    '''  else if (h === "upgrades"){ $("#v-lgu").classList.add("on"); renderLgu(); }
  else if (h === "lore"){ $("#v-lore").classList.add("on"); renderLore(); }''')
rep('''window.LORE = mj.lore || [];''', '''window.LORE = mj.lore || []; window.LGU = mj.lgu || null;''')

rep('''function renderLore(focus){''', r'''let lguQ = "";
function lguVals(v, u){
  const sign = u.startsWith("−") ? "−" : u.startsWith("+") ? "+" : "", pct = u.endsWith("%") ? "%" : "";
  const f = v.findIndex(x => x !== null);
  return v.map((x, i) => x === null ? "–" : (i === f ? sign : "") + x).join(" / ") + pct;
}
function renderLgu(){
  const L = window.LGU; const el = $("#v-lgu");
  if (!L){ el.innerHTML = "<p>No Lategame Upgrades data in this build.</p>"; return; }
  const I = L.info, q = lguQ.toLowerCase();
  const hit = u => !q || (u.n + " " + u.d + " " + (u.fx || []).map(f => f.l).join(" ") + " " + (u.tiers || []).join(" ") + " " + (u.note || "")).toLowerCase().includes(q);
  const row = u => {
    const tot = u.p.reduce((a, b) => a + b, 0);
    const lv = u.p.length;
    const fx = (u.fx || []).map(f => `<div class="lfx"><span>${esc(f.l)}</span><b>${lguVals(f.v, f.u)}</b></div>`).join("");
    const tiers = (u.tiers || []).length ? `<ol class="ltiers">${u.tiers.map((t, i) => `<li${i >= lv ? ' class="nolv"' : ""}><span>Lv ${i + 1}</span>${esc(t)}</li>`).join("")}</ol>` : "";
    return `<tr id="lgu-${u.n.replace(/\W+/g, "-").toLowerCase()}"><td class="ln"><b>${esc(u.n)}</b><small>${lv === 1 ? "one-time" : lv + " levels"}</small></td>
      <td class="ld">${u.d}${u.note ? `<div class="lnote">${esc(u.note)}</div>` : ""}</td>
      <td class="lp"><b>${u.p.join(" / ")}</b>${lv > 1 ? `<small>total ${tot.toLocaleString()}</small>` : ""}</td>
      <td class="le">${fx}${tiers}${!fx && !tiers ? '<span class="lmuted">—</span>' : ""}</td></tr>`;
  };
  const cats = L.cats.map(c => { const rows = L.up.filter(u => u.cat === c && hit(u)); return rows.length ? `<h2>${esc(c)}</h2><table class="lgut"><thead><tr><th>Upgrade</th><th>What it does</th><th>Price per level</th><th>Effect per level</th></tr></thead><tbody>${rows.map(row).join("")}</tbody></table>` : ""; }).join("");
  const items = L.items.filter(x => !q || (x.n + " " + x.d).toLowerCase().includes(q));
  el.innerHTML = `<div class="lgu"><h1 style="font-size:24px;margin:0">Lategame store</h1>
    <div class="big">
      <p>Everything in the <b>Lategame Upgrades</b> store${I.ver ? ` (v${esc(I.ver)})` : ""}, with the prices and values from this modpack's config. Open it from the ship terminal with <code>lgu</code> (or <code>lategame store</code>).</p>
      <ul>
        <li><b>How to read it:</b> numbers go level 1 / level 2 / level 3…, and level 1 is the first purchase. So “Price 750 / 600 / 800” means 750 to buy it, then 600 for level 2, then 800 for level 3.</li>
        <li>${I.shared ? "<b>Upgrades are shared:</b> one purchase works for the whole crew." : "Some upgrades only apply to the player who buys them."}</li>
        <li>${I.keep ? "Upgrades are kept after you get fired." : "<b>You lose all upgrades when you get fired.</b>"}${I.refund ? " Levels can be refunded." : ""}</li>
        <li>Each upgrade has a ${I.sale}% chance to be on sale, for ${I.saleRange[0]}–${I.saleRange[1]}% off.${I.random ? " Only a random selection of upgrades is in the store at a time." : ""}</li>
      </ul>
    </div>
    <div class="lorefilter"><input type="search" id="lguq" class="tf" style="margin:0;width:min(320px,100%)" placeholder="Search upgrades (shotgun, stamina, scrap…)" value="${esc(lguQ)}" aria-label="Search upgrades"></div>
    ${cats}
    ${items.length ? `<h2>Store items and services</h2><table class="lgut"><thead><tr><th>Item</th><th>What it does</th><th>Price</th><th></th></tr></thead><tbody>${items.map(x => `<tr><td class="ln"><b>${esc(x.n)}</b></td><td class="ld">${x.d}</td><td class="lp"><b>${esc(String(x.p))}</b></td><td></td></tr>`).join("")}</tbody></table>` : ""}
    ${!cats && !items.length ? `<p>No upgrades match “${esc(lguQ)}”.</p>` : ""}</div>`;
  const qi = $("#lguq"); qi.oninput = () => { lguQ = qi.value; const pos = qi.selectionStart; renderLgu(); const n = $("#lguq"); n.focus(); n.setSelectionRange(pos, pos); };
}
function renderLore(focus){''')

rep('''.lore{max-width:1180px}''', '''.lore{max-width:1180px}
.lgu{max-width:1240px}
.lgu .big{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:10px 16px;margin:8px 0 12px;font-size:14.5px}
.lgu .big p{margin:4px 0 6px}.lgu .big ul{margin:0;padding-left:20px}.lgu .big li{margin:3px 0}
.lgu h2{font-size:19px;margin:18px 0 6px}
.lgu code{font:12.5px var(--font-mono);background:var(--bg);border:1px solid var(--line);border-radius:4px;padding:0 4px}
.lgut{width:100%;border-collapse:collapse;font-size:14px;background:var(--panel);border:1px solid var(--line);border-radius:var(--radius)}
.lgut th{text-align:left;font:600 11px var(--font-mono);text-transform:uppercase;letter-spacing:.06em;color:var(--muted);padding:7px 10px;border-bottom:1px solid var(--line)}
.lgut td{padding:8px 10px;border-top:1px solid var(--line);vertical-align:top}
.lgut td.ln{width:170px}.lgut td.ln b{display:block}.lgut td.ln small,.lgut td.lp small{color:var(--muted);font-size:12px;display:block}
.lgut td.ld{max-width:380px}
.lgut td.lp{white-space:nowrap;font-family:var(--font-mono);font-size:13px}
.lgut td.lp b{color:var(--accent)}
.lgut .lnote{color:var(--muted);font-size:12.5px;margin-top:3px}
.lfx{display:flex;justify-content:space-between;gap:12px;font-size:13.5px;padding:1px 0}
.lfx span{color:var(--muted)}.lfx b{font-family:var(--font-mono);font-size:13px;white-space:nowrap}
.ltiers{margin:0;padding:0;list-style:none;font-size:13px}.ltiers li{margin:2px 0}.ltiers li span{font:600 11px var(--font-mono);color:var(--accent);margin-right:6px}
.ltiers li.nolv{opacity:.6}
.lmuted{color:var(--muted)}
@media (max-width:760px){.lgut thead{display:none}.lgut tr{display:block;border-top:1px solid var(--line);padding:6px 0}.lgut td{display:block;border:0;padding:3px 10px;width:auto!important;max-width:none}}''')
open(p, 'w', encoding='utf-8').write(s); print('ok')
