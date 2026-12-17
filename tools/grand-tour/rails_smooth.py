# Barrières lisses : reconstruit les murs du circuit (collider) en lignes continues et lissées.
# Entrée : collider des glissières (dump de rails-dump.mjs). Sortie : sources/data/circuitRails.js
import json, math, sys, os
import numpy as np
from scipy.spatial import cKDTree
src = sys.argv[1] if len(sys.argv) > 1 else '/tmp/rails.json'
STEP = 0.5        # pas du tracé (m)
SMOOTH = float(os.environ.get('SMOOTH', 1.2))   # écart type du lissage (m)
r = json.load(open(src)); t = r['t']; v = r['v']
V = np.array([(v[i] + t['x'], v[i + 1] + t['y'], v[i + 2] + t['z']) for i in range(0, len(v), 3)])
idx = r['idx']; segs = set()
for k in range(0, len(idx), 3):
    a, b, c = idx[k:k + 3]
    for p, q in ((a, b), (b, c), (c, a)):
        if abs(V[p][1]) < 0.05 and abs(V[q][1]) < 0.05 and np.hypot(*(V[p][[0, 2]] - V[q][[0, 2]])) > 1e-3:
            segs.add((min(p, q), max(p, q)))
pts = []
for p, q in segs:
    A, B = V[p][[0, 2]], V[q][[0, 2]]; n = max(1, int(np.hypot(*(B - A)) / 0.1))
    for k in range(n + 1): pts.append(A + (B - A) * k / n)
P = np.array(pts); tree = cKDTree(P); visited = np.zeros(len(P), bool)
owner = np.full(len(P), -1)      # ligne (et pas) qui a couvert chaque point
ownstep = np.zeros(len(P), int)
def mark(p, line, step):
    for j in tree.query_ball_point(p, 0.45):
        if owner[j] < 0: owner[j] = line; ownstep[j] = step
def trace(start, d, line, closing):
    path = [start]; cur = start; closed = False
    for step in range(1, 4000):
        pred = cur + d * STEP
        near = tree.query_ball_point(pred, 0.35)
        if not near: break
        # déjà couvert : par une autre ligne, ou par celle-ci bien plus tôt (boucle fermée)
        own = [j for j in near if owner[j] >= 0]
        if len(own) > len(near) * 0.6:
            others = [j for j in own if owner[j] != line]
            if others: break
            if closing and min(ownstep[j] for j in own) < 3 and step > 20: closed = True; break
            if step > 4: break
        nxt = P[near].mean(axis=0)
        nd = nxt - cur; l = np.hypot(*nd)
        if l < STEP * 0.4: break
        nd /= l
        if np.dot(nd, d) < 0.3: break
        d = nd; cur = nxt; path.append(cur); mark(cur, line, step)
    return path, closed
lines = []
order = np.argsort(P[:, 0])
for i in order:
    if owner[i] >= 0: continue
    near = P[tree.query_ball_point(P[i], 1.0)]
    if len(near) < 3: owner[i] = 999; continue
    c = near - near.mean(axis=0); w, vec = np.linalg.eigh(c.T @ c); d = vec[:, 1]
    line = len(lines); mark(P[i], line, 0)
    fw, closed = trace(P[i], d, line, True)
    if closed: path = fw + [fw[0]]
    else:
        bw, _ = trace(P[i], -d, line, False)
        path = bw[::-1] + fw[1:]
    arr = np.array(path)
    if len(arr) * STEP < 1.5: lines.append(np.zeros((0, 2))); continue
    lines.append(arr)
lines = [a for a in lines if len(a)]
# raccords : extrémités proches (moins de 1,5 m) réunies, petits bouts déjà couverts par un autre mur retirés
def covered(a, others):
    if not others: return False
    t2 = cKDTree(np.vstack(others)); return t2.query(a)[0].max() < 0.6
lines.sort(key=len, reverse=True)
lines = [a for k, a in enumerate(lines) if not (len(a) * STEP < 4 and covered(a, lines[:k] + lines[k + 1:]))]
changed = True
while changed:
    changed = False
    ends = []
    for k, a in enumerate(lines):
        if np.hypot(*(a[0] - a[-1])) < 1e-6: continue
        ends += [(k, 0), (k, 1)]
    best = None
    for x in range(len(ends)):
        for y in range(x + 1, len(ends)):
            (ka, ea), (kb, eb) = ends[x], ends[y]
            pa = lines[ka][-1 if ea else 0]; pb = lines[kb][-1 if eb else 0]
            d = np.hypot(*(pa - pb))
            if d < 1.5 and (best is None or d < best[0]): best = (d, ka, ea, kb, eb)
    if best:
        d, ka, ea, kb, eb = best
        a = lines[ka] if ea else lines[ka][::-1]
        if ka == kb:
            lines[ka] = np.vstack([a, a[:1]])
        else:
            b = lines[kb] if not eb else lines[kb][::-1]
            joined = np.vstack([a, b])
            lines = [l for k, l in enumerate(lines) if k not in (ka, kb)] + [joined]
        changed = True
# pas régulier (0,5 m) après raccords
def resample(a):
    seg = np.hypot(*np.diff(a, axis=0).T); s = np.concatenate([[0], np.cumsum(seg)])
    n = max(2, int(round(s[-1] / STEP)) + 1); u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, a[:, 0]), np.interp(u, s, a[:, 1])], axis=1)
lines = [resample(a) for a in lines if np.sum(np.hypot(*np.diff(a, axis=0).T)) > 3]
def smooth(arr):
    # lissage gaussien ; près des vrais angles (carrefour, coins à 90°) l'écart type descend à 0,3 m pour garder l'angle
    closed = np.hypot(*(arr[0] - arr[-1])) < 1e-6
    n = len(arr)
    J = lambda j: (j % (n - 1)) if closed else min(n - 1, max(0, j))
    corner = np.zeros(n)
    for i in range(n):
        a = arr[J(i)] - arr[J(i - 3)]; b = arr[J(i + 3)] - arr[J(i)]
        if np.hypot(*a) > 1e-6 and np.hypot(*b) > 1e-6:
            c = np.dot(a, b) / np.hypot(*a) / np.hypot(*b)
            if c < math.cos(math.radians(50)): corner[i] = 1
    blur = np.array([max(corner[J(i + k)] * math.exp(-0.5 * (k * STEP / 1.5) ** 2) for k in range(-8, 9)) for i in range(n)])
    sigmas = SMOOTH - (SMOOTH - 0.3) * np.minimum(1, blur * 1.5)
    out = []
    for i in range(n):
        sig = sigmas[i] / STEP; rad = max(1, int(3 * sig))
        acc = np.zeros(2); tw = 0
        for k in range(-rad, rad + 1):
            j = i + k
            if closed: j %= (n - 1)
            elif j < 0 or j >= n: continue
            w = math.exp(-0.5 * (k / sig) ** 2); acc += arr[j] * w; tw += w
        out.append(acc / tw)
    out = np.array(out)
    if closed: out[-1] = out[0]
    else: out[0], out[-1] = arr[0], arr[-1]
    return out
res = []; worst = 0
for arr in lines:
    s = smooth(arr)
    # écart au nuage d'origine
    dist, _ = tree.query(s); worst = max(worst, dist.max())
    res.append(s)
total = sum(np.sum(np.hypot(*np.diff(a, axis=0).T)) for a in res)
print(f'{len(res)} murs, {total:.0f} m, écart max au mur d\'origine {worst:.2f} m, points non couverts {np.sum(tree.query(np.vstack(res))[0] > 9):d}')
# couverture : points d'origine loin de tout mur lissé
rt = cKDTree(np.vstack(res)); dd, _ = rt.query(P)
print(f'couverture : points d\'origine à plus de 0,5 m d\'un mur lissé : {np.sum(dd > 0.5)} / {len(P)} (max {dd.max():.2f} m)')
# simplification (Douglas-Peucker, tolérance TOL) : moins d'arêtes internes. Chaque arête verticale entre deux triangles
# du mur peut faire « accrocher » la voiture (collision fantôme) : une ligne droite doit être un seul grand rectangle.
TOL = float(os.environ.get('TOL', 0.02))
def dp(a):
    keep = np.zeros(len(a), bool); keep[0] = keep[-1] = True; stack = [(0, len(a) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1: continue
        A, B = a[i], a[j]; d = B - A; L = np.hypot(*d)
        seg = a[i + 1:j] - A
        dist = np.abs(seg[:, 0] * d[1] - seg[:, 1] * d[0]) / L if L > 1e-9 else np.hypot(seg[:, 0], seg[:, 1])
        k = int(np.argmax(dist))
        if dist[k] > TOL: keep[i + 1 + k] = True; stack += [(i, i + 1 + k), (i + 1 + k, j)]
    return a[keep]
def dpc(a):
    if np.hypot(*(a[0] - a[-1])) < 1e-6:     # boucle fermée : coupée en deux au point le plus loin du départ
        far = int(np.argmax(np.hypot(*(a - a[0]).T)))
        return np.vstack([dp(a[:far + 1]), dp(a[far:])[1:]])
    return dp(a)
json.dump([[[round(x, 3), round(z, 3)] for x, z in a] for a in res], open('/tmp/rails-dense.json', 'w'))
res = [dpc(a) for a in res]
print('après simplification :', sum(len(a) for a in res), 'points ; segments de', round(min(np.hypot(*np.diff(a, axis=0).T).min() for a in res), 2), 'à', round(max(np.hypot(*np.diff(a, axis=0).T).max() for a in res), 1), 'm')
json.dump([[[round(x, 3), round(z, 3)] for x, z in a] for a in res], open('/tmp/rails-lines.json', 'w'))
# côté de la route : une ligne fermée contenue dans aucune autre a la route à l'intérieur, une ligne contenue dans une
# autre (îlot) l'a à l'extérieur. side = +1 : route à gauche de la ligne (normale (-dz, dx)), -1 : à droite.
def inside(p, poly):
    x, z = p; c = False
    for i in range(len(poly) - 1):
        (x1, z1), (x2, z2) = poly[i], poly[i + 1]
        if (z1 > z) != (z2 > z) and x < x1 + (z - z1) * (x2 - x1) / (z2 - z1): c = not c
    return c
sides = []
for k, a in enumerate(res):
    depth = sum(inside(a[0], b) for j, b in enumerate(res) if j != k)
    area = sum(a[i][0] * a[i + 1][1] - a[i + 1][0] * a[i][1] for i in range(len(a) - 1)) / 2
    # area > 0 : tourne dans le sens x → z, l'intérieur est à gauche (normale (-dz, dx))
    roadInside = depth % 2 == 0
    sides.append((1 if area > 0 else -1) * (1 if roadInside else -1))
print('côtés de la route :', sides)
out = os.environ.get('FOLIO_SRC')
if out:
    open(f'{out}/sources/data/circuitRails.js', 'w').write('// généré par tools/grand-tour/rails_smooth.py : murs des glissières du circuit, lissés et simplifiés\n// side : +1 = route à gauche de la ligne (normale (-dz, dx)), -1 = à droite ; points : [x, z]\nexport const circuitRails = ' + json.dumps([{ 'side': sd, 'points': [[round(x, 3), round(z, 3)] for x, z in a] } for sd, a in zip(sides, res)], separators=(',', ':')) + '\n')
if len(sys.argv) > 2:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    views = [None, (-20, 10, -40, -10), (-50, -25, -40, -10), (35, 70, -95, -35)]
    fig, ax = plt.subplots(2, 2, figsize=(18, 18))
    for A, view in zip(ax.flat, views):
        A.scatter(P[:, 0], P[:, 1], s=0.3, c='#bbb')
        for a in res: A.plot(a[:, 0], a[:, 1], '-', lw=1)
        A.set_aspect('equal')
        if view: A.set_xlim(view[0], view[1]); A.set_ylim(view[2], view[3])
    plt.savefig(sys.argv[2], dpi=60)
