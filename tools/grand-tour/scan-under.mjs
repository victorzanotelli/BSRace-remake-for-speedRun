// Parcourt la démo : images où la voiture passe sous un tronçon du parcours aérien, et tronçons masqués
import { launch } from './runner.mjs'
import fs from 'node:fs'
const data = JSON.parse(fs.readFileSync(process.argv[2]))
const map = { l: 'low', m: 'mid', h: 'high' }
const movie = data.inputs.map(([ t, s, b, k, j ]) => ({ throttle: t, steer: s, boost: !!b, brake: !!k, susp: j ? [ ...j ].map(c => map[c]) : null }))
const { newGame, close } = await launch({ root: process.env.FOLIO_DIST || new URL('../../../folio-2025/dist', import.meta.url).pathname })
const page = await newGame('tas&skip&course=tour')
await page.evaluate(() => { tas.startRace('tour'); window.__f = 0; window.__log = [] })
for(let stop = 200; stop <= movie.length; stop += 200)
    await page.evaluate(({ movie, stop }) =>
    {
        const c = window.game.world.areas.circuit, v = window.game.physicalVehicle, C = c.tourObstacles.centers
        for(const g of window.game.audio.groups.values()) for(const it of g.items) if(it.howl) it.howl._queue = []; for(const song of window.game.audio.playlist?.songs || []) if(song.sound) song.sound._queue = [];
        while(window.__f < stop)
        {
            tas.input = movie[window.__f]; tas.step(); window.__f++
            if(window.__f % 10) continue
            const hidden = c.rails.bridge.clusters.map((k, i) => k.group.visible ? null : i).filter(i => i !== null)
            // un tablier au-dessus de la voiture à moins de 9 m ?
            const over = c.rails.bridge.clusters.some(k => k.centers.some(p => p.h > v.position.y + 1 && Math.hypot(p.x - v.position.x, p.z - v.position.z) < 12))
            if(hidden.length || over) window.__log.push(`${window.__f} (${v.position.x.toFixed(0)}, ${v.position.y.toFixed(1)}, ${v.position.z.toFixed(0)}) masqués [${hidden}]${over ? ' tablier au-dessus' : ''}`)
        }
    }, { movie, stop })
console.log((await page.evaluate(() => window.__log)).join('\n'))
await close()
