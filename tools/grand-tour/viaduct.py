# Grand tour, étape 3 : viaduc. Part de la piste de l'île 1.6 (base-tour-1.6.json) et remplace son début
# (sortie du circuit → ligne droite du Bowling) par un viaduc : montée au sud, pont au-dessus de la ligne droite
# du Bowling, descente, épingle, puis la piste au sol reprend. Écrit sources/data/grandTour.js (hauteurs comprises).
import json, math, os, re, sys
SRC = os.environ.get('FOLIO_SRC', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../folio-2025')) + '/sources/data/grandTour.js'
BASE = json.load(open('base-tour-1.6.json')); I = BASE['island']
CTRL = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'viaduc.json'))
PHYS, SIDE, DECK_ROAD = 6.3, 6.8, 6.3
mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
old = [ mid(a, b) for a, b in zip(I['physLeft'], I['physRight']) ]
nearest = lambda pts, p: min(range(len(pts)), key=lambda i: math.dist(pts[i][:2], p))
iA = nearest(old, CTRL['from']); iB = nearest(old, CTRL['to'])
def tangent(p, i):
    a, b = p[max(0, i - 2)], p[min(len(p) - 1, i + 2)]; L = math.dist(a, b) or 1
    return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
tA, tB = tangent(old, iA), tangent(old, iB)
A, B = old[iA], old[iB]
ctrl = [ (A[0], A[1], 0), (A[0] + tA[0] * 5, A[1] + tA[1] * 5, 0) ] + [ tuple(c) for c in CTRL['ctrl'] ] + [ (B[0] - tB[0] * 5, B[1] - tB[1] * 5, 0), (B[0], B[1], 0) ]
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
via = resample(chaikin(ctrl))
# hauteurs : pas de valeurs négatives, fin exacte au sol
via = [ (x, z, max(0.0, h)) for x, z, h in via ]
center = [ (x, z, 0.0) for x, z in old[:iA] ] + via + [ (x, z, 0.0) for x, z in old[iB + 1:] ]
nV0, nV1 = iA, iA + len(via)          # indices du viaduc dans center
removed = iB + 1 - iA                  # points de l'ancienne piste remplacés
shift = len(via) - removed             # décalage des indices (et des abscisses, 1 point par mètre) après le viaduc
def normal(p, i):
    a, b = p[max(0, i - 1)], p[min(len(p) - 1, i + 1)]; L = math.dist(a[:2], b[:2]) or 1
    return (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)
def off(i, w):
    n = normal(center, i); return [ round(center[i][0] + n[0] * w, 2), round(center[i][1] + n[1] * w, 2) ]
# largeurs : anciennes valeurs hors viaduc ; sur le viaduc, raccord progressif (8 m) vers la pleine largeur
def old_half(arr_l, arr_r, i):
    return math.dist(arr_l[i], old[i]), math.dist(arr_r[i], old[i])
hA = old_half(I['roadLeft'], I['roadRight'], iA); hB = old_half(I['roadLeft'], I['roadRight'], iB)
out = { k: [] for k in ('roadLeft', 'roadRight', 'physLeft', 'physRight', 'sideLeft', 'sideRight', 'kerbLeft', 'kerbRight', 'kerbFlags', 'heights') }
def curvature(i):
    a, b, c = center[max(0, i - 3)], center[i], center[min(len(center) - 1, i + 3)]
    h1 = math.atan2(b[1] - a[1], b[0] - a[0]); h2 = math.atan2(c[1] - b[1], c[0] - b[0])
    return abs((h2 - h1 + math.pi) % (2 * math.pi) - math.pi) / (math.dist(a[:2], c[:2]) or 1)
def signed_curvature(i):
    # > 0 : virage vers la gauche (côté left)
    vals = []
    for d in (2, 4, 6):
        a, b, c = center[max(0, i - d)], center[i], center[min(len(center) - 1, i + d)]
        h1 = math.atan2(b[1] - a[1], b[0] - a[0]); h2 = math.atan2(c[1] - b[1], c[0] - b[0])
        vals.append(((h2 - h1 + math.pi) % (2 * math.pi) - math.pi) / (math.dist(a[:2], c[:2]) or 1))
    # gauche = +z quand on va vers +x : un virage vers la gauche fait tourner le cap dans le sens z+ (angle croissant)
    return max(vals, key=abs)
for i in range(len(center)):
    if i < nV0 or i >= nV1:
        j = i if i < nV0 else i - shift
        for k in ('roadLeft', 'roadRight', 'physLeft', 'physRight', 'sideLeft', 'sideRight', 'kerbLeft', 'kerbRight', 'kerbFlags'): out[k].append(I[k][j])
    else:
        k = i - nV0; blendA = min(1, k / 8); blendB = min(1, (len(via) - 1 - k) / 8)
        hl = hA[0] + (DECK_ROAD - hA[0]) * blendA if blendA < 1 else (hB[0] + (DECK_ROAD - hB[0]) * blendB if blendB < 1 else DECK_ROAD)
        hr = hA[1] + (DECK_ROAD - hA[1]) * blendA if blendA < 1 else (hB[1] + (DECK_ROAD - hB[1]) * blendB if blendB < 1 else DECK_ROAD)
        # côté intérieur d'un virage serré : décalage limité au rayon (sinon le bord se replie sur lui-même)
        k_ = signed_curvature(i); lim = 0.85 / abs(k_) if abs(k_) > 1e-6 else 1e9
        cl = lambda w, side: min(w, lim) if (k_ > 0) == (side > 0) else w
        out['roadLeft'].append(off(i, cl(hl, 1))); out['roadRight'].append(off(i, -cl(hr, -1)))
        out['kerbLeft'].append(off(i, cl(hl - 1.0, 1) - (1.0 if cl(hl, 1) < hl else 0))); out['kerbRight'].append(off(i, -(cl(hr - 1.0, -1) - (1.0 if cl(hr, -1) < hr else 0))))
        out['physLeft'].append(off(i, cl(PHYS, 1))); out['physRight'].append(off(i, -cl(PHYS, -1)))
        out['sideLeft'].append(off(i, cl(SIDE, 1))); out['sideRight'].append(off(i, -cl(SIDE, -1)))
        out['kerbFlags'].append(1 if curvature(i) > 1 / 40 else 0)
    out['heights'].append(round(center[i][2], 2))
# vibreurs : élargis de 4 m comme sur le reste de la piste
flags = out['kerbFlags'][:]
for i in range(nV0, nV1):
    if any(flags[j] for j in range(max(nV0, i - 4), min(nV1, i + 5))): out['kerbFlags'][i] = 1
# barrières : on garde les morceaux de l'ancienne piste avant/après, on insère les décalages du viaduc
def seg_inter(p1, p2, p3, p4):
    d1x, d1z = p2[0] - p1[0], p2[1] - p1[1]; d2x, d2z = p4[0] - p3[0], p4[1] - p3[1]
    den = d1x * d2z - d1z * d2x
    if abs(den) < 1e-9: return None
    t = ((p3[0] - p1[0]) * d2z - (p3[1] - p1[1]) * d2x) / den; u = ((p3[0] - p1[0]) * d1z - (p3[1] - p1[1]) * d1x) / den
    if 0 <= t <= 1 and 0 <= u <= 1: return (p1[0] + t * d1x, p1[1] + t * d1z, p1[2] + t * (p2[2] - p1[2]))
    return None
def remove_loops(p, window=40):
    out = list(p); i = 0
    while i < len(out) - 1:
        for j in range(min(len(out) - 2, i + window), i + 1, -1):
            x = seg_inter(out[i], out[i + 1], out[j], out[j + 1])
            # croisement en 2D seulement si les deux morceaux sont à la même hauteur (pas le pont au-dessus de la piste)
            if x and abs((out[i][2] + out[i + 1][2]) - (out[j][2] + out[j + 1][2])) / 2 < 1.5: out = out[:i + 1] + [ x ] + out[j + 1:]; break
        i += 1
    return out
barriers = []
# barrières : de l'index R0 à R1 (sortie du circuit → après l'épingle), on reprend les bords « side » (décalage limité
# côté intérieur des virages serrés) ; ailleurs on garde les barrières d'origine (raccords aux glissières du circuit)
R0, R1 = CTRL.get('barrierFrom', 8), nV1 + CTRL.get('barrierAfter', 14)
for side, line, edge in zip((1, -1), I['barriers'], (out['sideLeft'], out['sideRight'])):
    ground_idx = [ i for i in range(len(center)) if center[i][2] < 0.5 ]
    idx = [ min(ground_idx, key=lambda i: math.dist(center[i][:2], p)) for p in line ]
    before = [ (p[0], p[1], 0.0) for p, k in zip(line, idx) if k < R0 ]
    after = [ (p[0], p[1], 0.0) for p, k in zip(line, idx) if k > R1 ]
    mid_ = [ [ edge[i][0], edge[i][1], center[i][2] ] for i in range(R0, R1 + 1) ]
    # raccord progressif (6 m) avec les barrières gardées : pas de marche
    for ref, ends in ((before[-1] if before else None, range(0, 6)), (after[0] if after else None, range(len(mid_) - 1, len(mid_) - 7, -1))):
        if not ref: continue
        k0 = ends[0]; dx, dz = ref[0] - mid_[k0][0], ref[1] - mid_[k0][1]
        for n, k in enumerate(ends):
            w = 1 - n / 6
            mid_[k][0] += dx * w; mid_[k][1] += dz * w
    mid_ = [ tuple(p) for p in mid_ ]
    barriers.append([ [ round(x, 2), round(z, 2), round(h, 2) ] for x, z, h in remove_loops(before + mid_ + after) ])
# murs qui ferment le circuit pendant le Grand tour (après l'ouverture de sortie, avant l'ouverture d'entrée)
for wall in CTRL.get('closures', []):
    (ax, az), (bx, bz) = wall; n = max(2, int(math.dist(wall[0], wall[1]) / 1.0))
    barriers.append([ [ round(ax + (bx - ax) * k / n, 2), round(az + (bz - az) * k / n, 2), 0.0 ] for k in range(n + 1) ])
# contrôle : barrières de tronçons différents trop proches (même hauteur)
close = []
for a_, A_ in enumerate(barriers[:2]):
    for b_, B_ in enumerate(barriers[:2]):
        for i in range(0, len(A_), 2):
            for j in range(0, len(B_), 2):
                if (a_ == b_ and abs(i - j) < 30) or abs(A_[i][2] - B_[j][2]) > 2.5: continue
                if math.dist(A_[i][:2], B_[j][:2]) < 1.5: close.append((a_, i, b_, j, A_[i][:2]))
print('barrières trop proches :', len(close), close[:6])
# portes : le Bowling avance après l'épingle ; les autres gardent leur place (indices décalés)
gates = []
for g in BASE['gates']:
    g = dict(g)
    if g['name'] == 'bowling':
        i = nV1 + CTRL.get('bowlingAfter', 8)
        a, b = center[i - 2], center[i + 2]
        g.update(x=round(center[i][0], 2), z=round(center[i][1], 2), rotation=round(math.atan2(-(b[0] - a[0]), -(b[1] - a[1])), 4))
    gates.append(g)
# guidage : ligne centrale (sans le prolongement dans le circuit), puis jusqu'à l'arrivée
EXT = 7
guide = [ (round(x, 2), round(z, 2)) for x, z, h in center[EXT:len(center) - EXT] ]
finish = (-11.25, -0.47); last = guide[-1]; steps = int(math.dist(last, finish))
guide += [ (round(last[0] + (finish[0] - last[0]) * k / steps, 2), round(last[1] + (finish[1] - last[1]) * k / steps, 2)) for k in range(1, steps + 1) ]
legs = [ 0 ] * 8 + [ nearest(guide, (g['x'], g['z'])) if g['name'] != 'bowling' else nearest(guide[: nV1 + 20 - EXT], (g['x'], g['z'])) for g in gates ] + [ len(guide) - 1 ]
# contrôles
slope = max(abs(center[i + 3][2] - center[i][2]) / 3 for i in range(nV0, nV1 - 3))
radius = 1 / max(curvature(i) for i in range(nV0 + 3, nV1 - 3))
bridge = [ i for i in range(nV0, nV1) if center[i][2] > 2 and min(math.dist(center[i][:2], c[:2]) for c in center[nV1:]) < 7 ]
clear = min((center[i][2] for i in bridge), default=None)
print(f'viaduc : {len(via)} m (indices {nV0}–{nV1}), remplace {removed} m ; pente max {slope * 100:.0f} %, rayon mini {radius:.1f} m, hauteur max {max(h for _, _, h in via):.1f} m')
print(f'pont : {len(bridge)} m au-dessus de la piste, hauteur mini {clear}')
print(f'décalage des abscisses après le viaduc : {shift:+d} m ; portes', legs)
json.dump({ 'shift': shift, 'nV0': nV0, 'nV1': nV1, 'iA': iA, 'iB': iB }, open('viaduc-info.json', 'w'))
# écriture
txt = open(SRC).read()
P = lambda arr: ', '.join(f'[{a}, {b}]' for a, b in arr)
P3 = lambda arr: ', '.join(f'[{a}, {b}, {c}]' for a, b, c in arr)
def rep(pattern, new):
    global txt
    m = re.search(pattern, txt, re.S); assert m, pattern; txt = txt[:m.start()] + new + txt[m.end():]
rep(r"export const grandTourGates = \[.*?\n\]", "export const grandTourGates = [\n" + "\n".join(f"    {{ name: '{g['name']}', label: '{g['label']}', x: {g['x']}, z: {g['z']}, rotation: {g['rotation']}, halfWidth: {g['halfWidth']} }}," for g in gates) + "\n]")
island = "export const grandTourIsland = {\n    width: 12.0,\n" + "".join(f"    {k}: [ {P(out[k])} ],\n" for k in ('roadLeft', 'roadRight', 'physLeft', 'physRight', 'sideLeft', 'sideRight')) + \
    f"    kerbFlags: [ {', '.join(str(v) for v in out['kerbFlags'])} ],\n" + "".join(f"    {k}: [ {P(out[k])} ],\n" for k in ('kerbLeft', 'kerbRight')) + \
    f"    heights: [ {', '.join(str(v) for v in out['heights'])} ],\n    viaduct: [ {nV0}, {nV1} ],\n" + \
    "    barriers: [\n" + ",\n".join(f"        [ {P3(b)} ]" for b in barriers) + "\n    ]\n}"
rep(r"export const grandTourIsland = \{.*?\n\}", island)
rep(r"export const grandTourGuide = \{.*?\n\}", "export const grandTourGuide = {\n    points: [ " + P(guide) + " ],\n    legEnds: [ " + ", ".join(str(v) for v in legs) + " ]\n}")
txt = txt.replace("// Piste de l'île (mêmes nombres de points pour road*, phys*, side*, kerb*)", "// Piste de l'île (mêmes nombres de points pour road*, phys*, side*, kerb*, heights ; viaduct = indices du viaduc ; barrières en [x, z, hauteur])", 1)
open(SRC, 'w').write(txt)
