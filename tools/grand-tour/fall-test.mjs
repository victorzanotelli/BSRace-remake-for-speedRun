// Chute dans le trou du saut à faible vitesse : la voiture doit être renvoyée à la dernière porte
import { launch } from './runner.mjs'
import fs from 'node:fs'
const H = (await import(new URL('../../../folio-2025/sources/data/grandTour.js', import.meta.url).href)).grandTourIsland.heights
const { newGame, close } = await launch({ root: process.env.FOLIO_DIST || new URL('../../../folio-2025/dist', import.meta.url).pathname })
const page = await newGame('tas&skip&course=tour')
console.log(await page.evaluate((H) =>
{
    const c = window.game.world.areas.circuit, o = c.tourObstacles, v = window.game.physicalVehicle
    tas.startRace('tour'); tas.step(200)
    const idx = 346, f = o.frameAt(o.lengths[idx])
    v.moveTo({ x: f.x, y: H[idx] + 1.3, z: f.z }, Math.atan2(- f.tz, f.tx))
    const log = []
    for(let k = 0; k < 400; k++)
    {
        tas.input = { throttle: k < 60 ? 0.5 : 0, steer: 0, boost: false, brake: false, susp: null }; tas.step()
        if(k % 20 === 0) log.push(`${k}: (${v.position.x.toFixed(1)}, ${v.position.y.toFixed(1)}, ${v.position.z.toFixed(1)})`)
    }
    return log.join(' | ')
}, H))
await close()
