"""Fill in item pictures that are missing: page image from the Wesley's Moons wiki, then the Lethal Company wiki.
Writes build/img/I_*.webp and sets 'img' in build/data/moons.json (items) and build/data/items.json.
usage: python scripts/fetch_item_icons.py <source dir>     (run after build_items.py / build_crafting.py)"""
import sys, os, re, io, json, hashlib, urllib.request, urllib.parse
from PIL import Image
S = sys.argv[1]; D = os.path.join(S, 'build', 'data'); OUT = os.path.join(S, 'build', 'img')
UA = {'User-Agent': 'field-guide-builder/1.0'}
WIKIS = ['https://wesleysmoons.wiki.gg/api.php', 'https://lethal.miraheze.org/w/api.php']
ALIAS = {'Masks (Item)': ['Masks', 'Comedy', 'Tragedy'], 'Operating panel': ['Untampered operating panel'], 'Body': ['Ragdoll', 'Dead body'],
         'Radar-booster': ['Radar booster', 'Radar-booster'], 'Radar booster': ['Radar-booster', 'Radar booster'], 'Key': ['Key (item)', 'Key'],
         'PolarMilk&trade;': ['PolarMilk', 'PolarMilk™'], 'Ammo': ['Shotgun shell', 'Ammo'], 'Shotgun shell': ['Ammo', 'Shotgun shell'],
         'Heart': ['Heart (item)', 'Heart'], 'Bone': ['Bone (item)', 'Bone'], 'Foot': ['Foot (item)', 'Foot'], 'Hand': ['Hand (item)', 'Hand'], 'Knee': ['Knee (item)', 'Knee'],
         'Egg': ['Easter egg', 'Egg'], 'Maneater': ['Maneater'], 'Mapper': ['Mapper', 'Mapper tool'], 'Lockpicker': ['Lockpicker'],
         'Failsafe floppy disc': ['Failsafe floppy disk', 'Failsafe floppy disc'], 'Blank floppy disc': ['Blank floppy disc', 'Blank floppy disk']}

def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
def variants(n):
    base = [n.replace('&trade;', '')] + ALIAS.get(n, [])
    out = []
    for b in base:
        for v in (b, b.replace(' ', '-'), b.replace('-', ' '), b.capitalize()):
            if v not in out: out.append(v)
    return out
def pageimage(api, titles):
    q = api + '?action=query&format=json&formatversion=2&redirects=1&prop=pageimages|images&piprop=thumbnail|name&pithumbsize=240&imlimit=50&titles=' + urllib.parse.quote('|'.join(titles))
    js = json.loads(get(q)); pages = js.get('query', {}).get('pages', [])
    for t in titles:   # keep the caller's order
        for p in pages:
            if p.get('missing'): continue
            nm = p.get('title', '')
            if nm.lower() != t.lower() and not any(r.get('to', '').lower() == nm.lower() and r.get('from', '').lower() == t.lower() for r in js['query'].get('redirects', [])) and not any(n.get('to', '').lower() == nm.lower() for n in js['query'].get('normalized', [])):
                continue
            th = p.get('thumbnail', {}).get('source')
            if th: return th, nm
            # no page image: first file whose name looks like the item
            key = re.sub(r'[^a-z]', '', t.lower())[:6]
            for im in p.get('images', []):
                f = im['title']
                if key and key in re.sub(r'[^a-z]', '', f.lower()) and re.search(r'\.(png|webp|jpg|gif)$', f, re.I):
                    ii = json.loads(get(api + '?action=query&format=json&formatversion=2&prop=imageinfo&iiprop=url&iiurlwidth=240&titles=' + urllib.parse.quote(f)))
                    u = ii['query']['pages'][0].get('imageinfo', [{}])[0]
                    if u.get('thumburl') or u.get('url'): return u.get('thumburl') or u['url'], nm
    return None, None

mj = json.load(open(os.path.join(D, 'moons.json'), encoding='utf-8'))
items_path = os.path.join(D, 'items.json'); ij = json.load(open(items_path, encoding='utf-8')) if os.path.exists(items_path) else None
# pictures already downloaded from the Wesley's Moons wiki (build/imgmap.json), and a few name stand-ins
LOCAL = {'PolarMilk&trade;': 'PolarMilk™.png', 'Operating panel': 'Untampered_operating_panel.png', 'Adrenaline stim': 'Adrenaline-stim.png', 'Health stim': 'Health-stim.png',
         'Pulatrum spore emitter': 'Pulatrum_spore-emitter.png', 'Advanced flashlight': 'Advanced-flashlight.png', 'Fog reducer': 'Fog-reducer.png', 'De-weed': 'De-weed_bottle.png',
         'Pesticide sprinkler': 'Pesticide-sprinkler.png', 'Failsafe floppy disc': 'Failsafe_floppy_disk.png', 'Blank floppy disc': 'White_floppy_disk.png'}
SAME_AS = {'Double-barrel shotgun': 'Shotgun'}
FILES = {'Spray paint': 'File:Spraycan Icon.png', 'TZP-Inhalant': 'File:TZP Icon.png'}   # Lethal Company wiki file names
IM = json.load(open(os.path.join(S, 'build', 'imgmap.json'), encoding='utf-8'))
byname = {v['n']: v for v in mj['items'].values()}
done = 0
for k, v in mj['items'].items():
    if v.get('img'): continue
    if v['n'] in LOCAL and LOCAL[v['n']] in IM:
        v['img'] = 'img/' + os.path.basename(IM[LOCAL[v['n']]]); done += 1
        if ij is not None and k in ij: ij[k]['img'] = v['img']
        continue
    found = None
    if v['n'] in FILES:
        ii = json.loads(get(WIKIS[1] + '?action=query&format=json&formatversion=2&prop=imageinfo&iiprop=url&iiurlwidth=240&titles=' + urllib.parse.quote(FILES[v['n']])))['query']['pages'][0]['imageinfo'][0]
        found = (ii.get('thumburl') or ii['url'], FILES[v['n']], WIKIS[1])
    for api in ([] if found else WIKIS):
        try: url, page = pageimage(api, variants(v['n']))
        except Exception as e: print('  err', v['n'], api, e); continue
        if url: found = (url, page, api); break
    if not found and v['n'] in SAME_AS and byname.get(SAME_AS[v['n']], {}).get('img'):
        v['img'] = byname[SAME_AS[v['n']]]['img']; done += 1
        if ij is not None and k in ij: ij[k]['img'] = v['img']
        continue
    if not found: print('MISSING', v['n']); continue
    url, page, api = found
    outn = 'I_' + re.sub(r'[^A-Za-z0-9]', '_', v['n'])[:40] + '-' + hashlib.md5(url.encode()).hexdigest()[:6] + '.webp'
    path = os.path.join(OUT, outn)
    if not os.path.exists(path):
        im = Image.open(io.BytesIO(get(url))); im = im.convert('RGBA') if im.mode in ('P', 'LA', 'L') else im
        im.thumbnail((240, 240)); im.save(path, 'WEBP', quality=82)
    v['img'] = 'img/' + outn; done += 1
    if ij is not None and k in ij: ij[k]['img'] = v['img']
    print('ok', v['n'], '<-', page, '(' + api.split('/')[2] + ')')
json.dump(mj, open(os.path.join(D, 'moons.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
if ij is not None: json.dump(ij, open(items_path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('filled', done)
