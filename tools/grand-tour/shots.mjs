// Capture : voiture posée en (x, z, cap) pendant le Grand tour
import { launch } from './runner.mjs'
const spots = JSON.parse(process.env.SPOTS)
const { newGame, close } = await launch({ root: process.env.FOLIO_DIST || new URL('../../../folio-2025/dist', import.meta.url).pathname, width: 1100, height: 620 })
const page = await newGame('tas&skip&course=tour')
const errors = []
page.on('pageerror', e => errors.push(e.message))
await page.evaluate(() => { tas.startRace('tour'); tas.step(240) })
for(const [ name, x, z, heading, y = 1 ] of spots)
{
    await page.evaluate(({ x, z, heading, y }) =>
    {
        window.game.physicalVehicle.moveTo({ x, y, z }, heading)
        tas.input = { throttle: 0, steer: 0, boost: false, brake: true, susp: null }; tas.step(40)
    }, { x, z, heading, y })
    await page.waitForTimeout(3000)
    await page.evaluate(() => { tas.renderOriginal?.(); tas.renderOriginal?.() })
    await page.waitForTimeout(3000)
    await page.screenshot({ path: `${process.env.SHOTS || '.'}/${name}.png` })
}
console.log(errors.length ? errors.slice(0, 3) : 'aucune erreur')
await close()
