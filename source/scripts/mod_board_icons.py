"""Discoveries board: moon icons on the chips, ingredient item icons per resource, the "less" side in red. (Run after mod_board.py.)"""
import sys
S = sys.argv[1]
p = S + '/build/index.html'; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert a in s, 'MISSING: ' + a[:90]; s = s.replace(a, b, 1)

rep('''function boardList(a){ return a.map(n => M[n] ? moonChip(n) : esc(n)).join(", "); }''',
    '''function boardList(a){
  return a.map(n => {
    const ic = (window.ICONS || {})[n], img = ic ? `<img src="${esc(ic)}" alt="" loading="lazy">` : "";
    if (M[n]) return `<a class="chip bchip ${isU(n) ? "u" : "l"}" href="${esc(moonLink(n))}">${img}${isU(n) ? "✓ " : ""}${esc(n)}</a>`;
    return ic ? `<span class="chip bchip l">${img}${esc(n)}</span>` : `<span class="bnote">${esc(n)}</span>`;
  }).join(" ");
}
function boardRes(r){
  const I = (window.CRAFT.ing[r] || []);
  return `<div class="bres">${I.map(i => i.img ? `<img src="${esc(i.img)}" alt="" title="${esc(i.n)}" loading="lazy">` : "").join("")}<b>${esc(r)}</b></div><div class="rs bitems">${I.map(i => esc(i.n)).join(" · ")}</div>`;
}''')
rep('''<tr><td><b>${esc(r)}</b></td><td>${boardList(BOARD[r][0])}</td><td>${boardList(BOARD[r][1])}</td></tr>''',
    '''<tr><td>${boardRes(r)}</td><td class="bgood">${boardList(BOARD[r][0])}</td><td class="bless">${boardList(BOARD[r][1])}</td></tr>''')
rep('''<th>+ Good</th><th>− Less</th>''', '''<th class="bgood">+ Good</th><th class="bless">− Less</th>''')
rep('''.craftguide{margin:0 0 12px}''', '''.craftguide{margin:0 0 12px}
.board td{vertical-align:middle}
.board .bchip{margin:2px 2px 2px 0;padding:1px 7px 1px 2px}
.board .bchip img{width:20px;height:20px;border-radius:50%;object-fit:cover}
.board td.bless .bchip{border-color:#e0573a;color:#f08a72}
.board th.bless{color:#e0573a}.board th.bgood{color:var(--ok)}
.board .bnote{font-size:12px;color:#f08a72;font-style:italic}
.board .bres{display:flex;align-items:center;gap:4px}.board .bres img{width:30px;height:30px;object-fit:contain}
.board .bres b{margin-left:4px}.board .bitems{font-size:11.5px}''')
open(p, 'w', encoding='utf-8').write(s); print('ok')
