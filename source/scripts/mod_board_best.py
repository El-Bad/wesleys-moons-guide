"""Discoveries board: the moons underlined in green on the whiteboard are highlighted and listed first. (Run after mod_board_icons.py.)"""
import sys
S = sys.argv[1]
p = S + '/build/index.html'; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert a in s, 'MISSING: ' + a[:90]; s = s.replace(a, b, 1)

rep('''const BOARD = {''', '''const BOARD_BEST = {"Plastic stock": ["Fission-C"], "Steel": ["Gratar"], "Lithium": ["Core"], "Rubber": ["Oldred"],
  "Circuit board": ["Cosmocos"], "Copper wiring": ["Filitrios"], "Cables": ["Calist"], "Chemicals": ["Acidir"]};
const BOARD = {''')
rep('''function boardList(a){
  return a.map(n => {''', '''function boardList(a, best){
  best = best || [];
  return [...a].sort((x, y) => best.includes(y) - best.includes(x)).map(n => {
    const b = best.includes(n);''')
rep('''    if (M[n]) return `<a class="chip bchip ${isU(n) ? "u" : "l"}" href="${esc(moonLink(n))}">${img}${isU(n) ? "✓ " : ""}${esc(n)}</a>`;''',
    '''    if (M[n]) return `<a class="chip bchip ${isU(n) ? "u" : "l"}${b ? " best" : ""}" href="${esc(moonLink(n))}"${b ? ' title="Underlined in green on the board: the best place"' : ""}>${img}${isU(n) ? "✓ " : ""}${esc(n)}${b ? " ★" : ""}</a>`;''')
rep('''<td class="bgood">${boardList(BOARD[r][0])}</td>''', '''<td class="bgood">${boardList(BOARD[r][0], BOARD_BEST[r])}</td>''')
rep('''<b>+</b> = good places to look, <b>−</b> = also seen there, but less of it.''',
    '''<b>+</b> = good places to look, <b>−</b> = also seen there, but less of it. <b class="bstar">★</b> = underlined in green on the board (the best spot).''')
rep('''.board td.bless .bchip{''', '''.board .bchip.best{background:rgba(92,194,138,.18);border:2px solid var(--ok);color:var(--ok);font-weight:700}
.board .bstar{color:var(--ok)}
.board td.bless .bchip{''')
open(p, 'w', encoding='utf-8').write(s); print('ok')
