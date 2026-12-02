// Lancers au tremplin selon l'élan : la voiture atteint-elle la réception de la boucle ?
import { launch } from './runner.mjs'
const { newGame, close } = await launch({ root: process.env.FOLIO_DIST || new URL('../../../folio-2025/dist', import.meta.url).pathname })
const page = await newGame('tas&skip')
console.log(await page.evaluate(() =>
{
    const g = window.game, c = g.world.areas.circuit, v = g.physicalVehicle, L = c.loop, out = []
    out.push(`boucle : ${!!L} ; portes circuit ${c.courses.circuit.length} (${c.courses.circuit.map(k => k.label || k.index).join(', ')}) ; tour ${c.courses.tour.length}`)
    tas.startRace('circuit'); tas.step(240)
    for(const [ z0, boost, label ] of [ [ -56, false, 'lent' ], [ -66, false, 'sans boost' ], [ -64, true, 'boost court' ], [ -76, true, 'boost 14 m' ], [ -75, false, 'sans boost 13 m' ] ])
    {
        v.moveTo({ x: -38.2, y: 1.2, z: z0 }, - Math.PI / 2)
        tas.input = { throttle: 0, steer: 0, boost: false, brake: true, susp: null }; tas.step(30)
        let lip = null, maxY = 0, pts = []
        for(let k = 0; k < 240; k++)
        {
            const h = Math.atan2(v.forward.z, v.forward.x), diff = Math.PI / 2 - h
            tas.input = { throttle: 1, steer: Math.max(-1, Math.min(1, -diff * 2 - (v.position.x + 38.2) * 0.1)), boost, brake: false, susp: null }; tas.step()
            if(v.position.z > -36 && lip === null) lip = v.speed.toFixed(1)
            if(v.position.z > -36) maxY = Math.max(maxY, v.position.y)
            if(v.position.z > -36 && k % 5 === 0 && pts.length < 12) pts.push(`${v.position.x.toFixed(0)},${v.position.z.toFixed(0)}/${v.position.y.toFixed(1)}`)
        }
        out.push(`${label} : ${lip} m/s à la lèvre, max ${maxY.toFixed(1)} ; ${pts.join(' ')}`)
    }
    return out.join('\n')
}))
await close()
