// Captures de la démo à des images données (FRAMES=a,b,c) : position de la voiture + image
import { launch } from './runner.mjs'
import fs from 'node:fs'
const data = JSON.parse(fs.readFileSync(process.argv[2]))
const frames = process.env.FRAMES.split(',').map(Number)
const map = { l: 'low', m: 'mid', h: 'high' }
const movie = data.inputs.map(([ t, s, b, k, j ]) => ({ throttle: t, steer: s, boost: !!b, brake: !!k, susp: j ? [ ...j ].map(c => map[c]) : null }))
const { newGame, close } = await launch({ root: process.env.FOLIO_DIST || new URL('../../../folio-2025/dist', import.meta.url).pathname, width: 1100, height: 620 })
const page = await newGame('tas&skip&course=tour')
await page.evaluate(() => { tas.startRace('tour'); window.__f = 0 })
for(const frame of frames)
{
    for(;;)
    {
        const left = await page.evaluate(({ movie, frame }) => { for(const g of window.game.audio.groups.values()) for(const it of g.items) if(it.howl) it.howl._queue = []; for(const song of window.game.audio.playlist?.songs || []) if(song.sound) song.sound._queue = []; const stop = Math.min(frame, window.__f + 200); while(window.__f < stop) { tas.input = movie[window.__f]; tas.step(); window.__f++ } return frame - window.__f }, { movie, frame })
        if(left <= 0) break
    }
    const info = await page.evaluate(({ movie, frame }) =>
    {
        const v = window.game.physicalVehicle
        const bridge = window.game.world.areas.circuit.rails.bridge
        return `image ${frame} : (${v.position.x.toFixed(1)}, ${v.position.y.toFixed(1)}, ${v.position.z.toFixed(1)}) ponts masqués ${bridge.clusters.filter(c => !c.group.visible).length}/${bridge.clusters.length}`
    }, { movie, frame })
    console.log(info)
    await page.waitForTimeout(2500)
    await page.evaluate(() => { tas.renderOriginal?.(); tas.renderOriginal?.() })
    await page.waitForTimeout(2500)
    await page.screenshot({ path: `./d-${frame}.png` })
}
await close()
