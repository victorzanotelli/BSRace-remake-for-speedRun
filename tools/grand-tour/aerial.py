# Grand tour, étape 4 : parcours aérien. Part de la piste de l'île 1.6 (base-tour-1.6.json) : le tour au sol est
# gardé jusqu'aux Projets, puis la piste s'envole (montagnes russes, virages relevés, saut entre deux plateformes)
# et redescend sur la ligne droite d'arrivée du circuit. Écrit sources/data/grandTour.js.
import json, math, os, re, sys
SRC = os.environ.get('FOLIO_SRC', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../folio-2025')) + '/sources/data/grandTour.js'
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = json.load(open(os.path.join(HERE, 'base-tour-1.6.json'))); I = BASE['island']
CTRL = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'aerien.json')))
PHYS, SIDE, ROAD = 6.3, 6.8, 6.3
mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
old = [ mid(a, b) for a, b in zip(I['physLeft'], I['physRight']) ]
nearest = lambda pts, p: min(range(len(pts)), key=lambda i: math.dist(pts[i][:2], p[:2]))
iA = CTRL['fromIndex']
def unit(a, b):
    L = math.dist(a, b) or 1; return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
tA = unit(old[iA - 2], old[iA])
A = old[iA]
E, tE = CTRL['end'], CTRL['endDir']
ctrl = [ (A[0], A[1], 0.0), (A[0] + tA[0] * 4, A[1] + tA[1] * 4, 0.0) ] + [ tuple(c[:3]) for c in CTRL['ctrl'] ] + [ (E[0] - tE[0] * 6, E[1] - tE[1] * 6, E[2] + 0.3), tuple(E) ]
def chaikin(p, n=5):
    for _ in range(n):
        q = [ p[0] ]
        for a, b in zip(p, p[1:]):
            q.append(tuple(a[i] * .75 + b[i] * .25 for i in range(3))); q.append(tuple(a[i] * .25 + b[i] * .75 for i in range(3)))
        q.append(p[-1]); p = q
    return p
def resample(p, step=1.0):
    cum = [ 0 ]
    for a, b in zip(p, p[1:]): cum.append(cum[-1] + math.dist(a[:2], b[:2]))
    n = max(2, round(cum[-1] / step)); out = []; k = 0
    for j in range(n + 1):
        t = cum[-1] * j / n
        while k < len(p) - 2 and cum[k + 1] < t: k += 1
        u = (t - cum[k]) / ((cum[k + 1] - cum[k]) or 1)
        out.append(tuple(p[k][i] + (p[k + 1][i] - p[k][i]) * u for i in range(3)))
    return out
air = [ (x, z, max(0.0, h)) for x, z, h in resample(chaikin(ctrl))[1:] ]
center = [ (x, z, 0.0) for x, z in old[:iA + 1] ] + air
n = len(center); v0 = iA
# saut : trou dans le tablier (indices sans route), tremplin juste avant
gapIdx = []
if CTRL.get('jump'):
    j = CTRL['jump']; gi = nearest(center, j['at']); gi = max(gi, v0 + 5)
    gapIdx = list(range(gi, gi + j['length']))
    # profil : montée de « kick » m sur les 10 m d'élan, réception « drop » m plus bas
    base = center[gi - 10][2]
    for k in range(10): x, z, h = center[gi - 10 + k]; center[gi - 10 + k] = (x, z, base + j['kick'] * (k + 1) / 10)
    top = center[gi - 1][2]
    for k in range(len(gapIdx)): x, z, h = center[gi + k]; center[gi + k] = (x, z, top - j['drop'] * (k + 1) / len(gapIdx))
    land = center[gapIdx[-1]][2]
    for k in range(1, 12):
        i = gapIdx[-1] + k; x, z, h = center[i]; w = k / 12; center[i] = (x, z, land * (1 - w) + h * w)
def normal(i):
    a, b = center[max(0, i - 1)], center[min(n - 1, i + 1)]; L = math.dist(a[:2], b[:2]) or 1
    return (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)
def signed_curvature(i):
    vals = []
    for d in (3, 5, 7):
        a, b, c = center[max(0, i - d)], center[i], center[min(n - 1, i + d)]
        if math.dist(a[:2], b[:2]) < 0.5 or math.dist(b[:2], c[:2]) < 0.5: continue
        h1 = math.atan2(b[1] - a[1], b[0] - a[0]); h2 = math.atan2(c[1] - b[1], c[0] - b[0])
        vals.append(((h2 - h1 + math.pi) % (2 * math.pi) - math.pi) / (math.dist(a[:2], c[:2]) or 1))
    return max(vals, key=abs) if vals else 0.0
# virages relevés : côté extérieur relevé (bank = hauteur ajoutée au bord gauche à 6,3 m, négative = bord droit relevé)
raw = [ 0.0 ] * n
for i in range(v0, n):
    if center[i][2] > 1.5: raw[i] = max(-CTRL['bankMax'], min(CTRL['bankMax'], -signed_curvature(i) * CTRL['bankGain']))
bank = [ 0.0 ] * n
for i in range(v0, n):
    win = raw[max(v0, i - 6): i + 7]; bank[i] = round(sum(win) / len(win), 3)
# fondu vers 0 aux deux bouts
for i in range(v0, n):
    w = min(1, (i - v0) / 10, (n - 1 - i) / 10); bank[i] = round(bank[i] * max(0, w), 3)
def off(i, w):
    nn = normal(i); return [ round(center[i][0] + nn[0] * w, 2), round(center[i][1] + nn[1] * w, 2) ]
out = { k: [] for k in ('roadLeft', 'roadRight', 'physLeft', 'physRight', 'sideLeft', 'sideRight', 'kerbLeft', 'kerbRight', 'kerbFlags') }
hA = (math.dist(I['roadLeft'][iA], old[iA]), math.dist(I['roadRight'][iA], old[iA]))
for i in range(n):
    if i < v0:
        for k in out: out[k].append(I[k][i])
        continue
    k_ = signed_curvature(i); lim = 0.85 / abs(k_) if abs(k_) > 1e-6 else 1e9
    cl = lambda w, side: min(w, lim) if (k_ > 0) == (side > 0) else w
    b = min(1, (i - v0) / 8)
    hl, hr = hA[0] + (ROAD - hA[0]) * b, hA[1] + (ROAD - hA[1]) * b
    out['roadLeft'].append(off(i, cl(hl, 1))); out['roadRight'].append(off(i, -cl(hr, -1)))
    out['kerbLeft'].append(off(i, cl(hl, 1) - 1.0)); out['kerbRight'].append(off(i, -(cl(hr, -1) - 1.0)))
    out['physLeft'].append(off(i, cl(PHYS, 1))); out['physRight'].append(off(i, -cl(PHYS, -1)))
    out['sideLeft'].append(off(i, cl(SIDE, 1))); out['sideRight'].append(off(i, -cl(SIDE, -1)))
    out['kerbFlags'].append(1 if abs(k_) > 1 / 40 and center[i][2] > 0.5 else 0)
flags = out['kerbFlags'][:]
for i in range(v0, n):
    if any(flags[j] for j in range(max(v0, i - 4), min(n, i + 5))): out['kerbFlags'][i] = 1
yAt = lambda i, o: center[i][2] + bank[i] * o / 6.3
# barrières : morceau d'origine jusqu'à R0, puis bords du parcours aérien (coupés au trou du saut)
def seg_inter(p1, p2, p3, p4):
    d1x, d1z = p2[0] - p1[0], p2[1] - p1[1]; d2x, d2z = p4[0] - p3[0], p4[1] - p3[1]
    den = d1x * d2z - d1z * d2x
    if abs(den) < 1e-9: return None
    t = ((p3[0] - p1[0]) * d2z - (p3[1] - p1[1]) * d2x) / den; u = ((p3[0] - p1[0]) * d1z - (p3[1] - p1[1]) * d1x) / den
    if 0 <= t <= 1 and 0 <= u <= 1: return (p1[0] + t * d1x, p1[1] + t * d1z, p1[2] + t * (p2[2] - p1[2]))
    return None
def remove_loops(p, window=40):
    out_ = list(p); i = 0
    while i < len(out_) - 1:
        for j in range(min(len(out_) - 2, i + window), i + 1, -1):
            x = seg_inter(out_[i], out_[i + 1], out_[j], out_[j + 1])
            if x and abs((out_[i][2] + out_[i + 1][2]) - (out_[j][2] + out_[j + 1][2])) / 2 < 1.5: out_ = out_[:i + 1] + [ x ] + out_[j + 1:]; break
        i += 1
    return out_
R0 = v0 - CTRL.get('barrierBefore', 6)
ground_idx = list(range(v0 + 1))
barriers, sides = [], []
for side, line, edge in zip((1, -1), I['barriers'], (out['sideLeft'], out['sideRight'])):
    idx = [ min(range(len(old)), key=lambda i: math.dist(old[i], p)) for p in line ]
    before = [ (p[0], p[1], 0.0) for p, k in zip(line, idx) if k < R0 ]
    pieces, cur = [], []
    for i in range(R0, n):
        if i in gapIdx[1:]:
            if cur: pieces.append(cur); cur = []
            continue
        o = SIDE * side
        cur.append([ edge[i][0], edge[i][1], round(yAt(i, o), 2) ])
    pieces.append(cur)
    # raccord progressif avec la barrière d'origine
    ref = before[-1]; k0 = pieces[0][0]; dx, dz = ref[0] - k0[0], ref[1] - k0[1]
    for k in range(min(6, len(pieces[0]))):
        w = 1 - k / 6; pieces[0][k][0] += dx * w; pieces[0][k][1] += dz * w
    pieces[0] = before + [ tuple(p) for p in pieces[0] ]
    for pc in pieces:
        barriers.append([ [ round(x, 2), round(z, 2), round(h, 2) ] for x, z, h in remove_loops([ tuple(p) for p in pc ]) ]); sides.append(side)
for wall in CTRL.get('closures', []):
    (ax, az), (bx, bz) = wall; m = max(2, int(math.dist(wall[0], wall[1])))
    barriers.append([ [ round(ax + (bx - ax) * k / m, 2), round(az + (bz - az) * k / m, 2), 0.0 ] for k in range(m + 1) ]); sides.append(0)
# portes : celles du sol jusqu'aux Projets, puis les portes du parcours aérien (avec leur hauteur)
gates = [ dict(g) for g in BASE['gates'] if g['name'] not in CTRL.get('dropGates', []) ]
for g in CTRL['gates']:
    i = nearest(center[v0:], g['at']) + v0; a, b = center[i - 2], center[i + 2]
    gates.append({ 'name': g['name'], 'label': g['label'], 'x': round(center[i][0], 2), 'z': round(center[i][1], 2), 'y': round(center[i][2], 2), 'rotation': round(math.atan2(-(b[0] - a[0]), -(b[1] - a[1])), 4), 'halfWidth': 6.5 })
EXT = 7
guide = [ (round(x, 2), round(z, 2)) for x, z, h in center[EXT:] ]
finish = (-11.25, -0.47); last = guide[-1]; steps = max(1, int(math.dist(last, finish)))
guide += [ (round(last[0] + (finish[0] - last[0]) * k / steps, 2), round(last[1] + (finish[1] - last[1]) * k / steps, 2)) for k in range(1, steps + 1) ]
gidx = []
for g in gates:
    lo = gidx[-1] if gidx else 0
    gidx.append(lo + min(range(len(guide) - lo), key=lambda k: math.dist(guide[lo + k], (g['x'], g['z'])) + (0 if abs(center[min(n - 1, lo + k + EXT)][2] - g.get('y', 0)) < 2 else 50)))
legs = [ 0 ] * 8 + gidx + [ len(guide) - 1 ]
# contrôles
L = n - v0
slope, slopeAt = max((abs(center[i + 3][2] - center[i][2]) / 3, i) for i in range(v0, n - 3) if not any(k in gapIdx for k in range(i - 10, i + 4)))
radius = 1 / max(abs(signed_curvature(i)) for i in range(v0 + 3, n - 3))
print(f'parcours aérien : {L} m (indices {v0}–{n - 1}), hauteur max {max(c[2] for c in center):.1f} m, pente max {slope * 100:.0f} % (indice {slopeAt}), rayon mini {radius:.1f} m, relevé max {max(abs(b) for b in bank):.2f} m')
print('saut : indices', gapIdx[:1], '…', gapIdx[-1:], 'hauteurs', [ round(center[i][2], 1) for i in (gapIdx[0] - 1, gapIdx[-1] + 1) ] if gapIdx else '')
# passages au-dessus : écart de hauteur mini entre deux morceaux qui se croisent
cross = []
for i in range(v0, n, 2):
    for j in range(0, n, 2):
        if abs(i - j) > 30 and math.dist(center[i][:2], center[j][:2]) < 12:
            cross.append((round(abs(center[i][2] - center[j][2]), 1), i, j))
cross.sort()
seen, mins = set(), []
for d, i, j in cross:
    key = (i // 40, j // 40)
    if key in seen: continue
    seen.add(key); mins.append((d, i, j, [ round(v) for v in center[i][:2] ]))
print('croisements (écart de hauteur mini par endroit) :', mins[:6])
print('portes', [ (g['name'], g.get('y', 0)) for g in gates ], 'jambes', legs)
json.dump({ 'v0': v0, 'n': n }, open(os.path.join(HERE, 'aerien-info.json'), 'w'))
txt = open(SRC).read()
P = lambda arr: ', '.join(f'[{a}, {b}]' for a, b in arr)
P3 = lambda arr: ', '.join(f'[{a}, {b}, {c}]' for a, b, c in arr)
def rep(pattern, new):
    global txt
    m = re.search(pattern, txt, re.S); assert m, pattern; txt = txt[:m.start()] + new + txt[m.end():]
rep(r"export const grandTourGates = \[.*?\n\]", "export const grandTourGates = [\n" + "\n".join(f"    {{ name: '{g['name']}', label: '{g['label']}', x: {g['x']}, z: {g['z']}, " + (f"y: {g['y']}, " if 'y' in g else '') + f"rotation: {g['rotation']}, halfWidth: {g['halfWidth']} }}," for g in gates) + "\n]")
rep(r"export const grandTourRailGaps = \[.*?\n\]", "export const grandTourRailGaps = [\n    { name: 'exit', x: -25.0, z: 66.5, radius: 6.0 },\n]")
island = "export const grandTourIsland = {\n    width: 12.0,\n" + "".join(f"    {k}: [ {P(out[k])} ],\n" for k in ('roadLeft', 'roadRight', 'physLeft', 'physRight', 'sideLeft', 'sideRight')) + \
    f"    kerbFlags: [ {', '.join(str(v) for v in out['kerbFlags'])} ],\n" + "".join(f"    {k}: [ {P(out[k])} ],\n" for k in ('kerbLeft', 'kerbRight')) + \
    f"    center: [ {P([ (round(x, 2), round(z, 2)) for x, z, h in center ])} ],\n" + \
    f"    heights: [ {', '.join(str(round(c[2], 2)) for c in center)} ],\n    bank: [ {', '.join(str(b) for b in bank)} ],\n" + \
    f"    viaduct: [ {v0}, {n} ],\n    gaps: [ {', '.join(str(i) for i in gapIdx)} ],\n" + \
    f"    barrierSides: [ {', '.join(str(s) for s in sides)} ],\n" + \
    "    barriers: [\n" + ",\n".join(f"        [ {P3(b)} ]" for b in barriers) + "\n    ]\n}"
rep(r"export const grandTourIsland = \{.*?\n\}", island)
rep(r"export const grandTourGuide = \{.*?\n\}", "export const grandTourGuide = {\n    points: [ " + P(guide) + " ],\n    legEnds: [ " + ", ".join(str(v) for v in legs) + " ]\n}")
open(SRC, 'w').write(txt)
