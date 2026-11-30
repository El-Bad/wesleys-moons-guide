"""Lategame Upgrades store -> moons.json 'lgu'. Reads the LGU config (com.malco.lethalcompany.moreshipupgrades.cfg) so prices and
per-level values match the modpack.
  python -X utf8 scripts/build_lgu.py . <path to cfg> [<path to LGU manifest.json>]
Level 1 = the first purchase. "Initial X" applies at level 1, "Incremental X" is added for every level after it.
"""
import sys, re, json
S, CFG = sys.argv[1], sys.argv[2]
VER = json.load(open(sys.argv[3], encoding='utf-8-sig'))['version_number'] if len(sys.argv) > 3 else ''
C = {}; sec = None
for line in open(CFG, encoding='utf-8'):
    line = line.strip()
    m = re.match(r'^\[(.*)\]$', line)
    if m: sec = m.group(1); C.setdefault(sec, {}); continue
    if sec and '=' in line and not line.startswith('#'):
        k, v = [x.strip() for x in line.split('=', 1)]; C[sec][k] = v

def num(x):
    x = round(float(x), 2); return int(x) if x == int(x) else x
def A(s, k): return float(C[s][k])
def prices(s):
    c = C[s]; k = next((k for k in c if k.startswith('Price of each additional upgrade')), None)
    if k: return [int(float(p)) for p in c[k].split(',') if p.strip()]
    k = next(k for k in c if re.match(r'^Price of .* Upgrade$', k))
    return [int(float(c[k]))]
def lin(a, b, n, start=0, f=lambda v: v):
    """value per level: a at level `start`+1, +b each level after; None before it is unlocked"""
    return [None if i < start else num(f(a + b * (i - start))) for i in range(n)]

U = []
def up(cat, name, d, fx=None, note='', tiers=None, pr=None):
    s = C[name]; en = next((v for k, v in s.items() if k.startswith('Enable')), 'true')
    if en.lower() != 'true': return
    p = pr or prices(name); n = len(p)
    U.append({'cat': cat, 'n': name, 'd': d, 'p': p, 'fx': [{'l': l, 'v': v, 'u': u} for l, v, u in (fx(n) if fx else [])], 'note': note, 'tiers': tiers or []})

MOVE, SURV, COMBAT, SHIP, MONEY, TOOLS = 'Movement and stamina', 'Survival', 'Combat', 'Ship and terminal', 'Loot and money', 'Items and tools'
II = lambda s, a, b: (A(s, a), A(s, b))  # initial, incremental

def simple(cat, name, d, label, ini, inc, unit, note=''):
    up(cat, name, d, lambda n: [(label, lin(A(name, ini), A(name, inc), n), unit)], note=note)

# ---- movement
up(MOVE, 'Running Shoes', 'Move faster. At max level your footsteps are quieter.',
   lambda n: [('Movement speed', lin(A('Running Shoes', 'Movement Speed Unlock'), A('Running Shoes', 'Movement Speed Increment'), n), '+')],
   note=f"Max level: footstep noise reduced by {num(A('Running Shoes', 'Noise Reduction'))}.")
up(MOVE, 'Bigger Lungs', 'Sprint for longer. Later levels also regenerate stamina faster and make jumping cost less stamina.', lambda n: [
    ('Extra sprint time (s)', lin(A('Bigger Lungs', 'Sprint Time Unlock'), A('Bigger Lungs', 'Sprint Time Increment'), n), '+'),
    ('Stamina regen', lin(A('Bigger Lungs', 'Stamina Regeneration Increase'), A('Bigger Lungs', 'Incremental stamina regeneration increase'), n,
                          int(A('Bigger Lungs', 'Level of Bigger Lungs to apply stamina regeneration')), lambda v: (v - 1) * 100), '+%'),
    ('Jump stamina cost', lin(A('Bigger Lungs', 'Stamina cost decrease on jumps'), -A('Bigger Lungs', 'Incremental stamina cost decrease on jumps'), n,
                              int(A('Bigger Lungs', 'Level of Bigger Lungs to apply stamina cost decrease on jumps')), lambda v: (1 - v) * 100), '−%')])
up(MOVE, 'Strong Legs', 'Jump higher.', lambda n: [('Jump force', lin(A('Strong Legs', 'Jump Force Unlock'), A('Strong Legs', 'Jump Force Increment'), n), '+')])
bm = C['Back Muscles'].get('Upgrade Mode for Back Muscles', 'ReduceWeight')
up(MOVE, 'Back Muscles', 'Carried items feel lighter.' if bm == 'ReduceWeight' else f'Weight penalties reduced (mode: {bm}).',
   lambda n: [('Carry weight', lin(A('Back Muscles', 'Carry Weight Multiplier'), -A('Back Muscles', 'Carry Weight Increment'), n, 0, lambda v: (1 - v) * 100), '−%')])
up(MOVE, 'Deeper Pockets', 'Carry extra two-handed items in your inventory.' + (' Wheelbarrows can be pocketed too.' if C['Deeper Pockets'].get('Allow wheelbarrows to be stored in deeper pockets') == 'true' else ''),
   lambda n: [('Extra two-handed slots', lin(*II('Deeper Pockets', 'Initial carry capacity increase', 'Incremental carry capacity increase'), n), '+')])
simple(MOVE, 'Hiking Boots', 'Less slowdown walking uphill.', 'Uphill slowdown', 'Initial Uphill Slope Debuff Decrease', 'Incremental Uphill Slope Debuff Decrease', '−%')
simple(MOVE, 'Carbon Kneejoints', 'Less slowdown while crouching (100% = crouch at walking speed).', 'Crouch slowdown', 'Initial Crouch Movement Speed Debuff Decrease', 'Incremental Crouch Movement Speed Debuff Decrease', '−%')
simple(MOVE, 'Rubber Boots', 'Less slowdown in water and quicksand (100% = no slowdown).', 'Water slowdown', 'Initial Movement Hinderance Decrease', 'Incremental Movement Hinderance Decrease', '−%')
simple(MOVE, 'Traction Boots', 'More grip, so you change direction faster.', 'Traction', 'Initial Traction Increase', 'Incremental Traction Increase', '+%')
simple(MOVE, 'Climbing Gloves', 'Climb ladders faster.', 'Climb speed', 'Initial value added to the players climbing speed', 'Incremental value added to the players climbing speed', '+')
simple(MOVE, 'Oxygen Canisters', 'Use up oxygen more slowly underwater.', 'Oxygen use', 'Initial Oxygen Consumption Decrease', 'Incremental Oxygen Consumption Decrease', '−%')
simple(MOVE, 'Jet Fuel', 'Jetpack speeds up faster.', 'Jetpack acceleration', 'Initial Acceleration Increase', 'Incremental Acceleration Increase', '+%')
simple(MOVE, 'Jetpack Thrusters', 'Jetpack has a higher top speed.', 'Jetpack top speed', 'Initial Maximum Speed Increase', 'Incremental Maximum Speed Increase', '+%')

# ---- survival
simple(SURV, 'Stimpack', 'More max health.', 'Extra health', 'Initial health boost', 'Additional health boost', '+')
simple(SURV, 'Effective Bandaids', 'Natural health regeneration heals more each tick.', 'Regen per tick', 'Initial Health Regeneration Amount Increase', 'Incremental Health Regeneration Amount Increase', '+')
simple(SURV, 'Medical Nanobots', 'Natural health regeneration keeps healing you higher before it stops.', 'Regen cap', 'Initial Health Regeneration Cap Increase', 'Incremental Health Regeneration Cap Increase', '+%')
simple(SURV, 'Reinforced Boots', 'Take less fall damage.', 'Fall damage', 'Initial damage reduction', 'Incremental damage reduction', '−%')
simple(SURV, 'Bullet Resistance', 'Take less damage from turrets and shotguns.', 'Bullet damage', 'Initial Damage Reduction', 'Incremental Damage Reduction', '−%')
simple(SURV, 'Explosion Resistance', 'Take less damage from explosions (mines and so on).', 'Explosion damage', 'Initial Damage Reduction', 'Incremental Damage Reduction', '−%')
up(SURV, 'Beekeeper', 'Circuit bees and Butler hornets hurt you less.',
   lambda n: [('Bee damage', lin(A('Beekeeper', 'Multiplied to incoming damage (rounded to int)'), -A('Beekeeper', 'Additional % Reduced per level'), n, 0, lambda v: (1 - v) * 100), '−%')],
   note=f"Max level: beehives are worth ×{num(A('Beekeeper', 'Hive value increase multiplier'))}.")
up(SURV, 'Fedora Suit', "Butlers don't attack you just for being alone with them. They still fight back if you hit them.")
simple(SURV, 'Clay Glasses', 'Spot the Clay Surgeon from further away.', 'Spot distance', 'Initial Distance Increase', 'Incremental Distance Increase', '+')
simple(SURV, 'Baby Pacifier', 'The baby Maneater grows up more slowly while it cries.', 'Growth while crying', 'Initial percentage of Growth Decrease', 'Incremental percentage of Growth Decrease', '−%')
up(SURV, 'TZP Buffer', 'TZP-Inhalant gives a stronger boost with weaker side effects.', lambda n: [
    ('TZP boost', lin(*II('TZP Buffer', 'Initial Buff Effect Increase', 'Incremental Buff Effect Increase'), n), '+%'),
    ('TZP side effects', lin(*II('TZP Buffer', 'Initial Debuff Effect Reduction', 'Incremental Debuff Effect Reduction'), n), '−%')])
simple(SURV, 'Life Insurance', 'Lose fewer credits when crew members die.', 'Death credit loss', 'Initial Credit Loss Decrease', 'Incremental Credit Loss Decrease', '−%')

# ---- combat
dl = int(A('Discombobulator', 'Initial level of dealing damage'))
up(COMBAT, 'Discombobulator', f"Type <code>initattack</code> in the terminal to stun every enemy within {num(A('Discombobulator', 'Discombobulator Effect Radius'))} m of the ship "
   f"({num(A('Discombobulator', 'Discombobulator Cooldown'))} s cooldown; <code>cooldown</code> shows it). Higher levels also damage them. The noise attracts enemies.",
   lambda n: [('Stun time (s)', lin(A('Discombobulator', 'Discombobulator Stun Duration'), A('Discombobulator', 'Discombobulator Increment'), n), ''),
              ('Damage', lin(A('Discombobulator', 'Initial amount of damage'), A('Discombobulator', 'Damage Increase on Purchase'), n, dl), '')])
up(COMBAT, 'Protein Powder', 'Shovels and signs hit harder.',
   lambda n: [('Extra hit damage', lin(*II('Protein Powder', 'Initial additional hit force', 'Additional hit force per level'), n), '+')],
   note=f"Max level: {num(A('Protein Powder', 'Chance of dealing a crit which will instakill the enemy.') * 100)}% chance for a hit to kill instantly.")
simple(COMBAT, 'Hollow Point', 'Shotgun deals more damage.', 'Shotgun damage', 'Initial Shotgun Damage Increase', 'Incremental Shotgun Damage Increase', '+')
simple(COMBAT, 'Long Barrel', 'Shotgun reaches further.', 'Shotgun range', 'Initial Shotgun Range Increase', 'Incremental Shotgun Range Increase', '+%')
simple(COMBAT, 'Sleight of Hand', 'Reload the shotgun faster.', 'Reload speed', 'Initial Reload Speed Increase', 'Incremental Reload Speed Increase', '+%')
up(COMBAT, 'Silver Bullets', 'The shotgun can kill Ghost girls.')
ac = 'Aluminium Coils'
up(COMBAT, ac, 'Zap gun is easier to use, and stuns for longer from further away.', lambda n: [
    ('Minigame difficulty', lin(*II(ac, 'Initial multiplier applied to the minigame difficulty multiplier (%)', 'Incremental multiplier applied to the minigame difficulty multiplier (%)'), n), '−%'),
    ('Cooldown after failing', lin(*II(ac, 'Initial multiplier applied to the zap guns cooldown (%)', 'Incremental multiplier applied to the zap guns cooldown'), n), '−%'),
    ('Extra stun time (s)', lin(*II(ac, 'Initial value incremented to the enemy stun timer when using the zap gun', 'Incremental value incremented to the enemy stun timer when using the zap gun'), n), '+'),
    ('Extra stun range', lin(*II(ac, 'Initial value incremented to the zap guns range to stun an enemy', 'Incremental value incremented to the zap guns range to stun an enemy'), n), '+')])
sb = C['Sick Beats']
eff = [x for x, on in [(f"+{num(float(sb['Additional Damage Dealt']))} damage", sb.get('Enable Damage Boost Effect')),
                       (f"+{num(float(sb['Speed Boost Addition']))} speed", sb.get('Enable Speed Boost Effect')),
                       (f"×{num(float(sb['Stamina Regen Coefficient']))} stamina regen", sb.get('Enable Stamina Boost Effect')),
                       (f"×{num(float(sb['Defense Boost Coefficient']))} damage taken", sb.get('Enable Defense Boost Effect'))] if on == 'true']
up(COMBAT, 'Sick Beats', f"A playing boombox buffs everyone within {num(float(sb['Effect Radius']))} m: {', '.join(eff)}.")
H = C['Hunter']; htiers = [t.strip() for t in H['Samples dropping at each tier'].split('-')]
vals = []
for k in H:
    m = re.match(r'Minimum scrap value of a (.*) sample', k)
    if m: vals.append(f"{m.group(1)} {H[k]}–{H['Maximum scrap value of a ' + m.group(1) + ' sample']}")
up(COMBAT, 'Hunter', 'Killed monsters drop samples you can sell. Each level adds more monster types.',
   tiers=[('Samples from: ' if i == 0 else 'Adds: ') + t for i, t in enumerate(htiers)],
   note='Sample sell values: ' + ', '.join(vals) + '.' +
        (f" The config lists {len(htiers)} sample tiers but only {len(prices('Hunter'))} prices, so the last tier may not be buyable." if len(htiers) > len(prices('Hunter')) else ''))

# ---- ship
simple(SHIP, 'Landing Thrusters', 'The ship lands and takes off faster.', 'Landing/takeoff speed', 'Initial speed increase', 'Incremental speed increase', '+%')
simple(SHIP, 'Efficient Engines', 'Routing to paid moons is cheaper.', 'Routing discount', 'Initial discount applied to moon routing (%)', 'Incremental discount applied to moon routing (%)', '%')
qd = C['Quantum Disruptor'].get('Mode of Quantum Disruptor', 'SlowdownTime'); q = 'Quantum Disruptor'
if qd == 'SlowdownTime':
    up(SHIP, q, 'Time passes more slowly on moons, so you get longer days.', lambda n: [('Time slowed', lin(*II(q, 'How slower (in %) time will go by when unlocking the Quantum Disruptor upgrade', 'How slower (in %) time will go by when incrementing the Quantum Disruptor level'), n), '%')])
else:
    up(SHIP, q, 'Type <code>quantum</code> in the terminal to turn the clock back on a moon.', lambda n: [
        ('Uses per landing', lin(*II(q, 'Initial amount of usages of Quantum Disruptor', 'Incremental amount of usages of Quantum Disruptor'), n), ''),
        ('Hours turned back', lin(*II(q, 'Initial amount of hours reverted from Quantum Disruptor', 'Incremental amount of hours reverted from Quantum Disruptor'), n), '')])
simple(SHIP, 'Shutter Batteries', 'The ship doors stay shut for longer.', 'Door power', 'Initial battery boost', 'Incremental battery boost', '+')
simple(SHIP, 'Particle Infuser', 'Teleporters work faster.', 'Teleport speed', 'Initial Teleport Speed Increase', 'Incremental Teleport Speed Increase', '+%')
fm = [t.strip() for t in C['Fusion Matter']['Fusion Matter Tiers'].split('@')]
up(SHIP, 'Fusion Matter', 'Keep some items when you use the teleporter.', tiers=[('Keep: ' if i == 0 else 'Also keep: ') + t for i, t in enumerate(fm)])
cb = 'Charging Booster'
up(SHIP, cb, 'Radar boosters can recharge the item you are holding.',
   lambda n: [('Recharge cooldown (s)', lin(A(cb, 'Cooldown of the charging station in radar boosters when used'), -A(cb, 'Incremental cooldown decrease whenever the level of the upgrade is incremented'), n), '')],
   note=f"Each use adds {num(A(cb, 'Percentage of charge that is added to the held item when using the radar booster charge station'))}% charge.")
up(SHIP, 'Lightning Rod', f"Lightning aimed at a metal item within {num(A('Lightning Rod', 'Effective Distance of Lightning Rod.'))} m of the ship hits the ship instead.")
mb = C['Malware Broadcaster']
up(SHIP, 'Malware Broadcaster', 'Disabling a turret or mine from the terminal ' + ('makes it explode' if mb.get('Explode Trap') == 'true' else 'destroys it' if mb.get('Destroy Trap') == 'true' else f"disables it for {mb['Disarm Time']} s") + ' instead of just switching it off for a while.')
bs = 'Better Scanner'
up(SHIP, bs, 'Better scanning.', pr=[int(float(C[bs][k])) for k in ('Price of Better Scanner Upgrade', 'Price of second Better Scanner tier', 'Price of third Better Scanner tier')],
   tiers=[f"Scan range: ship and entrances +{num(A(bs, 'Ship and Entrance node distance boost'))}, everything else +{num(A(bs, 'Node distance boost'))}",
          'New terminal commands: scan player, scan enemies, scan scrap, scan hives, scan doors',
          'Scan scrap through walls' + (' and enemies' if C[bs].get('Scan enemies through walls on final upgrade') == 'true' else '')])
up(SHIP, 'Stronger Beacon', "Crew members in caves don't lose signal on the ship's radar.")
up(SHIP, 'Walkie GPS', 'Holding a walkie-talkie shows your position and the time.')
up(SHIP, 'Fast Encryption', 'Signal translator messages send faster, with no length limit (needs the signal translator).')
nv = C['Night Vision']
nvp = [int(float(nv['Price of Night Vision Upgrade']))] + [int(p) for p in nv['Price of each additional upgrade'].split(',') if p.strip()]
up(SHIP, 'Night Vision', 'Buy the goggles (level 1), then upgrade the battery. Press Left Alt to switch it on.', pr=nvp,
   fx=lambda n: [('Battery life', [None] + lin(float(nv['Increase for Night Vision battery life']), float(nv['Increase for Night Vision battery life']), n - 1), '+'),
                 ('Battery regen', [None] + lin(float(nv['Increase for Night Vision battery regen']), float(nv['Increase for Night Vision battery regen']), n - 1), '+'),
                 ('Battery drain', [None] + lin(float(nv['Decrease for Night Vision battery drain']), float(nv['Decrease for Night Vision battery drain']), n - 1), '−')],
   note='You lose the goggles when you die.' if nv.get('Lose Night Vision On Death') == 'true' else '')

# ---- money
up(MONEY, 'Midas Touch', 'All scrap is worth more' + (' (including monster samples and apparatuses).' if C['Midas Touch'].get('Affect Apparatus') == 'true' else '.'),
   lambda n: [('Scrap value', lin(*II('Midas Touch', 'Initial Scrap Value Increase', 'Incremental Scrap Value Increase'), n), '+%')])
simple(MONEY, 'Scavenger Instincts', 'More scrap spawns on each moon.', 'Extra scrap (average)', 'Initial amount of scrap spawn increase', 'Incremental amount of scrap spawn increase', '+')
simple(MONEY, 'Scrap Keeper', 'If the whole crew dies, each scrap item on the ship has a chance to stay.', 'Keep chance', 'Initial Keep Scrap Chance Increase', 'Incremental Keep Scrap Chance Increase', '%')
simple(MONEY, 'Item Duplicator', 'Items from the drop pod can arrive doubled.', 'Duplicate chance', 'Initial percentage of duplication chance', 'Incremental percentage of duplication chance', '%')
up(MONEY, 'Lethal Deals', 'At least one store item is always on sale.')
simple(MONEY, 'Bargain Connections', 'More store items can be on sale at once.', 'Extra sale items', 'Initial additional amount of items that can go on sale', 'Incremental additional amount of items that can go on sale', '+')
simple(MONEY, 'Market Influence', 'Store sales are always at least this much off.', 'Minimum discount', 'Initial percentage guarantee on the items on sale', 'Incremental percentage guarantee on the items on sale', '%')
up(MONEY, 'Sigurd Access', f"Each day there's a {num(A('Sigurd Access', 'Chance for the upgrade to activate'))}% chance the Company pays {num(A('Sigurd Access', 'How much the percentage will go up'))}% more for scrap.")
dp = C['Drop Pod Thrusters']
up(MONEY, 'Drop Pod Thrusters', f"Store deliveries arrive {num(float(dp['Time decrement on the timer used for subsequent item deliveries']))} s sooner "
   f"(the first one {num(float(dp['Time decrement on the timer used for the first ever item delivery']))} s sooner), and the pod leaves right after you take the items.")

# ---- tools
up(TOOLS, 'Locksmith', 'Open locked doors without a key by playing a lockpicking minigame (hit the pins in the order they flash). Noisy, and very noisy if you fail.')
simple(TOOLS, 'Smarter Lockpick', 'Lockpickers open doors faster.', 'Lockpicker speed', 'Initial Efficiency Increase', 'Incremental Efficiency Increase', '+%')
simple(TOOLS, 'Quick Hands', 'Interact with things faster.', 'Interaction speed', 'Initial Interaction Speed Increase', 'Incremental Interaction Speed Increase', '+%')
simple(TOOLS, 'Mechanical Arms', 'Reach items and buttons from further away.', 'Reach', 'Initial range increase', 'Incremental range increase', '+')
simple(TOOLS, 'Lithium Batteries', 'Battery items drain more slowly.', 'Battery drain', 'Initial multiplier applied to the use rate of the battery (%)', 'Incremental multiplier applied to the use rate of the battery (%)', '−%')
simple(TOOLS, 'Weed Genetic Manipulation', 'Weed killer works better on plants.', 'Weed killer strength', 'Initial Effectiveness Increase', 'Incremental Effectiveness Increase', '+%')

# ---- store items / services
X = []
mk = C['Medkit']
if mk.get('Enable the Medkit item') == 'true':
    X.append({'n': 'Medkit', 'p': str(int(float(mk['Medkit price']))), 'd': f"Heals {mk['Heal Amount']} HP. {mk['Uses']} uses."})
it = C['Interns']
if it.get('Enable hiring of interns') == 'true':
    X.append({'n': 'Interns', 'p': str(int(float(it['Interns Price']))), 'd': 'Revive a dead crew member from the terminal. They come back at a random spot in the facility.'})
ct = C['Contracts']
if ct.get('Enable the ability to purchase contracts / missions') == 'true':
    kinds = []
    for k in ('Extraction', 'Defusal', 'Data', 'Exorcism', 'Exterminator'):
        if ct.get(f'Enable the {k.lower()} contract') == 'true':
            v = ct.get(f'Value of an {k.lower()} contract reward') or ct.get(f'Value of a {k.lower()} contract reward')
            kinds.append(f'{k} (reward ~{v})')
    X.append({'n': 'Contracts', 'p': f"{int(float(ct['Price of a random contract']))} random / {int(float(ct['Price of a specified moon contract']))} chosen moon",
              'd': 'Type <code>contracts</code> in the terminal. A mission appears inside the facility, and finishing it gives a loot item to sell. Types: ' + ', '.join(kinds) + '.'})

misc = C['_Misc_']
smin = [int(C[s]['Minimum Sale Percentage']) for s in C if 'Minimum Sale Percentage' in C[s]]
smax = [int(C[s]['Maximum Sale Percentage']) for s in C if 'Maximum Sale Percentage' in C[s]]
info = {'ver': VER, 'shared': misc.get('Convert all upgrades to be shared.') == 'true', 'keep': misc.get('Keep upgrades after quota failure') == 'true',
        'sale': round((1 - float(misc.get('Chance of upgrades going on sale', '0.85'))) * 100), 'saleRange': [100 - max(smax), 100 - min(smin)],
        'refund': misc.get('All Upgrades Refundable') == 'true', 'random': C['_Randomize Upgrades_'].get('Enable Randomize Upgrades') == 'true'}
mj = json.load(open(S + '/build/data/moons.json', encoding='utf-8'))
mj['lgu'] = {'up': U, 'items': X, 'info': info, 'cats': [MOVE, SURV, COMBAT, SHIP, MONEY, TOOLS]}
json.dump(mj, open(S + '/build/data/moons.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(U), 'upgrades,', len(X), 'items;', info)
for u in U: print(u['n'], u['p'], [(f['l'], f['v'], f['u']) for f in u['fx']], u['tiers'][:1], u['note'][:60])
