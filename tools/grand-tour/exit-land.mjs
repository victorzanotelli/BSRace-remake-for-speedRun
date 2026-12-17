// Sortie de la boucle : saut au bout de la voie à différentes vitesses ; où la voiture atterrit, se retourne-t-elle ?
import { launch } from './runner.mjs'
const SPEEDS = (process.env.SPEEDS || '8,11,14,17,20').split(',').map(Number)
const { newGame, close } = await launch({ root: process.env.ROOT || '/home/claude/src/folio-2025/dist' })
const page = await newGame('tas&skip')
console.log(await page.evaluate(({ SPEEDS }) =>
{
    const g = window.game, c = g.world.areas.circuit, v = g.physicalVehicle, L = c.loop.data, loop = c.loop, body = v.chassis.physical.body, out = []
    tas.startRace('circuit'); tas.step(200)
    const n = L.center.length
    for(const target of SPEEDS)
    {
        const i = n - 30, ce = L.center[i], a = L.center[i - 2], b = L.center[i + 2], d = Math.hypot(b[0] - a[0], b[1] - a[1])
        v.moveTo({ x: ce[0], y: loop.yAt(i, ce[0], ce[1]) + 1.2, z: ce[1] }, Math.atan2(-(b[1] - a[1]), b[0] - a[0]))
        tas.step(1); body.setLinvel({ x: (b[0] - a[0]) / d * target, y: 0, z: (b[1] - a[1]) / d * target }, true)
        let airborne = false, land = null, maxTilt = 0, noWheels = 0, log = []
        for(let f = 0; f < 240; f++)
        {
            tas.input = { throttle: v.speed < target ? 1 : 0, steer: 0, boost: false, brake: false, susp: null }
            tas.step()
            const tilt = Math.acos(Math.max(-1, Math.min(1, v.upward.y))) * 180 / Math.PI
            if(v.wheels.inContactCount === 0) { airborne = true; noWheels++ }
            if(airborne && !land && v.position.y < 4 && v.wheels.inContactCount > 0) land = `atterrit z ${v.position.z.toFixed(1)} y ${v.position.y.toFixed(1)}`
            if(airborne) maxTilt = Math.max(maxTilt, tilt)
            if(f % 20 === 0) log.push(`(${v.position.y.toFixed(1)},${v.position.z.toFixed(0)})v${v.speed.toFixed(0)}`)
        }
        out.push(`${target} m/s : ${land ?? 'pas atterri (sur la route ?)'} ; inclinaison max ${maxTilt.toFixed(0)}°, images sans roue ${noWheels}, fin (${v.position.x.toFixed(0)},${v.position.y.toFixed(1)},${v.position.z.toFixed(0)}) v${v.speed.toFixed(0)}\n   ${log.join(' ')}`)
    }
    return out.join('\n')
}, { SPEEDS }))
await close()
