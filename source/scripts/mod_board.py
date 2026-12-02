"""Add the in-game "Discoveries" whiteboard (where crew found each crafting material) to How crafting works."""
import sys
S = sys.argv[1]
p = S + '/build/index.html'; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert a in s, 'MISSING: ' + a[:90]; s = s.replace(a, b, 1)

rep('''function craftGuide(open){''', '''const BOARD = {
  "Plastic stock": [["Fission-C", "Filitrios", "Cubatres"], ["Oldred", "Hyve", "Centrus", "Trite"]],
  "Steel": [["Gratar", "Oldred", "Release"], ["Narcotic", "Extort", "Trite"]],
  "Lithium": [["Dreck", "Core"], ["Lecaro", "Infernis"]],
  "Rubber": [["Oldred"], ["Alcatras", "Fission-C", "Utril", "Filitrios", "basically everywhere"]],
  "Circuit board": [["Artifice", "Cosmocos", "Desolation", "Utril"], ["Centrus (not sure)", "Vindict"]],
  "Copper wiring": [["Asteroid-13", "Trite", "Filitrios", "Utril"], ["Gloom", "Vow"]],
  "Cables": [["Calist", "Crowd", "Polarus"], ["Repress", "Trite"]],
  "Chemicals": [["Acidir", "Utril"], ["Fission-C"]]
};
function boardList(a){ return a.map(n => M[n] ? moonChip(n) : esc(n)).join(", "); }
function craftGuide(open){''')
rep('''    <h3>Where to find each material</h3>''', '''    <h3>Discoveries board (the whiteboard in the ship)</h3>
    <p class="rs" style="margin:0 0 4px">What the crew wrote down from scans and sightings. The board itself says it "might have inaccuracies". <b>+</b> = good places to look, <b>−</b> = also seen there, but less of it.</p>
    <table class="board"><thead><tr><th>Resource</th><th>+ Good</th><th>− Less</th></tr></thead><tbody>${C.res.filter(r => BOARD[r]).map(r => `<tr><td><b>${esc(r)}</b></td><td>${boardList(BOARD[r][0])}</td><td>${boardList(BOARD[r][1])}</td></tr>`).join("")}</tbody></table>
    <h3>Where to find each material</h3>''')
open(p, 'w', encoding='utf-8').write(s); print('ok')
