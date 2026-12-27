// Expedition Guild: the arrows of 雷弦 as they are seen and heard
//
// The Project Maintainer (2026-12-27) wanted the shot to look like that of
// Celestisynth's Rainfall Serenity, a line of light, and to sound like a real
// compound bow. Nothing here changes what an arrow does:
// - server_scripts/eg_thunder_guns.js tells everybody near that an arrow left this
//   bow (egsf_thunder_arrow: its entity id, whether it was a full draw, from where)
// - behind the arrow a violet line with a white core, and lightning that jumps along
//   it; a full draw is wider, leaves rings and stays longer. The violet covers what
//   is behind it (RenderType.debugQuads), only the core is added to it: added
//   violet turns grey over grass and white against the sky
// - at the bow a ring and a flare, where it stops a burst
// - the sounds are ours (scripts/art/thunder_sounds.py). Vanilla's own twang at the
//   same place is left out (PlaySoundEvent, setSound(null)), or one would hear both
// - drawing the bow and reaching the full draw are heard as well
//
// Sources: RenderType.lightning and debugQuads (1.20.1, colours only), strips and vertices as in eg_prowler_turret.js;
// tdStrip and FL_* are shared, client scripts have one scope. PlaySoundEvent
// getName, setSound (forge 47.4.10, javap). ClientLevel#playLocalSound (1.20.1).

const TW_MC = Java.loadClass('net.minecraft.client.Minecraft')
const TW_BOX = Java.loadClass('net.minecraft.world.phys.AABB')
const TW_STAGE = Java.loadClass('net.minecraftforge.client.event.RenderLevelStageEvent$Stage').AFTER_PARTICLES
const TW_EARLY = Java.loadClass('net.minecraftforge.client.event.RenderLevelStageEvent$Stage').AFTER_SKY
const TW_TYPES = Java.loadClass('net.minecraft.client.renderer.RenderType')
const TW_SOURCE = Java.loadClass('net.minecraft.sounds.SoundSource')
const TW_DUST = Java.loadClass('net.minecraft.core.particles.DustColorTransitionOptions')
const TW_COLOUR = Java.loadClass('org.joml.Vector3f')
const TW_SPARK = new TW_DUST(new TW_COLOUR(0.95, 0.85, 1), new TW_COLOUR(0.45, 0.16, 0.95), 1.0)
const TW_VIOLET = [0.48, 0.12, 0.98]
const TW_WHITE = [0.96, 0.9, 1]
const TW_LOOK = {                   // ticks a piece of the line stays, half its width in blocks, how far the lightning jumps
  half: { stay: 6, wide: 0.06, jump: 0.16 },
  full: { stay: 13, wide: 0.13, jump: 0.42 }
}
const TW_RINGS = 9                  // blocks between two rings of a full draw
const TW_MOST = 100                 // ticks an arrow is followed
const TW_PI = 3.14159265

let twArrows = []                   // { id, look, full, points: [{ p, at }], born, done, rings, last }
let twRings = []                    // { p, u, v, born, life, from, to, bright }
let twClock = 0
let twDrawn = 0                     // ticks one's own bow has been drawn
let twOff = false

function twTry(run) {
  if (twOff) return
  try {
    run()
  } catch (e) {
    twOff = true
    console.error('[eg_thunder_arrow] off: ' + e)
  }
}

function twSound(name, p, loud, pitch) {
  TW_MC.getInstance().level.playLocalSound(p[0], p[1], p[2], FL_EVENT.createVariableRangeEvent(new FL_RL('egsf', 'thunder_bow.' + name)), TW_SOURCE.PLAYERS, loud, pitch, false)
}

// Two directions square to d and to each other.
function twAcross(d) {
  const flat = Math.sqrt(d[0] * d[0] + d[2] * d[2])
  const u = flat > 0.001 ? [-d[2] / flat, 0, d[0] / flat] : [1, 0, 0]
  return { u: u, v: [d[1] * u[2], d[2] * u[0] - d[0] * u[2], -d[1] * u[0]] }
}

function twUnit(a, b) {
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]]
  const long = Math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
  return long < 0.0001 ? [0, 0, 1] : [d[0] / long, d[1] / long, d[2] / long]
}

function twRing(p, d, life, from, to, bright, star) {
  const across = twAcross(d)
  twRings.push({ p: p, u: across.u, v: across.v, born: twClock, life: life, from: from, to: to, bright: bright, star: star })
}

// ---- news
function twShot(data) {
  const full = data.getBoolean('full')
  const p = [data.getDouble('x'), data.getDouble('y'), data.getDouble('z')]
  const d = [data.getDouble('dx'), data.getDouble('dy'), data.getDouble('dz')]
  const front = [p[0] + d[0], p[1] + d[1], p[2] + d[2]]
  twSound(full ? 'full' : 'shoot', p, full ? 1.0 : 0.8, 0.97 + 0.06 * Math.random())
  // Whoever shoots looks through the ring: further away and without the flare.
  const mc = TW_MC.getInstance()
  const mine = mc.options.getCameraType().isFirstPerson() && Math.abs(mc.player.getX() - p[0]) + Math.abs(mc.player.getEyeY() - p[1]) + Math.abs(mc.player.getZ() - p[2]) < 1.5
  const far = n => [p[0] + d[0] * n, p[1] + d[1] * n, p[2] + d[2] * n]
  if (mine) twRing(far(3.2), d, 6, 0.3, full ? 1.1 : 0.6, 0.8, false)
  else twRing(front, d, full ? 7 : 5, 0.15, full ? 1.1 : 0.6, full ? 1 : 0.6, true)
  if (full) twRing(far(mine ? 5.5 : 2.4), d, 9, 0.2, 0.9, 0.8, false)
  twArrows.push({ id: data.getInt('id'), look: full ? TW_LOOK.full : TW_LOOK.half, full: full, points: [{ p: mine ? far(1.6) : front, at: twClock }], born: twClock, done: false, rings: 0, last: mine ? far(1.6) : front })
}

NetworkEvents.dataReceived('egsf_thunder_arrow', event => twTry(() => twShot(event.data)))

// ---- time
function twBurst(one) {
  const p = one.last
  const level = TW_MC.getInstance().level
  const n = one.full ? 26 : 8
  const before = one.points.length > 1 ? one.points[one.points.length - 2].p : p
  level.spawnParticles('minecraft:electric_spark', true, p[0], p[1], p[2], 0.15, 0.15, 0.15, n, one.full ? 0.5 : 0.25)
  level.spawnParticles(TW_SPARK, true, p[0], p[1], p[2], 0.25, 0.25, 0.25, n, 0.1)
  twRing(p, twUnit(before, p), one.full ? 9 : 5, 0.1, one.full ? 1.7 : 0.7, 1, true)
  if (one.full) twSound('hit', p, 0.8, 0.95 + 0.1 * Math.random())
}

// Only the light is to be seen while it flies: Minecraft does not draw an entity
// whose box has no size (Entity#shouldRenderAtSqrDistance). The arrow gets a new one
// whenever it moves, so this is done in every frame, before entities are drawn;
// setPos gives it back once the arrow sticks.
function twHide(one) {
  const arrow = TW_MC.getInstance().level.getEntity(one.id)
  if (!arrow) return
  if (arrow.isCritArrow()) arrow.setCritArrow(false)      // here only: no vanilla sparks along the way. The damage is the server's
  arrow.setBoundingBox(new TW_BOX(arrow.getX(), arrow.getY(), arrow.getZ(), arrow.getX(), arrow.getY(), arrow.getZ()))
}

function twStop(one) {
  const arrow = TW_MC.getInstance().level.getEntity(one.id)
  if (arrow) arrow.setPos(arrow.getX(), arrow.getY(), arrow.getZ())
  one.done = true
  twBurst(one)
}

function twTurnsBack(one, p) {
  const n = one.points.length
  if (n < 2) return false
  const a = twUnit(one.points[n - 2].p, one.last)
  const b = twUnit(one.last, p)
  return a[0] * b[0] + a[1] * b[1] + a[2] * b[2] < 0.3
}

function twFollow(one) {
  const arrow = TW_MC.getInstance().level.getEntity(one.id)
  if (!arrow) {                     // it has not arrived here yet, or it has hit something
    if (one.points.length > 1 || twClock - one.born > 10) twStop(one)
    return
  }
  const p = [arrow.getX(), arrow.getY(), arrow.getZ()]
  const gone = Math.abs(p[0] - one.last[0]) + Math.abs(p[1] - one.last[1]) + Math.abs(p[2] - one.last[2])
  if (gone < 0.02 && twClock - one.born > 2) return twStop(one)      // it sticks in something
  if (gone < 0.02) return
  if (twTurnsBack(one, p)) return twStop(one)      // it bounced off something: the line ends there
  if (one.full && one.rings < 7) {
    one.rings++
    if (one.rings % Math.round(TW_RINGS / 3) === 1) twRing(p, twUnit(one.last, p), 9, 0.1, 0.8, 0.7, false)
  }
  one.points.push({ p: p, at: twClock })
  one.last = p
  if (twClock - one.born > TW_MOST) twStop(one)
}

function twHolds(player) { return tbaIsThunderBow(player.getMainHandItem()) || tbaIsThunderBow(player.getOffhandItem()) }

function twDraw() {
  const player = TW_MC.getInstance().player
  const drawing = player.isUsingItem() && tbaIsThunderBow(player.getUseItem())
  if (!drawing) {
    twDrawn = 0
    return
  }
  twDrawn++
  const p = [player.getX(), player.getEyeY(), player.getZ()]
  if (twDrawn === 2) twSound('draw', p, 0.5, 1)
  if (twDrawn === 20) twSound('ready', p, 0.45, 1)
}

function twTick() {
  const mc = TW_MC.getInstance()
  if (!mc.level || !mc.player) {
    twArrows = []
    twRings = []
    return
  }
  if (mc.isPaused()) return
  twClock++
  twDraw()
  twArrows.forEach(one => { if (!one.done) twFollow(one) })
  twArrows = twArrows.filter(one => !one.done || twClock - one.points[one.points.length - 1].at < one.look.stay)
  twRings = twRings.filter(ring => twClock - ring.born < ring.life)
}

ClientEvents.tick(event => twTry(() => twTick()))

// ---- light
// Always the same for the same place and moment, so that it does not shimmer with the frame rate.
function twChance(n) {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453
  return s - Math.floor(s)
}

// Right in front of the eye a line would cover the screen.
function twNear(at, p) { return Math.abs(p[0] - at.x) + Math.abs(p[1] - at.y) + Math.abs(p[2] - at.z) < 1.4 }

// The two ends of a piece fade by their age.
function twPiece(at, veil, late, one, i, a, b, now) {
  const look = one.look
  const fa = Math.max(0, 1 - (now - one.points[i].at) / look.stay)
  const fb = Math.max(0, 1 - (now - one.points[i + 1].at) / look.stay)
  if (fb <= 0 || twNear(at, a) || twNear(at, b)) return
  tdStrip(at, veil, a, b, look.wide * 2.2 * fa, look.wide * 2.2 * fb, TW_VIOLET, 0.28 * fa, 0.28 * fb, 1)
  tdStrip(at, veil, a, b, look.wide * fa, look.wide * fb, TW_VIOLET, 0.75 * fa, 0.75 * fb, 0.998)
  late.push([a, b, look.wide * 0.35 * fa, look.wide * 0.35 * fb, fa, fb, 0.996])
  twJump(at, veil, late, one, i, a, b, fb, now)
}

// Lightning along a piece, a new line every other tick.
function twJump(at, veil, late, one, i, a, b, f, now) {
  const across = twAcross(twUnit(a, b))
  const seed = one.id * 13 + i * 71 + Math.floor(now / 2) * 17
  const steps = one.full ? 5 : 3
  let from = a
  for (let k = 1; k <= steps; k++) {
    let s = k / steps
    let r = k === steps ? 0 : one.look.jump * (0.35 + 0.65 * f)
    let x = (twChance(seed + k) - 0.5) * 2 * r
    let y = (twChance(seed + k + 40) - 0.5) * 2 * r
    let to = [0, 1, 2].map(n => a[n] + (b[n] - a[n]) * s + across.u[n] * x + across.v[n] * y)
    tdStrip(at, veil, from, to, 0.05 * f + 0.012, 0.05 * f + 0.012, TW_VIOLET, 0.8 * f, 0.8 * f, 0.997)
    late.push([from, to, 0.016 * f + 0.004, 0.016 * f + 0.004, 0.85 * f, 0.85 * f, 0.995])
    from = to
  }
}

function twDrawArrow(at, veil, late, one, now, partial) {
  const n = one.points.length
  for (let i = 0; i < n - 1; i++) {
    let b = one.points[i + 1].p
    if (i === n - 2 && !one.done) {                    // the last piece grows with the arrow between two ticks
      let a = one.points[i].p
      b = [0, 1, 2].map(k => a[k] + (b[k] - a[k]) * partial)
    }
    twPiece(at, veil, late, one, i, one.points[i].p, b, now)
    if (i === n - 2 && !one.done) twStar(at, veil, late, b, one.full ? 0.5 : 0.28, 1)
  }
}

// A star of light, flat to the camera.
function twStar(at, veil, late, p, size, f) {
  const d = twUnit([at.x, at.y, at.z], p)
  const across = twAcross(d)
  const tip = (a, b) => [0, 1, 2].map(n => p[n] + across.u[n] * a + across.v[n] * b)
  ;[[size, 0], [-size, 0], [0, size * 1.5], [0, -size * 1.5]].forEach(e => {
    tdStrip(at, veil, p, tip(e[0], e[1]), size * 0.14, 0, TW_VIOLET, 0.8 * f, 0, 0.99)
    late.push([p, tip(e[0] * 0.7, e[1] * 0.7), size * 0.05, 0, f, 0, 0.985])
  })
}

// A ring of short jagged pieces.
function twDrawRing(at, veil, late, ring, now) {
  const t = (now - ring.born) / ring.life
  if (t < 0 || t >= 1) return
  const r = ring.from + (ring.to - ring.from) * (1 - (1 - t) * (1 - t))
  const f = (1 - t) * ring.bright
  const seed = ring.born * 3 + Math.floor(now / 2) * 29
  const spot = k => {
    const a = k % 14 * 2 * TW_PI / 14
    const wide = r * (0.86 + 0.28 * twChance(seed + k % 14))
    return [0, 1, 2].map(n => ring.p[n] + ring.u[n] * Math.cos(a) * wide + ring.v[n] * Math.sin(a) * wide)
  }
  for (let k = 0; k < 14; k++) {
    let a = spot(k)
    let b = spot(k + 1)
    tdStrip(at, veil, a, b, 0.06 * r * f + 0.01, 0.06 * r * f + 0.01, TW_VIOLET, 0.75 * f, 0.75 * f, 1)
    late.push([a, b, 0.014 * r * f + 0.003, 0.014 * r * f + 0.003, 0.95 * f, 0.95 * f, 0.997])
  }
  if (ring.star && t < 0.45) twStar(at, veil, late, ring.p, ring.to * 0.6, (1 - t / 0.45) * ring.bright)
}

function twLight(event) {
  if (twArrows.length + twRings.length === 0) return
  const mc = TW_MC.getInstance()
  if (!mc.level) return
  const partial = event.getPartialTick()
  const eye = event.getCamera().getPosition()
  const at = { pose: event.getPoseStack(), x: eye.x(), y: eye.y(), z: eye.z() }
  const buffers = mc.renderBuffers().bufferSource()
  const now = twClock + partial
  // One after the other: both are shared buffers, and asking for the second ends the first.
  const late = []
  const veil = buffers.getBuffer(TW_TYPES.debugQuads())
  twArrows.forEach(one => twDrawArrow(at, veil, late, one, now, partial))
  twRings.forEach(ring => twDrawRing(at, veil, late, ring, now))
  buffers.endBatch(TW_TYPES.debugQuads())
  const light = buffers.getBuffer(TW_TYPES.lightning())
  late.forEach(s => tdStrip(at, light, s[0], s[1], s[2], s[3], TW_WHITE, s[4], s[5], s[6]))
  buffers.endBatch(TW_TYPES.lightning())
}

global.EG_THUNDER_LIGHT = event => {
  if (TW_STAGE.equals(event.getStage())) twTry(() => twLight(event))
  else if (twArrows.length > 0 && TW_EARLY.equals(event.getStage())) twTry(() => twArrows.forEach(one => { if (!one.done) twHide(one) }))
}

// ---- vanilla's twang
function twQuiet(event) {
  if (String(event.getName()) !== 'entity.arrow.shoot' || !event.getSound()) return
  const level = TW_MC.getInstance().level
  if (!level) return
  const x = event.getSound().getX()
  const y = event.getSound().getY()
  const z = event.getSound().getZ()
  const near = level.getPlayers().some(player => Math.abs(player.getX() - x) + Math.abs(player.getY() - y) + Math.abs(player.getZ() - z) < 1.5 && twHolds(player))
  if (near) event.setSound(null)
}

global.EG_THUNDER_SOUND = event => twTry(() => twQuiet(event))
