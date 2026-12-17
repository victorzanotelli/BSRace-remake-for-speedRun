import { launch } from './runner.mjs'
import fs from 'node:fs'
const { newGame, close } = await launch({ root: '/home/claude/src/folio-2025/dist' })
const page = await newGame('tas&skip')
const r = await page.evaluate(() =>
{
    const c = window.game.world.areas.circuit, col = c.rails.collider, t = col.translation()
    const v = Array.from(col.vertices()), idx = Array.from(col.indices())
    const vis = c.rails.mesh, g = vis.geometry, p = g.attributes.position
    vis.updateWorldMatrix(true, false)
    const vv = []; const V = new (vis.position.constructor)()
    for(let i = 0; i < p.count; i++) { V.fromBufferAttribute(p, i).applyMatrix4(vis.matrixWorld); vv.push([+V.x.toFixed(3), +V.y.toFixed(3), +V.z.toFixed(3)]) }
    const b = c.rails.object.physical.body.translation()
    return { t, b, v, idx, friction: col.friction(), vis: vv, visIndex: g.index ? Array.from(g.index.array) : null, shapeCount: c.rails.object.physical.colliders.length, roadColliders: c.loop.roadBody ? null : null }
})
fs.writeFileSync('/tmp/rails.json', JSON.stringify(r))
console.log('collider', r.v.length / 3, 'sommets', r.idx.length / 3, 'triangles, visuel', r.vis.length, 'sommets, frottement', r.friction, 'colliders', r.shapeCount, 't', JSON.stringify(r.t), 'b', JSON.stringify(r.b))
await close()
