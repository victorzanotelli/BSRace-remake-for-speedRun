// Banc d'essai des murs : reconstruit le collider des glissières dans la page avec des options, puis
// (1) frottements le long du mur à 18 m/s en tournant vers le mur ; (2) chocs de face à 30 m/s (traversée ?)
import { launch } from './runner.mjs'
import fs from 'node:fs'
const lines = JSON.parse(fs.readFileSync(process.env.LINES || '/tmp/rails-lines.json'))
const dense = JSON.parse(fs.readFileSync('/tmp/rails-dense.json'))
const MODES = (process.env.MODES || 'plain,fix').split(',')
const { newGame, close } = await launch({ root: process.env.ROOT || '/home/claude/src/folio-2025/dist' })
const page = await newGame('tas&skip')
console.log(await page.evaluate(({ lines, dense, MODES, ONLY }) =>
{
    const g = window.game, w = g.physics.world, R = g.RAPIER, c = g.world.areas.circuit, v = g.physicalVehicle, body = v.chassis.physical.body
    const onRoad = (x, z) => { for(let i = 0; i < c.roadBody.numColliders(); i++) if(c.roadBody.collider(i).containsPoint({ x, y: -0.1, z })) return true; return false }
    tas.startRace('circuit'); tas.step(200)
    const base = c.rails.collider, rb = c.rails.object.physical.body
    const fr = base.friction(), re = base.restitution(), cg = base.collisionGroups()
    // côté route de chaque ligne
    const sideOf = (L) => { let s = 0; for(let i = 0; i < L.length - 1; i += 20) { const tx = L[i + 1][0] - L[i][0], tz = L[i + 1][1] - L[i][1], l = Math.hypot(tx, tz); if(!l) continue; s += onRoad(L[i][0] - tz / l * 3, L[i][1] + tx / l * 3) ? 1 : -1 } return s >= 0 ? 1 : -1 }
    const dsides = dense.map(sideOf), sides = lines.length === dense.length ? dsides : lines.map(sideOf)
    let current = base
    const build = (mode) =>
    {
        const vert = [], idx = []
        lines.forEach((L, li) =>
        {
            const b = vert.length / 3
            for(const [ x, z ] of L) vert.push(x, 0, z, x, 20, z)
            for(let i = 0; i < L.length - 1; i++)
            {
                const a = b + i * 2, bb = a + 1, cc = a + 2, d = a + 3
                // normale vers la route
                if((sides[li] > 0) !== (mode === 'fixr')) idx.push(a, bb, cc, bb, d, cc); else idx.push(a, cc, bb, bb, cc, d)
            }
        })
        if(mode === 'hcaps')
        {
            w.removeCollider(current, false)
            const t = rb.translation(), list = [], RAD = 0.6, Y = 1.1, vert = [], idx = []
            const off = (L, li) =>
            {
                // ligne décalée de RAD vers l'extérieur (côté opposé à la route), normale moyenne aux sommets
                return L.map((p, i) =>
                {
                    const A = L[Math.max(0, i - 1)], B = L[Math.min(L.length - 1, i + 1)]
                    const dx = B[0] - A[0], dz = B[1] - A[1], l = Math.hypot(dx, dz) || 1
                    const nx = -dz / l * dsides[li], nz = dx / l * dsides[li]
                    return [ p[0] - nx * RAD, p[1] - nz * RAD ]
                })
            }
            lines.forEach((L0, li) =>
            {
                const L = off(L0, li)
                for(let i = 0; i < L.length - 1; i++)
                {
                    const [ ax, az ] = L[i], [ bx, bz ] = L[i + 1], len = Math.hypot(bx - ax, bz - az); if(len < 1e-3) continue
                    // capsule le long de l'axe Y local : rotation qui amène Y sur (ux, 0, uz)
                    const ux = (bx - ax) / len, uz = (bz - az) / len
                    // axe de rotation = Y × u = (uz, 0, -ux) normalisé ; angle 90°
                    const s2 = Math.SQRT1_2, q = { x: uz * s2, y: 0, z: -ux * s2, w: s2 }
                    const d = R.ColliderDesc.capsule(len / 2, RAD).setTranslation((ax + bx) / 2 - t.x, Y - t.y, (az + bz) / 2 - t.z).setRotation(q)
                    list.push(w.createCollider(d.setFriction(fr).setRestitution(re).setCollisionGroups(cg), rb))
                }
                const b = vert.length / 3
                for(const [ x, z ] of L) vert.push(x - t.x, Y - t.y, z - t.z, x - t.x, 20 - t.y, z - t.z)
                for(let i = 0; i < L.length - 1; i++) { const a = b + i * 2, bb = a + 1, cc = a + 2, d = a + 3; idx.push(a, cc, bb, bb, cc, d) }
            })
            list.push(w.createCollider(R.ColliderDesc.trimesh(new Float32Array(vert), new Uint32Array(idx)).setFriction(fr).setRestitution(re).setCollisionGroups(cg), rb))
            current = list[0]; globalThis.__walls = list
            return
        }
        if(mode === 'boxes' || mode === 'capsules')
        {
            w.removeCollider(current, false)
            const t = rb.translation(), list = []
            lines.forEach((L, li) =>
            {
                for(let i = 0; i < L.length - 1; i++)
                {
                    const [ ax, az ] = L[i], [ bx, bz ] = L[i + 1], len = Math.hypot(bx - ax, bz - az); if(len < 1e-3) continue
                    const ux = (bx - ax) / len, uz = (bz - az) / len
                    const nx = -uz * sides[li], nz = ux * sides[li]   // vers la route
                    const angle = Math.atan2(-uz, ux)
                    const q = { x: 0, y: Math.sin(angle / 2), z: 0, w: Math.cos(angle / 2) }
                    let d
                    if(mode === 'boxes') d = R.ColliderDesc.cuboid(len / 2 + 0.02, 10, 0.5).setTranslation((ax + bx) / 2 - nx * 0.5 - t.x, 10 - t.y, (az + bz) / 2 - nz * 0.5 - t.z).setRotation(q)
                    else d = R.ColliderDesc.capsule(9.5, 0.5).setTranslation(ax - nx * 0.5 - t.x, 10 - t.y, az - nz * 0.5 - t.z)
                    list.push(w.createCollider(d.setFriction(fr).setRestitution(re).setCollisionGroups(cg), rb))
                }
            })
            current = list[0]; globalThis.__walls = list
            return
        }
        const flags = (mode === 'fix' || mode === 'fixr') ? R.TriMeshFlags.FIX_INTERNAL_EDGES : mode === 'oriented' ? R.TriMeshFlags.ORIENTED : mode === 'fixo' ? (R.TriMeshFlags.FIX_INTERNAL_EDGES | R.TriMeshFlags.ORIENTED) : undefined
        const desc = R.ColliderDesc.trimesh(new Float32Array(vert), new Uint32Array(idx), flags).setFriction(fr).setRestitution(re).setCollisionGroups(cg)
        w.removeCollider(current, false)
        if(globalThis.__walls) { for(const k of globalThis.__walls) if(k !== current) w.removeCollider(k, false); globalThis.__walls = null }
        current = w.createCollider(desc, rb)   // corps des glissières en (0,0,0) ? on compense
        const t = rb.translation(); current.setTranslationWrtParent({ x: -t.x, y: -t.y, z: -t.z })
    }
    const out = []
    for(const mode of MODES)
    {
        if(mode !== 'orig') build(mode)
        const badList = [], trace = []; let n = 0, sum = 0, bad = 0, through = 0, hits = 0
        dense.forEach((L, li) =>
        {
            for(let i = 6; i < L.length - 10; i += 40)
            {
                const [ x0, z0 ] = L[i], [ x1, z1 ] = L[i + 2]
                if(ONLY && Math.hypot(x0 - ONLY[0], z0 - ONLY[1]) > 2) continue
                const l = Math.hypot(x1 - x0, z1 - z0); if(!l) continue
                for(const dir of [ 1, -1 ])
                {
                    const nx = -(z1 - z0) / l * dsides[li], nz = (x1 - x0) / l * dsides[li]
                    if(!onRoad(x0 + nx * 4, z0 + nz * 4)) continue
                    const res = []
                    for(const OFF of [ 4, 0.6 ])
                    {
                        const tx = (x1 - x0) / l * dir, tz = (z1 - z0) / l * dir
                        v.moveTo({ x: x0 + nx * Math.max(1.3, OFF), y: 1.2, z: z0 + nz * Math.max(1.3, OFF) }, Math.atan2(-tz, tx))
                        tas.step(1); body.setLinvel({ x: tx * 18, y: 0, z: tz * 18 }, true); body.setAngvel({ x: 0, y: 0, z: 0 }, true)
                        let k = i, minv = 99
                        for(let f = 0; f < 60; f++)
                        {
                            let best = k, bd = 1e9
                            for(let m = Math.max(0, k - 20); m < Math.min(L.length, k + 20); m++) { const dd = Math.hypot(L[m][0] - v.position.x, L[m][1] - v.position.z); if(dd < bd) { bd = dd; best = m } }
                            k = best
                            const tk = Math.max(0, Math.min(L.length - 1, k + dir * 20)), T = L[tk]
                            const A = L[Math.max(0, tk - 1)], B = L[Math.min(L.length - 1, tk + 1)], ll = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1
                            const mx = -(B[1] - A[1]) / ll * dsides[li], mz = (B[0] - A[0]) / ll * dsides[li]
                            const gx = T[0] + mx * OFF, gz = T[1] + mz * OFF
                            let diff = Math.atan2(gz - v.position.z, gx - v.position.x) - Math.atan2(v.forward.z, v.forward.x)
                            while(diff > Math.PI) diff -= 2 * Math.PI; while(diff < - Math.PI) diff += 2 * Math.PI
                            tas.input = { throttle: 1, steer: Math.max(-1, Math.min(1, - diff * 2)), boost: false, brake: false, susp: null }
                            tas.step(); if(f > 5) minv = Math.min(minv, v.speed)
                            if(ONLY && OFF < 1 && f % 3 === 0) trace.push(`${f}:(${v.position.x.toFixed(1)},${v.position.z.toFixed(1)}) v${v.speed.toFixed(0)} k${k}`)
                        }
                        res.push([ v.speed, minv ])
                    }
                    const loss = res[0][0] - res[1][0]
                    n++; sum += loss; if(res[1][1] < res[0][1] - 5) { bad++; badList.push(`(${x0.toFixed(0)},${z0.toFixed(0)})${dir > 0 ? '+' : '-'} libre ${res[0][0].toFixed(0)} contre ${res[1][0].toFixed(0)} min ${res[1][1].toFixed(0)}`) }
                }
                // choc de face
                {
                    const nx = -(z1 - z0) / l * dsides[li], nz = (x1 - x0) / l * dsides[li]
                    if(!onRoad(x0 + nx * 5, z0 + nz * 5)) continue
                    v.moveTo({ x: x0 + nx * 4, y: 1.2, z: z0 + nz * 4 }, Math.atan2(nz, -nx))
                    tas.step(1); body.setLinvel({ x: -nx * 30, y: 0, z: -nz * 30 }, true); body.setAngvel({ x: 0, y: 0, z: 0 }, true)
                    for(let f = 0; f < 30; f++) { tas.input = { throttle: 1, steer: 0, boost: true, brake: false, susp: null }; tas.step() }
                    hits++
                    if((v.position.x - x0) * nx + (v.position.z - z0) * nz < 0) through++
                }
            }
        })
        out.push(`${mode} : ${n} glissades, perte moyenne due au mur ${(sum / n).toFixed(1)} m/s, chutes de plus de 5 m/s ${bad} ; chocs de face ${hits}, traversées ${through}\n  ` + badList.join('  ') + '\n' + trace.join(' '))
    }
    return out.join('\n')
}, { lines, dense, MODES, ONLY: process.env.ONLY ? process.env.ONLY.split(',').map(Number) : null }))
await close()
