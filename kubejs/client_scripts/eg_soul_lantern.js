// Expedition Guild: the souls of 守靈燈, as they are seen
//
// Only for the eye: startup_scripts/eg_soul_lantern.js has the rules, the server
// sends egsf_lantern: how many circle whom (souls), that one took a hit for
// somebody (guard), that they were let go and at what (release).
// Pictures (rena, .claude/art-briefs/arcanist_relics): textures/effect/
// soul_wisp.png, 8 steps of 32x32, head up and tail down; soul_burst.png, 6
// steps of 48x48, once.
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
let suWisp = null
let suBurst = null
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

function suSoul(buffer, view, p, next, size, i) {
  const a = suView(view, p)
  const b = suView(view, next)
  let dx = b[0] - a[0]
  let dy = b[1] - a[1] + 0.02                  // upright rather than flat
  const long = Math.sqrt(dx * dx + dy * dy)
  if (long < 0.0001) { dx = 0; dy = 1 } else { dx /= long; dy /= long }
  const step = (Math.floor(view.now / 2) + i * 3) % 8
  suQuad(buffer, a, dx, dy, size, step / 8, (step + 1) / 8, 1)
}

function suDrawHolder(buffer, view, id, partial, own) {
  const entity = suEntity(id)
  if (!entity) return
  const shown = suHolders[id].shown
  for (let i = 0; i < shown.length; i++) {
    if (shown[i] < 0.03) continue
    suSoul(buffer, view, suOrbit(entity, i, view.now, partial), suOrbit(entity, i, view.now + 1, partial), SU_SIZE * shown[i] * (own ? 0.38 : 0.58), i)
  }
}

function suDrawFlying(buffer, view, one, partial) {
  const entity = suEntity(one.to)
  if (entity) one.last = suMiddle(entity, partial)
  const t = (view.now - one.born) / one.ticks
  if (t < 0 || t > 1) return
  suSoul(buffer, view, suBow(one.from, one.last, one.bend, t), suBow(one.from, one.last, one.bend, Math.min(1, t + 0.08)), SU_SIZE * 0.8, 0)
}

function suDrawBurst(buffer, view, burst) {
  const step = Math.floor((view.now - burst.born) / SU_BURST_STEP)
  if (step < 0 || step > 5) return
  const p = suView(view, [burst.x, burst.y, burst.z])
  p[2] += 0.4
  suQuad(buffer, p, 0, 1, SU_BURST / 2, step / 6, (step + 1) / 6, 1)
}

function suDraw(event) {
  const mc = SU_MC.getInstance()
  if (!mc.level || !mc.player) return
  const ids = Object.keys(suHolders)
  if (ids.length + suFlying.length + suBursts.length === 0) return
  if (!suWisp) {
    suWisp = SU_TYPES.entityTranslucentEmissive(new SU_RL('egsf:textures/effect/soul_wisp.png'))
    suBurst = SU_TYPES.entityTranslucentEmissive(new SU_RL('egsf:textures/effect/soul_burst.png'))
  }
  const partial = event.getPartialTick()
  const eye = event.getCamera().getPosition()
  const pose = event.getPoseStack().last().pose()
  const view = { x: eye.x(), y: eye.y(), z: eye.z(), now: suClock + partial,
    m: [pose.m00(), pose.m10(), pose.m20(), pose.m01(), pose.m11(), pose.m21(), pose.m02(), pose.m12(), pose.m22()] }
  const first = mc.options.getCameraType().isFirstPerson()
  const buffers = mc.renderBuffers().bufferSource()
  const wisps = buffers.getBuffer(suWisp)
  ids.forEach(id => suDrawHolder(wisps, view, Number(id), partial, first && Number(id) === mc.player.getId()))
  suFlying.forEach(one => suDrawFlying(wisps, view, one, partial))
  buffers.endBatch(suWisp)
  const bursts = buffers.getBuffer(suBurst)
  suBursts.forEach(burst => suDrawBurst(bursts, view, burst))
  buffers.endBatch(suBurst)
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
  if (!any && holder.souls === 0 || !entity) delete suHolders[id]
}

function suLand(one) {
  if (suClock - one.born < one.ticks) return true
  suBursts.push({ x: one.last[0], y: one.last[1], z: one.last[2], born: suClock })
  return false
}

function suTick() {
  suClock++
  Object.keys(suHolders).forEach(id => suTickHolder(id))
  suFlying = suFlying.filter(one => suLand(one))
  suBursts = suBursts.filter(burst => suClock - burst.born < 6 * SU_BURST_STEP)
}

// ---- news
function suHolder(id) {
  if (!suHolders[id]) suHolders[id] = { souls: 0, shown: [0, 0, 0, 0, 0, 0] }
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
  suFlying.push({ from: from, to: to, last: suMiddle(target, 1), born: suClock + late, ticks: ticks, bend: [(from[0] - at.x()) * 0.9, 0.5, (from[2] - at.z()) * 0.9] })
}

function suNews(data) {
  const op = String(data.getString('op'))
  const id = data.getInt('id')
  if (!suEntity(id)) return
  if (op === 'release') {
    String(data.getString('at')).split(',').forEach((to, i) => suSend(id, i, Number(to), global.EG_LANTERN.flight + i * global.EG_LANTERN.apart, 0))
    suHolder(id).souls = 0
    return
  }
  const souls = data.getInt('souls')
  if (op === 'guard') suSend(id, souls, data.getInt('to'), SU_GUARD, 0)
  if (souls > 0 || suHolders[id]) suHolder(id).souls = souls
}

NetworkEvents.dataReceived('egsf_lantern', event => suTry(() => suNews(event.data)))

ClientEvents.tick(event => { if (event.player && event.player.level) suTry(() => suTick()) })

global.EG_LANTERN_DRAW = event => { if (SU_STAGE.equals(event.getStage())) suTry(() => suDraw(event)) }
