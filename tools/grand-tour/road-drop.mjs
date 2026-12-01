// Voiture lâchée au-dessus de la route (sol et parcours aérien) avec une vitesse verticale : traverse-t-elle la route ?
import { launch } from './runner.mjs'
import fs from 'node:fs'
const H = (await import(new URL('../../../folio-2025/sources/data/grandTour.js', import.meta.url).href)).grandTourIsland.heights
const { newGame, close } = await launch({ root: process.env.FOLIO_DIST || new URL('../../../folio-2025/dist', import.meta.url).pathname })
const page = await newGame('tas&skip&course=tour')
console.log(await page.evaluate((H) =>
{
    const c = window.game.world.areas.circuit, o = c.tourObstacles, v = window.game.physicalVehicle, body = v.chassis.physical.body
    tas.startRace('tour'); tas.step(200)
    const out = []; let bad = 0, total = 0
    for(let idx = 20; idx < o.centers.length - 5; idx += 23)
        for(const [ off, vy ] of [ [ 0, -8 ], [ 4, -14 ], [ -4, -14 ] ])
        {
            const f = o.frameAt(o.lengths[idx]), h = H[idx]
            if(c.rails && (window.__gaps || []).includes(idx)) continue
            v.moveTo({ x: f.x + f.nx * off, y: h + 3, z: f.z + f.nz * off }, Math.atan2(- f.tz, f.tx))
            tas.input = { throttle: 0, steer: 0, boost: false, brake: true, susp: null }; tas.step(1)
            body.setLinvel({ x: 0, y: vy, z: 0 }, true)
            tas.step(60)
            total++
            if(v.position.y < h + 0.3) { bad++; out.push(`indice ${idx} décalage ${off} : y ${v.position.y.toFixed(2)} pour une route à ${h}`) }
        }
    return `${bad} traversées sur ${total}\n` + out.slice(0, 10).join('\n')
}, H))
await close()
