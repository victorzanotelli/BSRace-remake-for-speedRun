// Voiture posée à l'arrêt sur la voie relevée : glisse-t-elle ? Et en roulant à vitesse donnée le long de la voie ?
import { launch } from './runner.mjs'
const { newGame, close } = await launch({ root: process.env.FOLIO_DIST || new URL('../../../folio-2025/dist', import.meta.url).pathname })
const page = await newGame('tas&skip')
console.log(await page.evaluate(() =>
{
    const g = window.game, c = g.world.areas.circuit, v = g.physicalVehicle, L = c.loop.data, loop = c.loop, out = []
    tas.startRace('circuit'); tas.step(240)
    const place = (i, off) =>
    {
        const ce = L.center[i], e = L.left[i], nx = (e[0] - ce[0]) / 6, nz = (e[1] - ce[1]) / 6
        const a = L.center[i - 2], b = L.center[i + 2], heading = Math.atan2(-(b[1] - a[1]), b[0] - a[0])
        const x = ce[0] + nx * off, z = ce[1] + nz * off
        v.moveTo({ x, y: loop.yAt(i, x, z) + 1.3, z }, heading)
        return { nx, nz }
    }
    const lateral = (i, nx, nz) => (v.position.x - L.center[i][0]) * nx + (v.position.z - L.center[i][1]) * nz
    for(const i of [ 60, 120, 180 ])
    {
        const { nx, nz } = place(i, 0)
        const lat = []
        for(let k = 0; k < 180; k++) { tas.input = { throttle: 0, steer: 0, boost: false, brake: true, susp: null }; tas.step(); if(k % 30 === 0) lat.push(lateral(i, nx, nz).toFixed(2) + '/' + v.position.y.toFixed(1)) }
        out.push(`arrêt, point ${i} (relevé ${L.bank[i]}) : écart latéral / hauteur ${lat.join(' ')}`)
    }
    // en roulant : suivi de la ligne centrale à vitesse limitée
    for(const target of [ 4, 6, 8, 10, 14, 20, 26 ])
    {
        place(25, 0)
        { const a = L.center[23], b = L.center[27], d = Math.hypot(b[0] - a[0], b[1] - a[1]); tas.step(1); v.chassis.physical.body.setLinvel({ x: (b[0] - a[0]) / d * target, y: 0, z: (b[1] - a[1]) / d * target }, true) }
        let seg = 25, fell = null, maxLat = 0
        for(let f = 0; f < 60 * 20; f++)
        {
            const px = v.position.x, pz = v.position.z
            let best = seg, bd = 1e9
            for(let i = seg; i < Math.min(L.center.length - 1, seg + 10); i++) { const d = Math.hypot(L.center[i][0] - px, L.center[i][1] - pz); if(d < bd) { bd = d; best = i } }
            seg = best
            const t = L.center[Math.min(L.center.length - 1, seg + 5)]
            let diff = Math.atan2(t[1] - pz, t[0] - px) - Math.atan2(v.forward.z, v.forward.x)
            while(diff > Math.PI) diff -= 2 * Math.PI; while(diff < - Math.PI) diff += 2 * Math.PI
            tas.input = { throttle: v.speed > target ? 0 : 1, steer: Math.max(-1, Math.min(1, - diff * 2.5)), boost: false, brake: v.speed > target + 4, susp: null }
            tas.step()
            const e = L.left[seg], ce = L.center[seg], lat = ((v.position.x - ce[0]) * (e[0] - ce[0]) + (v.position.z - ce[1]) * (e[1] - ce[1])) / 6
            if(Math.abs(lat) > 6.5 || v.position.y < loop.yAt(seg, v.position.x, v.position.z) - 0.3) { fell = `tombée au point ${seg} (${(f / 60).toFixed(1)} s) côté ${lat > 0 ? 'haut' : 'bas'}`; break }
            if(seg > 255) break
        }
        out.push(`vitesse ${target} m/s : ${fell || 'arrivée au point ' + seg}`)
    }
    return out.join('\n')
}))
await close()
