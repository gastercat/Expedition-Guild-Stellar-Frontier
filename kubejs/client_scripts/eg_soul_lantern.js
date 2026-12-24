// Expedition Guild: the souls of 守靈燈, as they are seen
//
// Only for the eye: startup_scripts/eg_soul_lantern.js has the rules, the server
// sends egsf_lantern: how many circle whom (souls), that one took a hit for
// somebody (guard), that they were let go and at what (release).
// Pictures (rena, .claude/art-briefs/arcanist_relics): textures/effect/
// soul_wisp.png, 8 steps of 32x32, head up and tail down; soul_burst.png, 6
// steps of 48x48, once. For the cat (.claude/art-briefs/cat_lantern) cat_wisp.png
// and cat_burst.png of the same sizes, and cat_big.png, 8 steps of 64x64: the big
// one the server moves about (cat, catgone). Cats stay upright.
// global.EG_LANTERN_POP says how far the head of a cat lantern is up, 0 to 1.
//
// Drawn like eg_vanguard_forms_slash.js: own vertices in view space, one call for
// each. A soul is flat to the screen and turned so that its tail is behind it.
// RenderType.entityTranslucentEmissive: Minecraft 1.20.1, bright in the dark and
// see-through where the picture is.

const SU_MC = Java.loadClass('net.minecraft.client.Minecraft')
const SU_TYPES = Java.loadClass('net.minecraft.client.renderer.RenderType')
const SU_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const SU_STAGE = Java.loadClass('net.minecraftforge.client.event.RenderLevelStageEvent$Stage').AFTER_PARTICLES
const SU_ROUND = 1.25               // blocks from the holder
const SU_TURN = 0.055               // radians a tick
const SU_SIZE = 0.46
const SU_BURST = 1.1
const SU_BURST_STEP = 1.6           // ticks a picture
const SU_GUARD = 5                  // ticks a soul needs to whom it guards
let suClock = 0
const suHolders = {}                // entity id -> { souls, shown: [0..1 for each] }
let suFlying = []                   // { from, to: entity id, last, born, ticks, bend }
let suBursts = []                   // { x, y, z, born }
let suLayers = null                 // { wisp: [soul, cat], burst: [soul, cat], big }
const suBig = {}                    // key -> { x, y, z, to: [x, y, z], born, gone, heard }
const suPopped = {}                 // entity id -> when its head went up
const SU_POP = 12
const SU_BIG = 1.7
let suOff = false

function suTry(run) {
  if (suOff) return
  try {
    run()
  } catch (e) {
    suOff = true
    console.error('[eg_soul_lantern] off: ' + e)
  }
}

function suEntity(id) {
  return SU_MC.getInstance().level.getEntity(id)
}

function suMiddle(entity, partial) {
  const at = entity.getPosition(partial)
  return [at.x(), at.y() + entity.getBbHeight() * 0.6, at.z()]
}

// Where soul i of n is, and a moment later: that way it looks.
function suOrbit(entity, i, now, partial) {
  const at = entity.getPosition(partial)
  const a = now * SU_TURN + i * 1.0471976
  return [at.x() + Math.cos(a) * SU_ROUND, at.y() + entity.getBbHeight() * 0.62 + Math.sin(now * 0.09 + i * 2.1) * 0.22, at.z() + Math.sin(a) * SU_ROUND]
}

// A bow from one point to the other.
function suBow(from, to, bend, t) {
  const k = t * t * (3 - 2 * t)
  const up = Math.sin(t * 3.14159265)
  return [from[0] + (to[0] - from[0]) * k + bend[0] * up, from[1] + (to[1] - from[1]) * k + bend[1] * up, from[2] + (to[2] - from[2]) * k + bend[2] * up]
}

function suView(view, p) {
  const x = p[0] - view.x
  const y = p[1] - view.y
  const z = p[2] - view.z
  const m = view.m
  return [m[0] * x + m[1] * y + m[2] * z, m[3] * x + m[4] * y + m[5] * z, m[6] * x + m[7] * y + m[8] * z]
}

// A picture at p, its top towards (dx, dy) on the screen.
function suQuad(buffer, p, dx, dy, size, top, bottom, light) {
  const x = dx * size
  const y = dy * size
  buffer.vertex(p[0] + x - y, p[1] + y + x, p[2], light, light, light, light, 0, top, 655360, 15728880, 0, 1, 0)
  buffer.vertex(p[0] - x - y, p[1] - y + x, p[2], light, light, light, light, 0, bottom, 655360, 15728880, 0, 1, 0)
  buffer.vertex(p[0] - x + y, p[1] - y - x, p[2], light, light, light, light, 1, bottom, 655360, 15728880, 0, 1, 0)
  buffer.vertex(p[0] + x + y, p[1] + y - x, p[2], light, light, light, light, 1, top, 655360, 15728880, 0, 1, 0)
}

function suSoul(buffer, view, p, next, size, i, cat) {
  const a = suView(view, p)
  if (cat) return suQuad(buffer, a, Math.sin(view.now * 0.12 + i) * 0.17, 0.985, size * 1.15, (Math.floor(view.now / 2) + i * 3) % 8 / 8, ((Math.floor(view.now / 2) + i * 3) % 8 + 1) / 8, 1)
  const b = suView(view, next)
  let dx = b[0] - a[0]
  let dy = b[1] - a[1] + 0.02                  // upright rather than flat
  const long = Math.sqrt(dx * dx + dy * dy)
  if (long < 0.0001) { dx = 0; dy = 1 } else { dx /= long; dy /= long }
  const step = (Math.floor(view.now / 2) + i * 3) % 8
  suQuad(buffer, a, dx, dy, size, step / 8, (step + 1) / 8, 1)
}

// kind: 0 souls, 1 cats: each has its own picture, so its own round.
function suDrawHolder(buffer, view, id, partial, own, kind) {
  const holder = suHolders[id]
  const entity = suEntity(holder.around >= 0 && suEntity(holder.around) ? holder.around : id)
  if (!entity) return
  const fast = holder.around >= 0 ? 3 : 1
  for (let i = 0; i < 6; i++) {
    if (holder.shown[i] < 0.03 || (holder.cat || i === holder.odd ? 1 : 0) !== kind) continue
    suSoul(buffer, view, suOrbit(entity, i, view.now * fast, partial), suOrbit(entity, i, view.now * fast + 1, partial), SU_SIZE * holder.shown[i] * (own && fast === 1 ? 0.38 : 0.58), i, kind === 1)
  }
}

function suDrawFlying(buffer, view, one, partial, kind) {
  if (one.kind !== kind) return
  const entity = suEntity(one.to)
  if (entity) one.last = suMiddle(entity, partial)
  const t = (view.now - one.born) / one.ticks
  if (t < 0 || t > 1) return
  suSoul(buffer, view, suBow(one.from, one.last, one.bend, t), suBow(one.from, one.last, one.bend, Math.min(1, t + 0.08)), SU_SIZE * 0.8, 0, kind === 1)
}

function suDrawBurst(buffer, view, burst, kind) {
  const step = Math.floor((view.now - burst.born) / SU_BURST_STEP)
  if (burst.kind !== kind || step < 0 || step > 5) return
  const p = suView(view, [burst.x, burst.y, burst.z])
  p[2] += 0.4
  suQuad(buffer, p, 0, 1, SU_BURST / 2 * (burst.size || 1), step / 6, (step + 1) / 6, 1)
}

function suDrawBig(buffer, view, cat, partial) {
  const up = Math.min(1, (view.now - cat.born) / 6)
  const step = Math.floor(view.now / 3) % 8
  const k = cat.step
  const p = suView(view, [cat.was[0] + (k[0] - cat.was[0]) * partial, cat.was[1] + (k[1] - cat.was[1]) * partial + 0.12 * Math.sin(view.now * 0.13), cat.was[2] + (k[2] - cat.was[2]) * partial])
  suQuad(buffer, p, Math.sin(view.now * 0.08) * 0.1, 0.995, SU_BIG / 2 * up, step / 8, (step + 1) / 8, 1)
}

function suPrepare() {
  const layer = name => SU_TYPES.entityTranslucentEmissive(new SU_RL(`egsf:textures/effect/${name}.png`))
  suLayers = { wisp: [layer('soul_wisp'), layer('cat_wisp')], burst: [layer('soul_burst'), layer('cat_burst')], big: layer('cat_big') }
}

function suDraw(event) {
  const mc = SU_MC.getInstance()
  if (!mc.level || !mc.player) return
  const ids = Object.keys(suHolders)
  const cats = Object.keys(suBig)
  if (ids.length + suFlying.length + suBursts.length + cats.length === 0) return
  if (!suLayers) suPrepare()
  const partial = event.getPartialTick()
  const eye = event.getCamera().getPosition()
  const pose = event.getPoseStack().last().pose()
  const view = { x: eye.x(), y: eye.y(), z: eye.z(), now: suClock + partial,
    m: [pose.m00(), pose.m10(), pose.m20(), pose.m01(), pose.m11(), pose.m21(), pose.m02(), pose.m12(), pose.m22()] }
  const first = mc.options.getCameraType().isFirstPerson()
  const buffers = mc.renderBuffers().bufferSource()
  for (let kind = 0; kind < 2; kind++) {
    let wisps = buffers.getBuffer(suLayers.wisp[kind])
    ids.forEach(id => suDrawHolder(wisps, view, Number(id), partial, first && Number(id) === mc.player.getId(), kind))
    suFlying.forEach(one => suDrawFlying(wisps, view, one, partial, kind))
    buffers.endBatch(suLayers.wisp[kind])
    let bursts = buffers.getBuffer(suLayers.burst[kind])
    suBursts.forEach(burst => suDrawBurst(bursts, view, burst, kind))
    buffers.endBatch(suLayers.burst[kind])
  }
  if (cats.length === 0) return
  const big = buffers.getBuffer(suLayers.big)
  cats.forEach(key => suDrawBig(big, view, suBig[key], partial))
  buffers.endBatch(suLayers.big)
}

// ---- time
function suTickHolder(id) {
  const holder = suHolders[id]
  const entity = suEntity(Number(id))
  let any = false
  for (let i = 0; i < 6; i++) {
    holder.shown[i] += ((entity && i < holder.souls ? 1 : 0) - holder.shown[i]) * 0.3
    if (holder.shown[i] > 0.03) any = true
  }
  if (holder.around >= 0 && suClock > holder.until) holder.around = -1
  if (!any && holder.souls === 0 || !entity) delete suHolders[id]
}

function suLand(one) {
  if (suClock - one.born < one.ticks) return true
  suBursts.push({ x: one.last[0], y: one.last[1], z: one.last[2], born: suClock, kind: one.kind })
  return false
}

// It glides after the place the server last named.
function suTickBig(key) {
  const cat = suBig[key]
  if (suClock - cat.heard > 20) return delete suBig[key]
  cat.was = cat.step
  cat.step = [0, 1, 2].map(i => cat.was[i] + (cat.to[i] - cat.was[i]) * 0.28)
}

function suTick() {
  suClock++
  Object.keys(suHolders).forEach(id => suTickHolder(id))
  Object.keys(suBig).forEach(key => suTickBig(key))
  suFlying = suFlying.filter(one => suLand(one))
  suBursts = suBursts.filter(burst => suClock - burst.born < 6 * SU_BURST_STEP)
}

// ---- news
function suHolder(id) {
  if (!suHolders[id]) suHolders[id] = { souls: 0, odd: -1, cat: false, around: -1, until: 0, shown: [0, 0, 0, 0, 0, 0] }
  return suHolders[id]
}

// Soul i leaves its holder for the entity `to`.
function suSend(id, i, to, ticks, late) {
  const holder = suEntity(id)
  const target = suEntity(to)
  if (!holder || !target) return
  const from = suOrbit(holder, i, suClock, 1)
  const at = holder.getPosition(1)
  suHolder(id).shown[i] = 0
  suFlying.push({ kind: suHolder(id).cat || suHolder(id).odd === i ? 1 : 0, from: from, to: to, last: suMiddle(target, 1), born: suClock + late, ticks: ticks, bend: [(from[0] - at.x()) * 0.9, 0.5, (from[2] - at.z()) * 0.9] })
}

function suBigHere(key, id, at) {
  if (!suBig[key]) {
    suBig[key] = { born: suClock, was: at, step: at }
    suPopped[id] = suClock
  }
  suBig[key].to = at
  suBig[key].heard = suClock
}

function suBigGone(key) {
  const cat = suBig[key]
  if (!cat) return
  suBursts.push({ x: cat.step[0], y: cat.step[1], z: cat.step[2], born: suClock, kind: 1, size: 1.8 })
  delete suBig[key]
}

// Up at once, a little bounce, and down again.
global.EG_LANTERN_POP = id => {
  const age = suClock - (suPopped[id] === undefined ? -100 : suPopped[id])
  return age >= SU_POP ? 0 : age < 2 ? 0.5 : age < 8 ? 1 : 0.4
}

function suNews(data) {
  const op = String(data.getString('op'))
  const id = data.getInt('id')
  if (op === 'cat') return suBigHere(String(data.getInt('key')), id, [data.getDouble('x'), data.getDouble('y'), data.getDouble('z')])
  if (op === 'catgone') return suBigGone(String(data.getInt('key')))
  if (!suEntity(id)) return
  if (op === 'change') {
    suHolder(id).cat = data.getBoolean('cat')
    suPopped[id] = suClock
    return
  }
  if (op === 'dance') {
    suHolder(id).around = data.getInt('to')
    suHolder(id).until = suClock + 50
    return
  }
  if (op === 'release') {
    String(data.getString('at')).split(',').forEach((to, i) => suSend(id, i, Number(to), global.EG_LANTERN.flight + i * global.EG_LANTERN.apart, 0))
    suHolder(id).souls = 0
    return
  }
  const souls = data.getInt('souls')
  if (op === 'souls' && (souls > 0 || suHolders[id])) {
    suHolder(id).odd = data.getInt('odd')
    suHolder(id).cat = data.getBoolean('cat')
  }
  if (op === 'guard') suSend(id, souls, data.getInt('to'), SU_GUARD, 0)
  if (souls > 0 || suHolders[id]) suHolder(id).souls = souls
}

NetworkEvents.dataReceived('egsf_lantern', event => suTry(() => suNews(event.data)))

ClientEvents.tick(event => { if (event.player && event.player.level) suTry(() => suTick()) })

global.EG_LANTERN_DRAW = event => { if (SU_STAGE.equals(event.getStage())) suTry(() => suDraw(event)) }

// Only on the cat, so nobody reads it who has not found it.
ItemEvents.tooltip(event => {
  event.addAdvanced(global.EG_LANTERN.id, (stack, advanced, text) => {
    if (stack.nbt && stack.nbt.getBoolean('EgCat')) text.add(1, Text.of({ text: '蹲下＋F：換班。牠放出去會慢慢吃，吃飽就走。', color: 'green', italic: false }))
  })
})
