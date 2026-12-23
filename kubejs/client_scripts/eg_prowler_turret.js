// Expedition Guild: 徘徊者砲台 as it is seen
//
// The server says where one stands and what it does (egsf_turret,
// server_scripts/eg_prowler_turret.js): here, laser, salvo, gone. One that has
// not been heard of for two seconds is folded up as well.
//
// The parts are item models (egsf:prowler_turret, CustomModelData), drawn like
// those of 墜星 (eg_falling_star.js): the base stands, the head turns after its
// target, a lit lamp lies over each loaded one, missiles fly in a bow. Beam and
// trails are flat strips turned towards the camera, RenderType.lightning
// (Minecraft 1.20.1: colours only, added to what is behind them).

const TD_MC = Java.loadClass('net.minecraft.client.Minecraft')
const TD_AXIS = Java.loadClass('com.mojang.math.Axis')
const TD_CONTEXT = Java.loadClass('net.minecraft.world.item.ItemDisplayContext')
const TD_STAGE = Java.loadClass('net.minecraftforge.client.event.RenderLevelStageEvent$Stage').AFTER_PARTICLES
const TD_TYPES = Java.loadClass('net.minecraft.client.renderer.RenderType')
const TD_LEVEL = Java.loadClass('net.minecraft.client.renderer.LevelRenderer')
const TD_POS = Java.loadClass('net.minecraft.core.BlockPos')
const TD_DUST = Java.loadClass('net.minecraft.core.particles.DustColorTransitionOptions')
const TD_COLOUR = Java.loadClass('org.joml.Vector3f')
const TD_VIOLET = new TD_DUST(new TD_COLOUR(0.92, 0.85, 1), new TD_COLOUR(0.36, 0.18, 0.72), 1.1)
const TD_BRASS = new TD_DUST(new TD_COLOUR(1, 0.8, 0.45), new TD_COLOUR(0.2, 0.2, 0.25), 0.8)
const TD_BEAM = 5                   // ticks a beam is seen
const TD_TRAIL = 7                  // pieces of a trail
const TD = global.EG_TURRET
const tdStacks = {}
const tdAll = {}                    // owner id -> { x, y, z, yaw, lamps, aim, head: { yaw, pitch }, up: 0..1, heard, kick, gone }
let tdBeams = []                    // { from, to, born }
let tdFlying = []                   // { from, side, to, last, born, ticks }
let tdClock = 0
let tdOff = false

function tdTry(run) {
  if (tdOff) return
  try {
    run()
  } catch (e) {
    tdOff = true
    console.error('[eg_prowler_turret] off: ' + e)
  }
}

function tdStack(part) {
  if (!tdStacks[part]) {
    tdStacks[part] = Item.of(TD.id)
    tdStacks[part].getOrCreateTag().putInt('CustomModelData', TD.parts.indexOf(part) + 1)
  }
  return tdStacks[part]
}

function tdMiddle(id, partial) {
  const mob = TD_MC.getInstance().level.getEntity(id)
  if (!mob) return null
  const at = mob.getPosition(partial)
  return [at.x(), at.y() + mob.getBbHeight() * 0.6, at.z()]
}

function tdSpring(t) {
  const u = Math.min(1, Math.max(0, t)) - 1
  return 1 + 2.2 * u * u * u + 1.2 * u * u
}

// Degrees that turn a model facing north into this direction.
function tdAngles(x, y, z) {
  const flat = Math.sqrt(x * x + z * z)
  return { yaw: Math.atan2(-x, -z) * 57.29578, pitch: Math.atan2(y, flat) * 57.29578 }
}

function tdPivot(turret) {
  return [turret.x, turret.y + TD.headY, turret.z]
}

// The end of the barrel, or a missile's hole: a point of the head, turned with it.
function tdOnHead(turret, p) {
  const a = turret.head.yaw / 57.29578
  const b = turret.head.pitch / 57.29578
  const y = p[1] * Math.cos(b) - p[2] * Math.sin(b)
  const z = p[1] * Math.sin(b) + p[2] * Math.cos(b)
  const at = tdPivot(turret)
  return [at[0] + p[0] * Math.cos(a) + z * Math.sin(a), at[1] + y, at[2] - p[0] * Math.sin(a) + z * Math.cos(a)]
}

// ---- drawing
// The model's own middle is at its item's origin: 0.5 up puts its foot there.
function tdPart(at, part, light) {
  at.items.renderStatic(tdStack(part), TD_CONTEXT.NONE, light, 655360, at.pose, at.buffers, at.level, 0)
}

function tdDrawTurret(at, turret, partial) {
  const up = tdSpring(turret.up)
  if (up < 0.03) return
  const light = TD_LEVEL.getLightColor(at.level, TD_POS.containing(turret.x, turret.y + 1, turret.z))
  at.pose.pushPose()
  at.pose.translate(turret.x - at.x, turret.y - at.y, turret.z - at.z)
  at.pose.scale(up, up, up)
  at.pose.pushPose()
  at.pose.mulPose(TD_AXIS.YP.rotationDegrees(180 - turret.yaw))
  at.pose.translate(0, 0.5, 0)
  tdPart(at, 'base', light)
  for (let i = 0; i < turret.lamps; i++) tdDrawLamp(at, i)
  at.pose.popPose()
  at.pose.translate(0, TD.headY, 0)
  at.pose.mulPose(TD_AXIS.YP.rotationDegrees(turret.head.yaw))
  at.pose.mulPose(TD_AXIS.XP.rotationDegrees(turret.head.pitch))
  at.pose.translate(0, 0.5, 0.22 * Math.max(0, 1 - (tdClock + partial - turret.kick) / 6))
  tdPart(at, 'head', light)
  at.pose.popPose()
}

function tdDrawLamp(at, i) {
  at.pose.pushPose()
  at.pose.translate(i * TD.lampStep, 0, 0)
  tdPart(at, 'lamp', 15728880)
  at.pose.popPose()
}

function tdPath(one, t) {
  const k = 1 - t
  const a = one.from
  const c = one.last
  return [0, 1, 2].map(i => k * k * a[i] + 2 * k * t * one.side[i] + t * t * c[i])
}

function tdDrawMissile(at, one, partial) {
  const t = (tdClock + partial - one.born) / one.ticks
  if (t < 0 || t >= 1) return
  one.last = tdMiddle(one.to, partial) || one.last
  const p = tdPath(one, t)
  const q = tdPath(one, Math.min(1, t + 0.04))
  const turn = tdAngles(q[0] - p[0], q[1] - p[1], q[2] - p[2])
  at.pose.pushPose()
  at.pose.translate(p[0] - at.x, p[1] - at.y, p[2] - at.z)
  at.pose.mulPose(TD_AXIS.YP.rotationDegrees(turn.yaw))
  at.pose.mulPose(TD_AXIS.XP.rotationDegrees(turn.pitch))
  at.pose.translate(0, 0.5, 0)
  tdPart(at, 'missile', 15728880)
  at.pose.popPose()
}

// A strip from a to b, flat to the camera; wide and bright at each end. near:
// below 1 it lies in front of another one along the same line.
function tdStrip(at, buffer, a, b, wa, wb, colour, fa, fb, near) {
  const ax = (a[0] - at.x) * near
  const ay = (a[1] - at.y) * near
  const az = (a[2] - at.z) * near
  const bx = (b[0] - at.x) * near
  const by = (b[1] - at.y) * near
  const bz = (b[2] - at.z) * near
  let nx = ay * bz - az * by
  let ny = az * bx - ax * bz
  let nz = ax * by - ay * bx
  const long = Math.sqrt(nx * nx + ny * ny + nz * nz)
  if (long < 0.00001) return
  nx /= long
  ny /= long
  nz /= long
  const m = at.pose.last().pose()
  const c = colour
  const corner = (x, y, z, w, f) => buffer.vertex(m, x + nx * w, y + ny * w, z + nz * w).color(c[0], c[1], c[2], f).endVertex()
  corner(ax, ay, az, wa, fa)
  corner(ax, ay, az, -wa, fa)
  corner(bx, by, bz, -wb, fb)
  corner(bx, by, bz, wb, fb)
  corner(bx, by, bz, wb, fb)
  corner(bx, by, bz, -wb, fb)
  corner(ax, ay, az, -wa, fa)
  corner(ax, ay, az, wa, fa)
}

function tdDrawBeam(at, buffer, beam, partial) {
  const k = 1 - (tdClock + partial - beam.born) / TD_BEAM
  if (k <= 0) return
  tdStrip(at, buffer, beam.from, beam.to, 0.16 * k, 0.16 * k, [0.45, 0.2, 1], 0.4 * k, 0.4 * k, 1)
  tdStrip(at, buffer, beam.from, beam.to, 0.05 * k, 0.05 * k, [0.95, 0.88, 1], 0.95 * k, 0.95 * k, 0.97)
}

function tdDrawTrail(at, buffer, one, partial) {
  const t = (tdClock + partial - one.born) / one.ticks
  for (let i = 0; i < TD_TRAIL; i++) {
    let a = Math.min(1, t - i * 0.035)
    let b = Math.min(1, t - (i + 1) * 0.035)
    if (b < 0) return
    if (a > b) tdStrip(at, buffer, tdPath(one, a), tdPath(one, b), 0.1 * (1 - i / TD_TRAIL), 0.1 * (1 - (i + 1) / TD_TRAIL), [0.65, 0.42, 1], 0.75 * (1 - i / TD_TRAIL), 0.75 * (1 - (i + 1) / TD_TRAIL), 1)
  }
}

function tdDraw(event) {
  const mc = TD_MC.getInstance()
  const ids = Object.keys(tdAll)
  if (!mc.level || ids.length + tdBeams.length + tdFlying.length === 0) return
  const partial = event.getPartialTick()
  const eye = event.getCamera().getPosition()
  const at = { pose: event.getPoseStack(), buffers: mc.renderBuffers().bufferSource(), items: mc.getItemRenderer(), level: mc.level, x: eye.x(), y: eye.y(), z: eye.z() }
  ids.forEach(id => tdDrawTurret(at, tdAll[id], partial))
  tdFlying.forEach(one => tdDrawMissile(at, one, partial))
  at.buffers.endBatch()
  if (tdBeams.length + tdFlying.length === 0) return
  const buffer = at.buffers.getBuffer(TD_TYPES.lightning())
  tdBeams.forEach(beam => tdDrawBeam(at, buffer, beam, partial))
  tdFlying.forEach(one => tdDrawTrail(at, buffer, one, partial))
  at.buffers.endBatch(TD_TYPES.lightning())
}

// ---- time
function tdTurn(turret) {
  const to = turret.aim >= 0 ? tdMiddle(turret.aim, 1) : null
  let want = { yaw: 180 - turret.yaw + Math.sin(tdClock * 0.035) * 28, pitch: 0 }      // nobody there: it looks about
  if (to) {
    const at = tdPivot(turret)
    want = tdAngles(to[0] - at[0], to[1] - at[1] - TD.muzzle[1], to[2] - at[2])
  }
  const k = to ? 0.45 : 0.12
  turret.head.yaw += (((want.yaw - turret.head.yaw) % 360 + 540) % 360 - 180) * k
  turret.head.pitch += (Math.max(-35, Math.min(50, want.pitch)) - turret.head.pitch) * k
}

function tdTickTurret(id) {
  const turret = tdAll[id]
  if (tdClock - turret.heard > 40) turret.gone = true
  turret.up += turret.gone ? -0.12 : (1 - turret.up) > 0.1 ? 0.1 : 1 - turret.up
  if (turret.up <= 0) return delete tdAll[id]
  tdTurn(turret)
}

function tdBoom(p) {
  const level = TD_MC.getInstance().level
  level.spawnParticles(TD_VIOLET, true, p[0], p[1], p[2], 0.35, 0.35, 0.35, 14, 0.1)
  level.spawnParticles(TD_BRASS, true, p[0], p[1], p[2], 0.25, 0.25, 0.25, 6, 0.1)
  level.spawnParticles('minecraft:electric_spark', true, p[0], p[1], p[2], 0.2, 0.2, 0.2, 5, 0.3)
}

function tdArrive(one) {
  if (tdClock - one.born < one.ticks) return true
  tdBoom(one.last)
  return false
}

function tdTick() {
  tdClock++
  Object.keys(tdAll).forEach(id => tdTickTurret(id))
  tdBeams = tdBeams.filter(beam => tdClock - beam.born < TD_BEAM)
  tdFlying = tdFlying.filter(one => tdArrive(one))
}

// ---- news
function tdHere(id, data) {
  const x = data.getDouble('x')
  const y = data.getDouble('y')
  const z = data.getDouble('z')
  const old = tdAll[id]
  if (!old || old.gone || old.x !== x || old.y !== y || old.z !== z) {
    tdAll[id] = { x: x, y: y, z: z, yaw: data.getDouble('yaw'), up: 0, kick: -100, head: { yaw: 180 - data.getDouble('yaw'), pitch: 0 } }
  }
  tdAll[id].gone = false
  tdAll[id].heard = tdClock
  tdAll[id].lamps = data.getInt('lamps')
  tdAll[id].aim = data.getInt('aim')
}

function tdLaser(turret, id) {
  const to = tdMiddle(id, 1)
  if (!to) return
  turret.aim = id
  for (let i = 0; i < 4; i++) tdTurn(turret)                       // quickly there: the beam leaves along the barrel
  tdBeams.push({ from: tdOnHead(turret, TD.muzzle), to: to, born: tdClock })
  turret.kick = tdClock
  TD_MC.getInstance().level.spawnParticles(TD_VIOLET, true, to[0], to[1], to[2], 0.12, 0.12, 0.12, 4, 0.05)
}

function tdSalvo(turret, ids) {
  turret.lamps = 0
  turret.kick = tdClock + 2
  ids.forEach((id, i) => tdLaunch(turret, id, i))
}

// Holes: four on each side, up first.
function tdLaunch(turret, id, i) {
  const last = tdMiddle(id, 1)
  if (!last) return
  const side = i % 2 === 0 ? -1 : 1
  const row = Math.floor(i / 4)
  const hole = [side * (0.4 + 0.2 * (Math.floor(i / 2) % 2)), 0.58 - 0.2 * row, -0.25]
  const from = tdOnHead(turret, hole)
  const out = tdOnHead(turret, [hole[0] * 6, 3.4 + (i % 3) * 0.7, -3.2])
  tdFlying.push({ from: from, side: out, to: id, last: last, born: tdClock + i * 0.5, ticks: TD.flight + i * (TD.apart - 0.5) })
}

function tdNews(data) {
  const id = data.getInt('id')
  const op = String(data.getString('op'))
  if (op === 'here') return tdHere(id, data)
  const turret = tdAll[id]
  if (!turret) return
  if (op === 'gone') turret.gone = true
  if (op === 'laser') tdLaser(turret, data.getInt('at'))
  if (op === 'salvo') tdSalvo(turret, String(data.getString('at')).split(',').map(n => Number(n)))
}

NetworkEvents.dataReceived('egsf_turret', event => tdTry(() => tdNews(event.data)))

ClientEvents.tick(event => { if (event.player && event.player.level) tdTry(() => tdTick()) })

global.EG_TURRET_DRAW = event => { if (TD_STAGE.equals(event.getStage())) tdTry(() => tdDraw(event)) }
