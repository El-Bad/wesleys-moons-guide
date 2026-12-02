"""Make "How crafting works" reachable: always on the Items page (collapsed unless Craftable/Ingredient is picked),
and the recipe "Craft at" line links straight to it."""
import sys
S = sys.argv[1]
p = S + '/build/index.html'; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert a in s, 'MISSING: ' + a[:90]; s = s.replace(a, b, 1)

rep('''`Gratar or Galetry fabricator <span class="rs">(see "How crafting works" above the list)</span>`''',
    '''`Gratar or Galetry fabricator <a href="#item-uses" class="rs" data-craftguide>(how crafting works)</a>`''')
rep('''function craftGuide(){
  const C = window.CRAFT; if (!C) return "";
  return `<div class="callout craftguide"><h2>How crafting works</h2><ul>''',
    '''function craftGuide(open){
  const C = window.CRAFT; if (!C) return "";
  return `<details class="callout craftguide" id="craftguide"${open ? " open" : ""}><summary><h2>How crafting works</h2></summary><ul>''')
rep('''    <li>Both machines share one resource pool, and resources stay saved even after you get fired. You can deposit on Gratar and craft on Galetry.</li>''',
    '''    <li>Both machines share one resource pool, and resources stay saved even after you get fired. You can deposit on Gratar and craft on Galetry.</li>
    <li>Inserted items are used up: you can't take them back out, only spend the resources on recipes. Deposits are stored in the host's save, so they only stick once the game saves (ship takes off, or the host quits from orbit). If the host quits while you're still landed, that day's deposits are lost.</li>''')
rep('''<tr><td>${moonChip(a)}</td><td>${esc(w)}</td><td>${moonChip(b)}</td></tr>`).join("")}</tbody></table></div>`;''',
    '''<tr><td>${moonChip(a)}</td><td>${esc(w)}</td><td>${moonChip(b)}</td></tr>`).join("")}</tbody></table></details>`;''')
rep('''${itemFilter.t === "Craftable" || itemFilter.t === "Ingredient" ? craftGuide() : ""}''',
    '''${craftGuide(itemFilter.t === "Craftable" || itemFilter.t === "Ingredient" || itemFilter.open)}''')
rep('''let itemFilter = {q: "", t: "useful"};''', '''let itemFilter = {q: "", t: "useful"};
document.addEventListener("click", e => {
  const a = e.target.closest && e.target.closest("[data-craftguide]"); if (!a) return;
  e.preventDefault(); itemFilter.t = "Craftable"; itemFilter.q = "";
  if (location.hash !== "#item-uses") location.hash = "item-uses"; else renderItems();
  setTimeout(() => { const g = $("#craftguide"); if (g){ g.open = true; window.scrollTo(0, g.getBoundingClientRect().top + scrollY - 120); } }, 120);
});''')
rep('''.craftguide{margin:0 0 12px}''', '''.craftguide{margin:0 0 12px}
.craftguide summary{cursor:pointer;list-style:none}.craftguide summary::-webkit-details-marker{display:none}
.craftguide summary h2{display:inline}.craftguide summary::after{content:" ▸ show";font:600 12px var(--font-mono);color:var(--accent)}
.craftguide[open] summary::after{content:" ▾ hide"}''')
open(p, 'w', encoding='utf-8').write(s); print('ok')
