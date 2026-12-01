import json, sys, subprocess, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import os
SRC = os.environ.get('FOLIO_SRC', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../folio-2025'))
subprocess.run(['node', '-e', "import('" + os.path.abspath(SRC) + "/sources/data/grandTour.js').then(m=>require('fs').writeFileSync('/tmp/gt2.json',JSON.stringify({island:m.grandTourIsland,gates:m.grandTourGates,guide:m.grandTourGuide})))"], check=True)
d = json.load(open('map-a.json')); N, half = d['N'], d['half']; g = np.array(d['ground']).reshape(N, N)
t = json.load(open('/tmp/gt2.json')); I = t['island']; H = I['heights']
X0, X1, Z0, Z1 = [int(v) for v in (sys.argv[2].split(',') if len(sys.argv) > 2 else (-45, 90, -45, 85))]
fig, ax = plt.subplots(figsize=(12, 11.5))
ax.imshow(np.where(g < -50, np.nan, g), extent=[-half, half, half, -half], cmap='terrain', vmin=-3, vmax=6, alpha=.4)
for s in d['segs']: ax.plot([s[0], s[2]], [s[1], s[3]], color='#0a0', lw=2)
order = sorted(range(len(H) - 1), key=lambda i: H[i])
for i in order:
    for L, R in ((I['roadLeft'], I['roadRight']),):
        poly = [L[i], L[i + 1], R[i + 1], R[i]]
        c = plt.cm.autumn_r(min(1, H[i] / 5)) if H[i] > 0.05 else (.55, .6, .8)
        ax.fill([p[0] for p in poly], [p[1] for p in poly], color=c, lw=0)
for i in range(len(H)):
    if I['kerbFlags'][i]: ax.plot(I['kerbLeft'][i][0], I['kerbLeft'][i][1], 'r.', ms=2); ax.plot(I['kerbRight'][i][0], I['kerbRight'][i][1], 'r.', ms=2)
for b in I['barriers']:
    for p, q in zip(b, b[1:]): ax.plot([p[0], q[0]], [p[1], q[1]], color='k' if p[2] < 0.5 else '#a00', lw=1.2)
for gg in t['gates']: ax.plot(gg['x'], gg['z'], 'ko', ms=5); ax.text(gg['x'] + 1, gg['z'] - 1, gg['label'], fontsize=8, clip_on=True)
for i in range(I['viaduct'][0], I['viaduct'][1], 10): ax.text(*[(I['physLeft'][i][k] + I['physRight'][i][k]) / 2 for k in (0, 1)], f'{H[i]:.1f}', fontsize=7, ha='center', clip_on=True)
ax.set_xlim(X0, X1); ax.set_ylim(Z1, Z0); ax.set_aspect('equal'); ax.grid(True, lw=.3)
plt.savefig(sys.argv[1], dpi=80, bbox_inches='tight')
