// Expedition Guild: what floats over the upgrade altar
//
// A cut star that turns and breathes, a gold ring that turns the other way, two
// panels that sway, sparks that come and go. Within UA_NEAR blocks glyphs drift
// to the star, as at the enchanting table. The block's own model is still.
//
// Shapes and picture are those of scripts/art/build_guild_benches.py (idle(),
// float_paint(): textures/effect/upgrade_altar.png, 256 x 256). Lengths are
// sixteenths of a block from the middle of the block, y from its floor.
//
// The show (egsf_altar_scene, server_scripts/eg_upgrade_altar.js): the star
// makes room, the old piece rises, the materials wind into it, at `merge` it
// flashes and is the new one, then all goes back. In ticks from the start. The
// player's camera goes there with bsEnter (eg_repair_bench_scene.js).
//
// No block entity: altars are looked for once a second in the chunk sections
// around the player. A section says at once whether it can hold one
// (LevelChunkSection#maybeHas) and how many (PalettedContainer#count); block by
// block it is only read when that number has changed, which took 14 ms.
// The star is drawn from shared points for the same reason: every call from a
// script costs.
//
// Sources (Minecraft 1.20.1): Level#getChunk(int, int), ChunkAccess#getSectionIndex,
// getSectionsCount, getSection; LevelChunkSection#maybeHas, getStates,
// getBlockState; PalettedContainer#count.
// Vertices in view space, RenderType.entityTranslucentEmissive: eg_soul_lantern.js,
// whose SU_* and suView this uses (client scripts share one scope).
// Items: renderStatic, PoseStack and Axis as in eg_falling_star.js; TaCZ draws a
// gun flat in GUI, so guns use FIXED.
// ClientLevelKJS#spawnParticles with count 0: position, then velocity.

const UA_ID = 'egsf:guild_upgrade_altar'
const UA_PARTICLES = Java.loadClass('net.minecraft.core.particles.ParticleTypes')
const UA_SCAN_TICKS = 20
const UA_CHUNKS = 2                 // this many chunks each way are looked through
const UA_FAR = 30                   // blocks: from here on it is not drawn, and it shrinks a little before
const UA_NEAR = 4
const UA_STAR = { y: 20.2, wide: 3.5, up: 6.8, down: 6, dip: 1.05 }
const UA_RING = { y: 19.6, r: 5.4 }
const UA_TURN = 0.035               // radians a tick: a turn in 9 seconds
const UA_PANEL = { x: 6.2, y: 21.4, z: 1, wide: 1.45, high: 2.4, turn: 0.42 }
const UA_FACING = { north: 0, west: 1.5707963, south: 3.1415927, east: -1.5707963 }
const UA_SPARKS = []
const UA_CORNERS = [[1, 1], [1, -1], [-1, 1], [-1, -1]]
const UA_CROSS = [[1, 0], [0, 1]]
const UA_POINTS = []                // of the star: its middle, then tips, dips and edges
const UA_FACETS = []                // of the star: four numbers of points, round a ridge from [0] to [2]; [1] is the bright side
const UA_STAR_UV = [[64 / 256, 131 / 256], [4 / 256, 142 / 256], [64 / 256, 254 / 256], [124 / 256, 142 / 256]]
const UA_GLOW = [0.75, 0.5, 1, 0.75]
const UA_COLUMN = [0.75, 0.75, 1, 1]
const UA_ITEM = { y: 1.28, size: 0.72, staff: 0.62, middle: 0.62, gift: 0.26, far: 0.62, most: 4 }
const UA_WATCH = { stand: 1.5, face: 1.25, first: { eye: [1.6, 0, 1.68], look: [0, 0, 1.22] }, third: { eye: [2.3, 0.8, 1.95], look: [0, 0, 1.15] }, bars: true }
const uaShows = {}                  // "x y z" -> the show on that altar
let uaTint = [1, 1, 1, 1]           // of the vertices that follow
let uaLayer = null
let uaBlock = null
let uaAltars = []                   // { x, y, z, turn }
let uaRead = {}                     // section -> { count, found }
let uaClock = 0
let uaOff = false

function uaTry(run) {
  if (uaOff) return
  try {
    run()
  } catch (e) {
    uaOff = true
    console.error('[eg_upgrade_altar] off: ' + e)
  }
}

// ---- shapes, made once
function uaPointNumber(p) {
  const i = UA_POINTS.findIndex(q => q[0] === p[0] && q[1] === p[1] && q[2] === p[2])
  return i >= 0 ? i : UA_POINTS.push(p) - 1
}

function uaEdge(sign, i, j) {
  const p = [0, 0, 0]
  p[i] = sign[i] * UA_STAR.dip * 0.86
  p[j] = sign[j] * UA_STAR.dip * 0.86
  return uaPointNumber(p)
}

// One of the eight corners: three ridges from its dip to a tip, each with a
// bright and a deep side.
function uaCorner(sx, sy, sz) {
  const sign = [sx, sy, sz]
  const reach = [UA_STAR.wide, sy > 0 ? UA_STAR.up : UA_STAR.down, UA_STAR.wide]
  const dip = uaPointNumber(sign.map(k => k * UA_STAR.dip * 0.62))
  for (let i = 0; i < 3; i++) {
    let p = [0, 0, 0]
    p[i] = sign[i] * reach[i]
    let tip = uaPointNumber(p)
    let a = uaEdge(sign, i, (i + 1) % 3)
    let b = uaEdge(sign, i, (i + 2) % 3)
    UA_FACETS.push(sx * sy * sz > 0 ? [dip, a, tip, b] : [dip, b, tip, a])
  }
}

function uaPrepare() {
  const ways = [1, -1]
  UA_POINTS.push([0, 0, 0])
  ways.forEach(x => ways.forEach(y => ways.forEach(z => uaCorner(x, y, z))))
  for (let k = 0; k < 9; k++) {
    let a = k * 2.39996
    let r = 2.6 + 3.4 * ((k * 5) % 9) / 9
    UA_SPARKS.push({ x: Math.cos(a) * r, z: Math.sin(a) * r, y: 15 + 11 * ((k * 7) % 9) / 9, size: 0.4 + (k % 3 === 0 ? 0.35 : 0), beat: k * 1.7 })
  }
  uaLayer = SU_TYPES.entityTranslucentEmissive(new SU_RL('egsf:textures/effect/upgrade_altar.png'))
}

// ---- drawing
// A point of the altar, in view space. at: { x, y, z: its middle, cos, sin, size }
function uaPoint(view, at, p) {
  const k = at.size / 16
  return suView(view, [at.x + (p[0] * at.cos + p[2] * at.sin) * k, at.y + p[1] * k, at.z + (p[2] * at.cos - p[0] * at.sin) * k])
}

function uaTurned(at, angle) {
  return { x: at.x, y: at.y, z: at.z, cos: Math.cos(at.turn + angle), sin: Math.sin(at.turn + angle), size: at.size }
}

function uaVertex(buffer, p, uv, light) {
  buffer.vertex(p[0], p[1], p[2], light * uaTint[0], light * uaTint[1], light * uaTint[2], uaTint[3], uv[0], uv[1], 655360, 15728880, 0, 1, 0)
}

function uaSheet(buffer, view, at, corners, u0, v0, u1, v1) {
  const uv = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]
  corners.forEach((p, i) => uaVertex(buffer, uaPoint(view, at, p), uv[i], 1))
}

function uaStar(buffer, view, at, now) {
  const m = view.m
  const k = at.size / 16
  const cos = Math.cos(at.turn + now * UA_TURN) * k * at.star
  const sin = Math.sin(at.turn + now * UA_TURN) * k * at.star
  const long = (1 + 0.05 * Math.sin(now * 0.09)) * k * at.star
  const light = 0.94 + 0.06 * Math.sin(now * 0.09)
  const o = suView(view, [at.x, at.y + (UA_STAR.y + 0.5 * Math.sin(now * 0.06)) * k, at.z])
  // from the star straight into view space
  const ax = m[0] * cos - m[2] * sin
  const ay = m[3] * cos - m[5] * sin
  const az = m[6] * cos - m[8] * sin
  const bx = m[1] * long
  const by = m[4] * long
  const bz = m[7] * long
  const cx = m[0] * sin + m[2] * cos
  const cy = m[3] * sin + m[5] * cos
  const cz = m[6] * sin + m[8] * cos
  const seen = UA_POINTS.map(p => [o[0] + ax * p[0] + bx * p[1] + cx * p[2], o[1] + ay * p[0] + by * p[1] + cy * p[2], o[2] + az * p[0] + bz * p[1] + cz * p[2]])
  UA_FACETS.forEach(f => {
    // the far side is left out, or it shines through the near one
    const a = seen[f[0]]
    if (uaAway(a, seen[f[1]], seen[f[2]], o) && uaAway(a, seen[f[2]], seen[f[3]], o)) return
    for (let i = 0; i < 4; i++) uaVertex(buffer, seen[f[i]], UA_STAR_UV[i], light)
  })
}

// Does this face, outside being where the middle o is not, look away from the eye at 0?
function uaAway(a, b, c, o) {
  const ux = b[0] - a[0]
  const uy = b[1] - a[1]
  const uz = b[2] - a[2]
  const wx = c[0] - a[0]
  const wy = c[1] - a[1]
  const wz = c[2] - a[2]
  const nx = uy * wz - uz * wy
  const ny = uz * wx - ux * wz
  const nz = ux * wy - uy * wx
  return (nx * a[0] + ny * a[1] + nz * a[2]) * (nx * (a[0] - o[0]) + ny * (a[1] - o[1]) + nz * (a[2] - o[2])) >= 0
}

function uaRing(buffer, view, at, now) {
  const y = UA_RING.y + 0.25 * Math.sin(now * 0.06 + 1)
  const r = UA_RING.r
  uaSheet(buffer, view, uaTurned(at, -now * UA_TURN * 0.6 - at.whirl), [[-r, y, r], [r, y, r], [r, y, -r], [-r, y, -r]], 0, 0, 0.5, 0.5)
}

function uaPanels(buffer, view, at, now) {
  [-1, 1].forEach((side, k) => {
    const a = side * UA_PANEL.turn + 0.1 * Math.sin(now * 0.045 + k * 2)
    const y = UA_PANEL.y + 0.4 * Math.sin(now * 0.05 + k * 2.6)
    const dx = Math.cos(a) * UA_PANEL.wide
    const dz = Math.sin(a) * UA_PANEL.wide
    const x = side * UA_PANEL.x
    const corner = (w, h) => [x + w * dx, y + h * UA_PANEL.high, UA_PANEL.z + w * dz]
    // seen from the front, which is to the north: x runs the other way
    uaSheet(buffer, view, at, [corner(1, 1), corner(-1, 1), corner(-1, -1), corner(1, -1)], 0.5 + 0.25 * k, 0, 0.75 + 0.25 * k, 0.5)
  })
}

function uaSparks(buffer, view, at, now) {
  UA_SPARKS.forEach(spark => {
    const shine = Math.max(0, Math.sin(now * 0.07 + spark.beat))
    if (shine < 0.05) return
    const p = uaPoint(view, at, [spark.x, spark.y + 0.6 * Math.sin(now * 0.03 + spark.beat), spark.z])
    uaSpark(buffer, p, spark.size * shine * at.size / 16)
  })
}

// ---- the show
function uaSmooth(t, from, long) {
  const k = Math.max(0, Math.min(1, (t - from) / long))
  return k * k * (3 - 2 * k)
}

// How far everything is, t ticks after the start.
function uaMoment(show, t) {
  const back = uaSmooth(t, show.ticks - 14, 14)
  return {
    t: t, rise: uaSmooth(t, 0, 14), back: back, gather: Math.pow(Math.max(0, Math.min(1, (t - 8) / (show.merge - 8))), 1.6),
    done: t >= show.merge, after: Math.max(0, t - show.merge), flash: t < show.merge ? 0.75 * uaSmooth(t, show.merge - 8, 8) : Math.exp(-(t - show.merge) / 7)
  }
}

function uaStack(kind) {
  return kind[1] ? Item.of(kind[0], kind[1]) : Item.of(kind[0])
}

function uaItem(draw, stack, x, y, z, yaw, size) {
  const gun = String(stack.getId()) === 'tacz:modern_kinetic_gun'
  const staff = dsNameOf(stack)
  draw.pose.pushPose()
  draw.pose.translate(x - draw.eye.x(), y - draw.eye.y(), z - draw.eye.z())
  draw.pose.mulPose(BM_AXIS.YP.rotation(yaw))
  if (gun) draw.pose.mulPose(BM_AXIS.YP.rotationDegrees(90))
  draw.pose.scale(size, size, size)
  if (staff) {                                         // its picture in the bag is flat: the real one, upright, round its middle
    draw.pose.scale(UA_ITEM.staff, UA_ITEM.staff, UA_ITEM.staff)
    draw.pose.translate(0, -UA_ITEM.middle, 0)
    dsStaff(draw, staff, dsPose('altar', 0.3), 0)
    draw.pose.popPose()
    return
  }
  draw.items.renderStatic(stack, gun ? BM_CONTEXT.FIXED : BM_CONTEXT.GUI, 15728880, BM_OVERLAY, draw.pose, draw.buffers, draw.level, 0)
  draw.pose.popPose()
}

// Two turns on the way in, so it faces the player again when it changes.
function uaShowItems(draw, at, show, m) {
  const size = m.rise * (1 - m.back) * (m.done ? 1 + 0.3 * Math.exp(-m.after / 5) : 1 - 0.25 * m.gather)
  const y = at.y + 0.86 + (UA_ITEM.y - 0.86) * m.rise + 0.03 * Math.sin(m.t * 0.12)
  const yaw = show.turn + (m.done ? 0.35 * Math.sin(m.after * 0.09) : 12.566371 * m.gather * m.gather)
  if (size > 0.01) uaItem(draw, m.done ? show.after : show.before, at.x, y, at.z, yaw, size * UA_ITEM.size)
  if (m.done) return
  show.gifts.forEach((gift, i) => {
    const a = i / show.gifts.length * 6.2831853 + m.t * 0.05 + 9 * m.gather * m.gather
    const r = UA_ITEM.far * (1 - m.gather)
    uaItem(draw, gift, at.x + Math.cos(a) * r, at.y + 0.95 + (y - at.y - 0.95) * m.gather + 0.05 * Math.sin(m.t * 0.15 + i * 2), at.z + Math.sin(a) * r, -a, UA_ITEM.gift * uaSmooth(m.t, 3 + i, 9) * (1 - 0.55 * m.gather))
  })
}

// Flat to the screen, at a point of the altar. near: blocks towards the eye.
function uaGlow(buffer, view, at, p, size, colour, alpha, near) {
  if (alpha < 0.02) return
  const c = uaPoint(view, at, p)
  if (near) c[2] += near                               // out of what it stands in
  const r = size / 16
  uaTint = [colour[0], colour[1], colour[2], Math.min(1, alpha)]
  uaVertex(buffer, [c[0] - r, c[1] + r, c[2]], [UA_GLOW[0], UA_GLOW[1]], 1)
  uaVertex(buffer, [c[0] - r, c[1] - r, c[2]], [UA_GLOW[0], UA_GLOW[3]], 1)
  uaVertex(buffer, [c[0] + r, c[1] - r, c[2]], [UA_GLOW[2], UA_GLOW[3]], 1)
  uaVertex(buffer, [c[0] + r, c[1] + r, c[2]], [UA_GLOW[2], UA_GLOW[1]], 1)
  uaTint = [1, 1, 1, 1]
}

function uaShowLight(buffer, view, at, show, m, now) {
  const colour = show.colour
  const burn = m.rise * (1 - m.back)
  const r = 6.6 + 2.5 * m.flash
  const white = colour.map(k => 0.5 + 0.5 * k)
  uaGlow(buffer, view, at, [0, UA_ITEM.y * 16, 0], 10 + 9 * m.flash, colour, 0.35 * burn * m.gather + 0.65 * m.flash)
  uaGlow(buffer, view, at, [0, UA_ITEM.y * 16, 0], 5 * m.flash, white, m.flash)
  if (show.level >= 4) {                               // a second ring, wider, the other way
    uaTint = [colour[0], colour[1], colour[2], burn]
    uaSheet(buffer, view, uaTurned(at, now * 0.05 + 6 * m.gather), [[-r, 17, r], [r, 17, r], [r, 17, -r], [-r, 17, -r]], 0.5, 0.75, 0.75, 1)
    uaTint = [1, 1, 1, 1]
  }
  if (show.level >= 5) uaShowDragon(buffer, view, at, colour, white, m, burn)
  if (m.done && m.after < 16) uaShowSparks(buffer, view, at, white, m.after)
}

// The crystals on the corners burn, and at the merge a column of light goes up.
function uaShowDragon(buffer, view, at, colour, white, m, burn) {
  const fire = burn * Math.max(uaSmooth(m.t, 6, 20), m.flash)
  UA_CORNERS.forEach(corner => uaGlow(buffer, view, at, [corner[0] * 6.45, 13.6, corner[1] * 6.45], 4.4 + 0.6 * Math.sin(m.t * 0.4 + corner[0]), colour, 0.95 * fire, 0.12))
  const beam = m.done ? Math.exp(-m.after / 11) : 0
  if (beam < 0.03) return
  const w = 5 * Math.min(1, 0.4 + m.after / 6) * (0.4 + 0.6 * beam)
  const high = 12 + 62 * Math.min(1, m.after / 5)
  uaTint = [white[0], white[1], white[2], 0.75 * beam]
  UA_CROSS.forEach(way => uaSheet(buffer, view, at, [[-w * way[0], high, -w * way[1]], [w * way[0], high, w * way[1]], [w * way[0], 11.6, w * way[1]], [-w * way[0], 11.6, -w * way[1]]], UA_COLUMN[0], UA_COLUMN[1], UA_COLUMN[2], UA_COLUMN[3]))
  uaTint = [1, 1, 1, 1]
}

function uaShowSparks(buffer, view, at, colour, after) {
  const out = 15 * (1 - Math.exp(-after / 5))
  uaTint = [colour[0], colour[1], colour[2], 1]
  for (let i = 0; i < 14; i++) {
    let up = 1 - 2 * (i + 0.5) / 14
    let flat = Math.sqrt(1 - up * up) * out
    let c = uaPoint(view, at, [Math.cos(i * 2.39996) * flat, UA_ITEM.y * 16 + up * out - 0.02 * after * after, Math.sin(i * 2.39996) * flat])
    uaSpark(buffer, c, 1.3 * (1 - after / 16) / 16)
  }
  uaTint = [1, 1, 1, 1]
}

function uaSpark(buffer, p, r) {
  uaVertex(buffer, [p[0] - r, p[1] + r, p[2]], [0.5, 0.5], 1)
  uaVertex(buffer, [p[0] - r, p[1] - r, p[2]], [0.5, 0.75], 1)
  uaVertex(buffer, [p[0] + r, p[1] - r, p[2]], [0.75, 0.75], 1)
  uaVertex(buffer, [p[0] + r, p[1] + r, p[2]], [0.75, 0.5], 1)
}

function uaShowOf(altar, now) {
  const show = uaShows[`${altar.x} ${altar.y} ${altar.z}`]
  return show && now < show.born + show.ticks ? show : null
}

// gifts: [id, tag, count]. A few of each circle, not all eight bones.
function uaBegin(event) {
  const data = event.data
  const me = event.player
  const show = JSON.parse(String(data.getString('show')))
  const gifts = []
  show.gifts.forEach(gift => { for (let i = 0; i < Math.min(UA_ITEM.most, gift[2]); i++) gifts.push(uaStack(gift)) })
  show.gifts = gifts
  show.before = uaStack(show.before)
  show.after = uaStack(show.after)
  show.born = uaClock
  show.turn = Math.atan2(data.getInt('dx'), data.getInt('dz'))      // what is drawn faces the player's side
  uaShows[`${data.getInt('x')} ${data.getInt('y')} ${data.getInt('z')}`] = show
  if (me && me.getId() === data.getInt('id')) bsEnter(me, UA_WATCH, data, show.ticks - 4)
}

NetworkEvents.dataReceived('egsf_altar_scene', event => uaTry(() => uaBegin(event)))

// ---- all of it
function uaDraw(event) {
  const mc = SU_MC.getInstance()
  if (uaAltars.length === 0 || !mc.level || !mc.player) return
  if (!uaLayer) uaPrepare()
  const eye = event.getCamera().getPosition()
  const pose = event.getPoseStack().last().pose()
  const now = uaClock + event.getPartialTick()
  const view = { x: eye.x(), y: eye.y(), z: eye.z(),
    m: [pose.m00(), pose.m10(), pose.m20(), pose.m01(), pose.m11(), pose.m21(), pose.m02(), pose.m12(), pose.m22()] }
  const buffers = mc.renderBuffers().bufferSource()
  const draw = { pose: event.getPoseStack(), eye: eye, items: mc.getItemRenderer(), buffers: buffers, level: mc.level, light: 15728880 }
  const seen = []
  uaAltars.forEach(altar => {
    const x = altar.x + 0.5
    const z = altar.z + 0.5
    const far = Math.sqrt((x - view.x) * (x - view.x) + (altar.y + 1 - view.y) * (altar.y + 1 - view.y) + (z - view.z) * (z - view.z))
    const size = Math.min(1, (UA_FAR - far) / 4)
    if (size <= 0.02) return
    const at = { x: x, y: altar.y + 1.2 * (1 - size), z: z, turn: altar.turn, cos: Math.cos(altar.turn), sin: Math.sin(altar.turn), size: size, star: 1, whirl: 0 }
    if (suView(view, [x, altar.y + 1.2, z])[2] > 1) return                 // behind one's back
    const show = uaShowOf(altar, now)
    const m = show ? uaMoment(show, now - show.born) : null
    if (m) {
      at.star = Math.max(0, 1 - 1.4 * m.rise + 1.4 * m.back)
      at.whirl = 4.2831853 * m.gather + 2 * (1 - Math.exp(-m.after / 8))
      uaShowItems(draw, at, show, m)
    }
    seen.push([at, show, m])
  })
  buffers.endBatch()                                                     // the solid things first
  const buffer = buffers.getBuffer(uaLayer)
  seen.forEach(one => {
    uaRing(buffer, view, one[0], now)
    uaPanels(buffer, view, one[0], now)
    if (one[0].star > 0.02) uaStar(buffer, view, one[0], now)
    uaSparks(buffer, view, one[0], now)
    if (one[2]) uaShowLight(buffer, view, one[0], one[1], one[2], now)
  })
  buffers.endBatch(uaLayer)
}

// ---- which altars there are
function uaReadSection(section, x0, y0, z0, found) {
  for (let y = 0; y < 16; y++) {
    for (let z = 0; z < 16; z++) {
      for (let x = 0; x < 16; x++) {
        let state = section.getBlockState(x, y, z)
        if (uaBlock.equals(state.getBlock())) found.push(uaFound(state, x0 + x, y0 + y, z0 + z))
      }
    }
  }
}

function uaFound(state, x, y, z) {
  const facing = /facing=(\w+)/.exec(String(state))
  return { x: x, y: y, z: z, turn: facing ? UA_FACING[facing[1]] : 0 }
}

function uaCount(section) {
  let count = 0
  if (section.hasOnlyAir() || !section.maybeHas(state => uaBlock.equals(state.getBlock()))) return 0
  section.getStates().count((state, n) => { if (uaBlock.equals(state.getBlock())) count += n })
  return count
}

function uaScan(player, level) {
  const read = {}
  const all = []
  const cx = Math.floor(player.x / 16)
  const cz = Math.floor(player.z / 16)
  for (let dx = -UA_CHUNKS; dx <= UA_CHUNKS; dx++) {
    for (let dz = -UA_CHUNKS; dz <= UA_CHUNKS; dz++) {
      let chunk = level.getChunk(cx + dx, cz + dz)
      let middle = chunk.getSectionIndex(Math.floor(player.y))
      for (let i = Math.max(0, middle - 2); i <= Math.min(chunk.getSectionsCount() - 1, middle + 2); i++) {
        let count = uaCount(chunk.getSection(i))
        if (count === 0) continue
        let key = `${level.dimension} ${cx + dx} ${i} ${cz + dz}`
        let old = uaRead[key]
        let here = old && old.count === count && old.found.every(a => uaIsAltar(level, a)) ? old : { count: count, found: [] }
        if (here !== old) uaReadSection(chunk.getSection(i), (cx + dx) * 16, chunk.getSectionYFromSectionIndex(i) * 16, (cz + dz) * 16, here.found)
        read[key] = here
        here.found.forEach(a => all.push(a))
      }
    }
  }
  uaRead = read
  return all
}

// Still there, and turned the same way?
function uaIsAltar(level, a) {
  const state = level.getBlock(a.x, a.y, a.z).blockState
  return uaBlock.equals(state.getBlock()) && uaFound(state, a.x, a.y, a.z).turn === a.turn
}

function uaGlyphs(player, level) {
  uaAltars.forEach(altar => {
    if (Math.abs(player.x - altar.x - 0.5) > UA_NEAR || Math.abs(player.y - altar.y) > 3 || Math.abs(player.z - altar.z - 0.5) > UA_NEAR) return
    const off = size => (Math.random() - 0.5) * size
    level.spawnParticles(UA_PARTICLES.ENCHANT, false, altar.x + 0.5, altar.y + 1.2, altar.z + 0.5, off(2.4), off(1), off(2.4), 0, 1)
  })
}

ClientEvents.tick(event => uaTry(() => {
  const player = event.player
  const level = player ? player.level : null
  if (!level) return
  uaClock++
  if (!uaBlock) uaBlock = Block.getBlock(UA_ID)
  if (uaClock % UA_SCAN_TICKS === 0) uaAltars = uaScan(player, level)
  if (uaClock % 4 === 0) uaGlyphs(player, level)
}))

global.EG_ALTAR_DRAW = event => { if (SU_STAGE.equals(event.getStage())) uaTry(() => uaDraw(event)) }
