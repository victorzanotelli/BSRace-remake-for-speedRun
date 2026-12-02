// Sur la voie aérienne : contact des roues, écart à la route, vitesse angulaire, à vitesse donnée
import { launch } from './runner.mjs'
const SPEEDS = (process.env.SPEEDS || '12,20,28').split(',').map(Number)
const START = Number(process.env.START || 100)
const INIT = process.env.INIT || 999
const { newGame, close } = await launch({ root: '/home/claude/src/folio-2025/dist' })
const page = await newGame('tas&skip')
console.log(await page.evaluate(({ SPEEDS, START, INIT }) =>
{
    const g = window.game, c = g.world.areas.circuit, v = g.physicalVehicle, L = c.loop.data, loop = c.loop, body = v.chassis.physical.body, out = []
    tas.startRace('circuit'); tas.step(200)
    for(const target of SPEEDS)
    {
        const i = START, ce = L.center[i], a = L.center[i - 2], b = L.center[i + 2], d = Math.hypot(b[0] - a[0], b[1] - a[1])
        v.moveTo({ x: ce[0], y: loop.yAt(i, ce[0], ce[1]) + 1.2, z: ce[1] }, Math.atan2(-(b[1] - a[1]), b[0] - a[0]))
        tas.step(1); body.setLinvel({ x: (b[0] - a[0]) / d * Math.min(target, Number(INIT)), y: 0, z: (b[1] - a[1]) / d * Math.min(target, Number(INIT)) }, true)
        let seg = i, stats = { frames: 0, air: 0, partial: 0, angMax: 0, angSum: 0, dyMax: 0 }, log = [], end = ''
        for(let f = 0; f < 60 * 8; f++)
        {
            const px = v.position.x, pz = v.position.z
            let best = seg, bd = 1e9
            for(let k = seg; k < Math.min(L.center.length - 1, seg + 12); k++) { const dd = Math.hypot(L.center[k][0] - px, L.center[k][1] - pz); if(dd < bd) { bd = dd; best = k } }
            seg = best
            const t = L.center[Math.min(L.center.length - 1, seg + 6)]
            let diff = Math.atan2(t[1] - pz, t[0] - px) - Math.atan2(v.forward.z, v.forward.x)
            while(diff > Math.PI) diff -= 2 * Math.PI; while(diff < - Math.PI) diff += 2 * Math.PI
            tas.input = { throttle: v.speed > target ? 0 : 1, steer: Math.max(-1, Math.min(1, - diff * 2.5)), boost: v.speed < target - 2, brake: v.speed > target + 4, susp: null }
            tas.step()
            const av = body.angvel(), ang = Math.hypot(av.x, av.y, av.z)
            const n = v.wheels.inContactCount
            stats.frames++; if(n === 0) stats.air++; else if(n < 4) stats.partial++
            stats.angMax = Math.max(stats.angMax, Math.hypot(av.x, av.z)); stats.angSum += Math.hypot(av.x, av.z)
            const dy = v.position.y - loop.yAt(seg, px, pz)
            if(f % 30 === 0) log.push(`(${px.toFixed(0)},${v.position.y.toFixed(1)},${pz.toFixed(0)})${seg}:${v.speed.toFixed(0)}/${n}/${dy.toFixed(2)}`)
            if(seg > 250 || v.position.y < loop.yAt(seg, px, pz) - 1) { end = seg > 250 ? 'fin' : `tombée au point ${seg}`; break }
        }
        out.push(`${target} m/s : ${end || 'en cours point ' + seg} ; images ${stats.frames}, en l'air ${stats.air}, 1 à 3 roues ${stats.partial}, roulis/tangage moyen ${(stats.angSum / stats.frames).toFixed(2)} max ${stats.angMax.toFixed(2)} rad/s\n   ${log.join(' ')}`)
    }
    return out.join('\n')
}, { SPEEDS, START, INIT }))
await close()
