import { launch } from './runner.mjs'
const { newGame, close } = await launch({ root: '/home/claude/src/folio-2025/dist' })
const page = await newGame('tas&skip')
console.log(await page.evaluate(() =>
{
    const g = window.game, c = g.world.areas.circuit, k = c.loop.data.kicker, w = g.physics.world, R = g.RAPIER, out = []
    const scan = (label) =>
    {
        out.push('== ' + label)
        w.forEachCollider((col) => { const t = col.translation(); if(Math.abs(t.x - k.x) < 12 && t.z > k.z0 - 10 && t.z < k.z1 + 10 && t.y < 6) out.push(`collider type ${col.shapeType()} en (${t.x.toFixed(1)},${t.y.toFixed(2)},${t.z.toFixed(1)}) actif ${col.isEnabled()} capteur ${col.isSensor()} parent ${col.parent()?.handle}`) })
        const nodes = []; g.scene.traverse((n) => { if(n.name && /jump|ramp|kick|tremplin/i.test(n.name)) { const p = new (n.position.constructor)(); n.getWorldPosition(p); nodes.push(`${n.name}@(${p.x.toFixed(1)},${p.y.toFixed(1)},${p.z.toFixed(1)}) visible ${n.visible}`) } })
        out.push('noeuds : ' + nodes.join(' ; '))
        const rows = []
        for(const z of [k.z0 + 1, k.z0 + 6, k.z0 + 12, k.z0 + 18, k.z1 - 2, k.z1 - 0.3, k.z1 + 1])
        {
            const prof = k.profile.reduce((acc, [pz, ph], j) => { if(j && z >= k.profile[j - 1][0] && z <= pz) { const [qz, qh] = k.profile[j - 1]; return qh + (ph - qh) * (z - qz) / (pz - qz) } return acc }, null)
            const hits = [ -5.5, -3, 0, 3, 5.5 ].map((dx) => { const h = w.castRay(new R.Ray({ x: k.x + dx, y: 6, z }, { x: 0, y: -1, z: 0 }), 30, true); return h ? (6 - h.timeOfImpact).toFixed(2) : '-' })
            rows.push(`z ${z.toFixed(1)} profil ${prof?.toFixed(2) ?? '-'} rayons ${hits.join('/')}`)
        }
        out.push(rows.join('\n'))
    }
    scan('au chargement')
    tas.startRace('circuit'); tas.step(60)
    scan('après départ')
    return out.join('\n')
}))
await close()
