# Boucle aérienne du tremplin : écrit sources/data/circuitLoop.js à partir de loop.json (via loop.py → loop.out.json)
import json, math, os, sys, subprocess
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get('FOLIO_SRC', os.path.join(HERE, '../../../folio-2025')) + '/sources/data/circuitLoop.js'
CTRL = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'loop.json')))
subprocess.run([ 'python3', os.path.join(HERE, 'loop.py'), sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'loop.json') ], check=True)
L = json.load(open(CTRL.get('out', 'loop.out.json')))
C, H, B = L['center'], L['heights'], L['bank']; n = len(C)
HALF = 6.0
def normal(i):
    a, b = C[max(0, i - 1)], C[min(n - 1, i + 1)]; d = math.dist(a, b) or 1
    return (-(b[1] - a[1]) / d, (b[0] - a[0]) / d)
left, right = [], []
for i in range(n):
    nx, nz = normal(i)
    left.append([ round(C[i][0] + nx * HALF, 2), round(C[i][1] + nz * HALF, 2) ]); right.append([ round(C[i][0] - nx * HALF, 2), round(C[i][1] - nz * HALF, 2) ])
# route du circuit : remplissage entre les glissières (grille 0,5 m), depuis le trajet de course
M = json.load(open(os.path.join(HERE, 'map-a.json'))); N, half, res = M['N'], M['half'], M['res']
wall = bytearray(N * N)
cell = lambda x, z: (int((x + half) / res), int((z + half) / res))
for ax, az, bx, bz in M['segs']:
    steps = int(math.dist((ax, az), (bx, bz)) / (res / 3)) + 1
    for k in range(steps + 1):
        ix, iz = cell(ax + (bx - ax) * k / steps, az + (bz - az) * k / steps)
        if 0 <= ix < N and 0 <= iz < N: wall[iz * N + ix] = 1
# (le remplissage fuit par les ouvertures des glissières : on prend une bande de 8 m autour du trajet de course)
road = bytearray(N * N)
path = json.load(open(os.path.join(HERE, 'path-a-circuit-1.8.json')))['path']
dense = []
for (ax, az), (bx, bz) in zip(path, path[1:]):
    steps = int(math.dist((ax, az), (bx, bz)) / res) + 1
    dense += [ (ax + (bx - ax) * k / steps, az + (bz - az) * k / steps) for k in range(steps) ]
R = int(8 / res)
for x, z in dense:
    ix, iz = cell(x, z)
    for dx in range(-R, R + 1):
        for dz in range(-R, R + 1):
            if dx * dx + dz * dz <= R * R and 0 <= ix + dx < N and 0 <= iz + dz < N: road[(iz + dz) * N + ix + dx] = 1
print('route du circuit : %.0f %% de la carte' % (100 * sum(road) / len(road)))
def on_road(x, z, margin=0):
    r = int(margin / res) + 1
    ix, iz = cell(x, z)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            jx, jz = ix + dx, iz + dz
            if 0 <= jx < N and 0 <= jz < N and (road[jz * N + jx] or wall[jz * N + jx]): return True
    return False
# piliers : tous les 10 m sous les bords, hors de la route du circuit (1,5 m de marge), tablier à plus de 1,5 m
pillars = []
for i in range(4, n - 4, 10):
    if H[i] < 1.5: continue
    for e in (left[i], right[i]):
        x = C[i][0] + (e[0] - C[i][0]) * 0.75; z = C[i][1] + (e[1] - C[i][1]) * 0.75
        pillars.append([ round(x, 2), round(z, 2), i ])   # tri dans le jeu (colliders de la route du circuit)
# sol hors route sous la boucle (chute = retour à la dernière porte) : centres des points dont le dessous n'est pas la route
offroad = [ 0 if on_road(C[i][0], C[i][1], 0) else 1 for i in range(n) ]
g = CTRL['gate']; gi = min(range(n), key=lambda i: math.dist(C[i], g['at']))
a, b = C[gi - 2], C[gi + 2]
gate = { 'label': g['label'], 'x': C[gi][0], 'z': C[gi][1], 'y': H[gi], 'rotation': round(math.atan2(-(b[0] - a[0]), -(b[1] - a[1])), 4), 'halfWidth': 6.5, 'after': g['after'] }
P = lambda arr: ', '.join(f'[{a}, {b}]' for a, b in arr)
k = CTRL['kicker']
# profil du tremplin : raide au pied, presque plat à la lèvre (angle de sortie « angle » degrés)
Lk = k['z1'] - k['z0']; alpha = math.tan(math.radians(k['angle'])) * Lk / k['height']
profile = []
for j in range(int(Lk) + 1):
    u = j / int(Lk); profile.append((round(k['z0'] + Lk * u, 2), round(k['height'] * (alpha * u + (1 - alpha) * (1 - (1 - u) ** 2)), 3)))
js = f"""// Boucle aérienne du tremplin du circuit (généré par tools/grand-tour/loop_gen.py, ne pas modifier à la main)
// Sans barrières, relevée dans les virages ; une porte au sommet ; la sortie s'arrête net au-dessus de la réception (saut).
export const circuitLoop = {{
    halfWidth: {HALF},
    center: [ {P(C)} ],
    left: [ {P(left)} ],
    right: [ {P(right)} ],
    heights: [ {', '.join(str(h) for h in H)} ],
    bank: [ {', '.join(str(v) for v in B)} ],
    offroad: [ {', '.join(str(v) for v in offroad)} ],
    pillars: [ {', '.join(f'[{x}, {z}, {i}]' for x, z, i in pillars)} ],
    gate: {json.dumps(gate)},
    kicker: {{ x: {k['x']}, width: {k['w']}, z0: {k['z0']}, z1: {k['z1']}, height: {k['height']}, profile: [ {P(profile)} ] }},
}}
"""
open(SRC, 'w').write(js)
print(f'{n} points, {len(pillars)} piliers, porte « {gate["label"]} » à {gate["y"]} m, {sum(offroad)} points au-dessus du hors-piste')
