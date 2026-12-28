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
const UA_POINTS = []                // of the star: its middle, then tips, dips and edges
const UA_FACETS = []                // of the star: four numbers of points, round a ridge from [0] to [2]; [1] is the bright side
const UA_STAR_UV = [[64 / 256, 131 / 256], [4 / 256, 142 / 256], [64 / 256, 254 / 256], [124 / 256, 142 / 256]]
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
  buffer.vertex(p[0], p[1], p[2], light, light, light, 1, uv[0], uv[1], 655360, 15728880, 0, 1, 0)
}

function uaSheet(buffer, view, at, corners, u0, v0, u1, v1) {
  const uv = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]
  corners.forEach((p, i) => uaVertex(buffer, uaPoint(view, at, p), uv[i], 1))
}

function uaStar(buffer, view, at, now) {
  const m = view.m
  const k = at.size / 16
  const cos = Math.cos(at.turn + now * UA_TURN) * k
  const sin = Math.sin(at.turn + now * UA_TURN) * k
  const long = (1 + 0.05 * Math.sin(now * 0.09)) * k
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
  uaSheet(buffer, view, uaTurned(at, -now * UA_TURN * 0.6), [[-r, y, r], [r, y, r], [r, y, -r], [-r, y, -r]], 0, 0, 0.5, 0.5)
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
    const r = spark.size * shine * at.size / 16
    uaVertex(buffer, [p[0] - r, p[1] + r, p[2]], [0.5, 0.5], 1)
    uaVertex(buffer, [p[0] - r, p[1] - r, p[2]], [0.5, 0.75], 1)
    uaVertex(buffer, [p[0] + r, p[1] - r, p[2]], [0.75, 0.75], 1)
    uaVertex(buffer, [p[0] + r, p[1] + r, p[2]], [0.75, 0.5], 1)
  })
}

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
  const buffer = buffers.getBuffer(uaLayer)
  uaAltars.forEach(altar => {
    const x = altar.x + 0.5
    const z = altar.z + 0.5
    const far = Math.sqrt((x - view.x) * (x - view.x) + (altar.y + 1 - view.y) * (altar.y + 1 - view.y) + (z - view.z) * (z - view.z))
    const size = Math.min(1, (UA_FAR - far) / 4)
    if (size <= 0.02) return
    const at = { x: x, y: altar.y + 1.2 * (1 - size), z: z, turn: altar.turn, cos: Math.cos(altar.turn), sin: Math.sin(altar.turn), size: size }
    if (suView(view, [x, altar.y + 1.2, z])[2] > 1) return                 // behind one's back
    uaRing(buffer, view, at, now)
    uaPanels(buffer, view, at, now)
    uaStar(buffer, view, at, now)
    uaSparks(buffer, view, at, now)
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
