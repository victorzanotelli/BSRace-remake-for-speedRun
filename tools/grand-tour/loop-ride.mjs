// Tour de la boucle : élan, tremplin, suivi de la ligne centrale, porte Boucle, saut de sortie
import { launch } from './runner.mjs'
const SPEED = Number(process.env.SPEED || 18)
const { newGame, close } = await launch({ root: process.env.FOLIO_DIST || new URL('../../../folio-2025/dist', import.meta.url).pathname })
const page = await newGame('tas&skip')
console.log(await page.evaluate((SPEED) =>
{
    const g = window.game, c = g.world.areas.circuit, v = g.physicalVehicle, L = c.loop.data
    tas.startRace('circuit'); tas.step(240)
    c.checkpoints.reachedCount = 6; c.checkpoints.items[6].setTarget()
    v.moveTo({ x: -38.2, y: 1.2, z: -80 }, - Math.PI / 2)
    tas.input = { throttle: 0, steer: 0, boost: false, brake: true, susp: null }; tas.step(30)
    const P = [ ...Array(20).keys() ].map(k => [ -38, -80 + k * 2.5 ]).concat(L.center, [ [ -38, 0 ], [ -38, 6 ] ])
    let seg = 0, log = [], events = [], prevReached = c.checkpoints.reachedCount
    for(let f = 0; f < 60 * 25; f++)
    {
        const px = v.position.x, pz = v.position.z
        let best = seg, bd = 1e9
        for(let i = seg; i < Math.min(P.length - 1, seg + 12); i++) { const d = Math.hypot(P[i][0] - px, P[i][1] - pz); if(d < bd) { bd = d; best = i } }
        seg = best
        const t = P[Math.min(P.length - 1, seg + 5)]
        let diff = Math.atan2(t[1] - pz, t[0] - px) - Math.atan2(v.forward.z, v.forward.x)
        while(diff > Math.PI) diff -= 2 * Math.PI; while(diff < - Math.PI) diff += 2 * Math.PI
        const onLoop = seg >= 20 && seg < 20 + L.center.length
        const maxSpeed = seg < 20 ? 40 : onLoop ? SPEED : 40
        tas.input = { throttle: v.speed > maxSpeed ? 0 : 1, steer: Math.max(-1, Math.min(1, - diff * 2.5)), boost: seg < 20, brake: v.speed > maxSpeed + 6, susp: null }
        tas.step()
        if(c.checkpoints.reachedCount !== prevReached) { events.push(`porte franchie (${c.checkpoints.last?.label || c.checkpoints.last?.index}) à ${(f / 60).toFixed(1)} s, y ${v.position.y.toFixed(1)}`); prevReached = c.checkpoints.reachedCount }
        if(f % 30 === 0) log.push(`${(f / 60).toFixed(1)}s (${px.toFixed(0)},${v.position.y.toFixed(1)},${pz.toFixed(0)}) v${v.speed.toFixed(0)} i${seg}`)
        if(Math.hypot(px - v.position.x, pz - v.position.z) > 5) events.push(`téléportée à ${(f / 60).toFixed(1)} s vers (${v.position.x.toFixed(0)}, ${v.position.z.toFixed(0)})`)
        if(seg >= P.length - 3 && v.position.y < 1.3) { events.push(`atterrissage z ${pz.toFixed(1)} à ${(f / 60).toFixed(1)} s, vitesse ${v.speed.toFixed(1)}`); break }
    }
    return events.join('\n') + '\n' + log.join(' | ')
}, SPEED))
await close()
