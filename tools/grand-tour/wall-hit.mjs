// Voiture lancée contre les barrières (sol et viaduc), sous plusieurs angles : traverse-t-elle ?
import { launch } from './runner.mjs'
const { newGame, close } = await launch({ root: process.env.FOLIO_DIST || new URL('../../../folio-2025/dist', import.meta.url).pathname })
const page = await newGame('tas&skip&course=tour')
await page.evaluate((H) => { window.__H = H }, (await import(new URL('../../../folio-2025/sources/data/grandTour.js', import.meta.url).href)).grandTourIsland.heights)
console.log(await page.evaluate(() =>
{
    const c = window.game.world.areas.circuit, o = c.tourObstacles, v = window.game.physicalVehicle, body = v.chassis.physical.body
    const I = c.rails, out = []
    tas.startRace('tour'); tas.step(200)
    const C = window.__c || null
    const centers = o.centers, H = []
    let through = 0, total = 0
    // points d'essai : sol (s 30, 120, 200) et aérien (indices 300, 330, 400, 450, 520)
    for(const [ idx, h ] of [ [ 30, 0 ], [ 120, 0 ], [ 200, 0 ], [ 300, -1 ], [ 330, -1 ], [ 400, -1 ], [ 450, -1 ], [ 520, -1 ] ])
        for(const side of [ 1, -1 ])
            for(const angle of [ 0.25, 0.6, 1.2 ])
                for(const speed of [ 10, 20 ])
                {
                    const f = o.frameAt(o.lengths[idx])
                    const y = (h < 0 ? window.__H[idx] : 0) + 1.3
                    // départ au centre, direction : tangente tournée vers le bord
                    const dirx = f.tx * Math.cos(angle) + f.nx * side * Math.sin(angle), dirz = f.tz * Math.cos(angle) + f.nz * side * Math.sin(angle)
                    v.moveTo({ x: f.x, y, z: f.z }, Math.atan2(- dirz, dirx))
                    tas.input = { throttle: 0, steer: 0, boost: false, brake: false, susp: null }; tas.step(2)
                    body.setLinvel({ x: dirx * speed, y: 0, z: dirz * speed }, true)
                    for(let k = 0; k < 90; k++) tas.step()
                    const p = v.position
                    // écart à la piste la plus proche à la hauteur de la voiture
                    let lateral = Infinity
                    centers.forEach((q, k) => { if(Math.abs(window.__H[k] - (p.y - 1.1)) < 2.5) lateral = Math.min(lateral, Math.hypot(q[0] - p.x, q[1] - p.z)) })
                    total++
                    if(lateral > 7.6 || p.y < y - 3) { through++; out.push(`TRAVERSÉE indice ${idx} côté ${side} angle ${angle} vitesse ${speed} → latéral ${lateral.toFixed(1)} y ${p.y.toFixed(1)}`) }
                }
    return `${through} traversées sur ${total}\n` + out.slice(0, 12).join('\n')
}))
await close()
