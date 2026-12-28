// Expedition Guild: 蒼穹聖扉 · 緘默之翼, the 斷杖, as it is seen (docs/design/11 §13).
//
// Its parts are items (egsf:broken_staff_part) drawn here one by one, because
// each moves on its own. Three places:
// - in somebody's hand: RenderLivingEvent$Post, hung on the arm as vanilla's
//   ItemInHandLayer hangs an item there
// - in one's own hand in first person: RenderHandEvent, as ItemInHandRenderer
//   does. While Iron's plays a casting animation there is no such event: the
//   body is drawn instead, and the staff would swing out of sight with its arm.
//   Then it is drawn after the level, held as always
// - while the gate is opened: in front of the caster, where God Wand would let
//   its own wand float (GatePose.wand)
//
// All that moves goes by one clock, the age of the gate, which every client
// near it has from God Wand (SilentGateRenderer.frame): nothing is sent for it.
//   -1        nothing is cast: the crown floats, the lanterns drift, all turns
//   0-480     the wings spread, the crown rises, the circles widen
//   656       a breath: everything draws up
//   662       the gate shuts: the crown comes down, the missing piece of the halo
//             closes it, and the four lanterns go out
//   662-760   back to the way it was
// The crown is 蒼穹聖扉, the staff under it 緘默之翼.
//
// Casting a spell (Project Maintainer, 2026-12-26): the four lanterns leave their
// places, circle above the crown and write a magic circle there, a quarter each;
// the crystals light up; when the spell goes off the circle is let go. Whether
// somebody is casting is in Iron's own synced data. A spell without a cast time
// is told by the server (egsf_staff_spell) and gets a quick version. They do
// the same while the gate is opened.
// The shaft (same day) has three rings that turn round it, each its own way.
// With a spell its plates fold out from the rod of light under them, the rings
// run up like a gyroscope, light climbs from the foot to the crown, and the
// four pinnacles of the foot spread.
//
// Units are those of scripts/art/build_broken_staff.py, BM_U blocks each; y = 0
// is in the hand. Everything solid is drawn first, then glass and light, which
// share one sorted buffer.
//
// Sources: RenderLivingEvent$Post, RenderHandEvent (forge 47.4.10, javap);
// LivingEntityRenderer#render, ItemInHandLayer#renderArmWithItem and
// ItemInHandRenderer#renderArmWithItem (Minecraft 1.20.1) for the poses;
// GatePose, SilentGateRenderer$Frame (God Wand 1.10.6, javap). ClientMagicData
// isCasting, getSyncedSpellData (Iron's Spells 3.16.4, javap). renderStatic,
// flSmooth and flSpring: eg_falling_star.js; client scripts share one scope.

const BM_MC = Java.loadClass('net.minecraft.client.Minecraft')
const BM_AXIS = Java.loadClass('com.mojang.math.Axis')
const BM_CONTEXT = Java.loadClass('net.minecraft.world.item.ItemDisplayContext')
const BM_STAGE = Java.loadClass('net.minecraftforge.client.event.RenderLevelStageEvent$Stage').AFTER_ENTITIES
const BM_LAST = Java.loadClass('net.minecraftforge.client.event.RenderLevelStageEvent$Stage').AFTER_LEVEL
const BM_POSE = Java.loadClass('com.mojang.blaze3d.vertex.PoseStack')
const BM_SYSTEM = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem')
const BM_MATRIX = Java.loadClass('org.joml.Matrix3f')
const BM_QUAT = Java.loadClass('org.joml.Quaternionf')
const BM_MATRIX4 = Java.loadClass('org.joml.Matrix4f')
const BM_VECTOR = Java.loadClass('org.joml.Vector3f')
const BM_LEVEL = Java.loadClass('net.minecraft.client.renderer.LevelRenderer')
const BM_POS = Java.loadClass('net.minecraft.core.BlockPos')
const BM_ITEM = 'egsf:broken_staff'
const BM_OVERLAY = 655360
const BM_U = 0.03
const BM_AT = { wing: 21.6, crown: 51, tray: 35.3 }     // WING, CROWN and TRAY of the build script
const BM_AWAY = [1.806, 1.870]     // how far the missing piece has drifted, along 46 degrees
const BM_SHUT = 662
const BM_STEPS = 12                // draw_0 to draw_11
const BM_RING = { up: 16.5, wide: 9.5, over: 5, small: 0.72 }     // the circle above the crown: how high, how wide; the lanterns: how far over it, how much smaller
const BM_HOME = [[16.6, 5.4], [-16.6, 5.4], [14.4, -5.8], [-14.4, -5.8]]     // of the lanterns, from the middle of the crown
// To try out: how it sits in one's own hand. right, up, ahead in blocks, size, and how far it leans.
const BM_MINE = { x: 0.3, y: -0.4, z: -0.5, size: 0.85, lean: 5, tilt: 6, back: 0.3 }     // back: further away while the lanterns write above it

const bmStacks = {}
let bmStates = {}                  // entity id -> { born, last, turn, open }
let bmOff = false
let bmBody = false                 // one's own body was drawn in first person, in this frame

function bmTry(run) {
  if (bmOff) return
  try {
    run()
  } catch (e) {
    bmOff = true
    console.error('[eg_broken_staff_model] off: ' + e)
  }
}

function bmStack(part) {
  if (!bmStacks[part]) {
    bmStacks[part] = Item.of('egsf:broken_staff_part')
    bmStacks[part].getOrCreateTag().putInt('CustomModelData', global.EG_BROKEN_STAFF_PARTS.indexOf(part) + 1)
  }
  return bmStacks[part]
}

function bmHolds(entity) { return String(entity.getMainHandItem().id) === BM_ITEM }

function bmFrame(id, partial) { return Java.loadClass('net.godwand.client.SilentGateRenderer')['frame(int,float)'](id, partial) }

// Ticks since the gate was called, or -1.
function bmClock(id, partial) {
  const frame = bmFrame(id, partial)
  if (!frame) return -1
  return frame.commandAge() >= 0 ? 480 + frame.commandAge() : Math.min(480, frame.age())
}

// ---- how far everything is, at this moment
function bmIsCasting(entity) {
  const magic = Java.loadClass('io.redspace.ironsspellbooks.player.ClientMagicData')
  if (entity === BM_MC.getInstance().player) return magic.isCasting()
  return entity.isPlayer() && magic.getSyncedSpellData(entity).isCasting()
}

function bmSound(name, loud) {
  BM_MC.getInstance().getSoundManager().play(FL_SOUND.forUI(FL_EVENT.createVariableRangeEvent(new FL_RL('egsf', 'broken_staff.' + name)), 1, loud))
}

function bmBegin(st, now, takes) {
  st.castAt = now
  st.takes = takes
  st.whirl = 0
}

// How far the circle above the crown is written, and how bright all of it is.
function bmSpell(st, entity, clock, now, dt) {
  const gate = clock >= 60 && clock < 650
  const casting = gate || bmIsCasting(entity)
  if (casting && !st.casting) {
    bmBegin(st, now, gate ? 4000 : 850)
    if (!gate && entity === BM_MC.getInstance().player) bmSound('draw', 0.5)
  }
  st.casting = casting
  st.charge += ((casting || now < st.holdUntil ? 1 : 0) - st.charge) * (1 - Math.exp(-dt / 0.13))
  if (st.charge < 0.01) st.charge = 0
  const written = st.charge === 0 ? 0 : Math.min(1, (now - st.castAt) / st.takes)
  const burst = st.burstAt > 0 && now >= st.burstAt ? 1 - flSmooth(now - st.burstAt, 0, 600) : 0
  if (written >= 1) st.whirl += dt * (95 + 420 * burst)
  return { charge: st.charge, written: written, whole: st.charge === 0 ? 0 : flSmooth(now - st.castAt - st.takes, 0, 260), whirl: st.whirl, flash: burst }
}

NetworkEvents.dataReceived('egsf_staff_spell', event => bmTry(() => {
  const st = bmStates[event.data.getInt('id')]
  const now = Date.now()
  if (!st) return
  const quick = !st.casting && now > st.holdUntil
  if (quick) bmBegin(st, now, 260)
  st.burstAt = quick ? now + 300 : now
  st.holdUntil = st.burstAt + 500
}))

function bmPose(entity, clock) {
  const id = entity.getId()
  const now = Date.now()
  const st = bmStates[id] || { born: now, last: now, turn: 0, open: 0, casting: false, castAt: 0, takes: 900, charge: 0, whirl: 0, gyre: 0, burstAt: 0, holdUntil: 0 }
  bmStates[id] = st
  if (now - st.last > 1500) st.born = now                       // it was put away
  const dt = Math.min(0.1, (now - st.last) / 1000)
  const since = clock - BM_SHUT
  const want = clock >= 0 && since < 0 ? flSmooth(clock, 10, 130) : 0
  st.last = now
  st.open = since >= 0 ? 0 : st.open + (want - st.open) * (1 - Math.exp(-dt / 0.25))
  st.turn += dt * (1 + 4 * st.open)
  st.gyre += dt * (42 + 330 * Math.max(st.charge, st.open) + (since >= 0 && since < 40 ? 700 * (1 - since / 40) : 0))
  const breath = clock >= 0 && since < 0 ? flSmooth(clock, 640, 16) : 0
  const slam = since >= 0 ? 1 - flSmooth(since, 6, 50) : 0      // 1 at the blow, then it lets go
  const fall = since >= 0 ? flSmooth(since, 0, 3) : 0
  const t = now / 1000
  const spell = bmSpell(st, entity, clock, now, dt)
  const grown = (now - st.born) / 1000
  return {
    t: t, turn: st.turn, open: st.open, spell: spell,
    bloom: Math.max(flSmooth(spell.charge, 0, 1), 0.85 * st.open, since >= 0 ? 1.25 * fall * slam : 0), gyre: st.gyre,
    pillar: since >= 0 && since < 26 ? Math.pow(1 - since / 26, 1.4) * (1 + 0.5 * (1 - flSmooth(since, 0, 5))) : 0,
    grown: flSpring(grown, 0.15, 0.7), wide: flSpring(grown, 0.35, 0.8), unfold: 1 - flSmooth(grown, 0, 0.6),
    lift: 0.9 * Math.sin(t * 1.5) * (1 - slam) + 2 * spell.charge + 5 * st.open + 3.5 * breath + (since >= 0 ? 8.5 * (1 - fall) - 5.5 * fall * slam : 0),
    wings: 3 * Math.sin(t * 1.1) + 13 * Math.max(st.open, 0.7 * spell.charge) + 6 * breath - 58 * (1 - flSmooth(grown, 0, 0.6)) - 26 * fall * slam,
    closed: since >= -3 ? flSmooth(since, -3, 3) * (1 - flSmooth(since, 60, 40)) : 0,
    burst: since >= 0 ? 1.5 * fall * slam : 0,
    out: since >= 0 && since < 56
  }
}

// ---- where each part goes. u: a pose stack, in units
function bmMove(pose, x, y, z) { pose.translate(x * BM_U, y * BM_U, z * BM_U) }

function bmRound(pose, axis, degrees, y, x) {
  bmMove(pose, x || 0, y, 0)
  pose.mulPose(axis.rotationDegrees(degrees))
  bmMove(pose, -(x || 0), -y, 0)
}

function bmSized(pose, y, size, flat) {
  bmMove(pose, 0, y, 0)
  pose.scale(size, flat ? 1 : size, size)
  bmMove(pose, 0, -y, 0)
}

function bmCrown(pose, p) {
  bmMove(pose, 0, p.lift, 0)
  bmSized(pose, BM_AT.crown, Math.max(0.001, p.grown), false)
}

function bmTower(pose, p, k) {
  const side = k % 2 === 0 ? 1 : -1
  const home = BM_HOME[k]
  const to = flSmooth(p.spell.charge, 0, 1)
  const a = (90 * k + 90 * p.spell.written + p.spell.whirl) * 0.0174533
  bmCrown(pose, p)
  bmMove(pose, to * (Math.cos(a) * BM_RING.wide - home[0]), to * (BM_RING.up + BM_RING.over - home[1]), to * -Math.sin(a) * BM_RING.wide)
  bmMove(pose, home[0], BM_AT.crown + home[1], 0)
  pose.scale(1 - (1 - BM_RING.small) * to, 1 - (1 - BM_RING.small) * to, 1 - (1 - BM_RING.small) * to)
  bmMove(pose, -home[0], -BM_AT.crown - home[1], 0)
  bmMove(pose, (1 - to) * side * (1.6 * p.open + 0.35 * Math.sin(p.t * 0.9 + k * 2) - 2.2 * p.closed), (1 - to) * 0.8 * Math.sin(p.t * 1.2 + k * 1.7), (1 - to) * 0.8 * Math.cos(p.t * 0.8 + k * 2.3))
}

function bmFlat(pose, p, y, way, size) {
  bmMove(pose, 0, p.lift * 0.35, 0)
  bmSized(pose, y, Math.max(0.001, p.wide * size), true)
  bmRound(pose, BM_AXIS.YP, way * p.turn, y)
}

const BM_PLACE = {
  staff: () => {},
  wing_r: (pose, p) => bmRound(pose, BM_AXIS.ZP, p.wings, BM_AT.wing, 1.6),
  wing_l: (pose, p) => bmRound(pose, BM_AXIS.ZP, -p.wings, BM_AT.wing, -1.6),
  crown: bmCrown,
  piece: (pose, p) => { bmCrown(pose, p); bmMove(pose, (0.25 * Math.sin(p.t * 1.3)) * (1 - p.closed) - BM_AWAY[0] * p.closed, (0.25 * Math.cos(p.t * 1.3)) * (1 - p.closed) - BM_AWAY[1] * p.closed, 0) },
  shrine: (pose, p) => { bmCrown(pose, p); bmMove(pose, 0, 0.4 * Math.sin(p.t * 1.9) * (1 - p.closed), 0); bmRound(pose, BM_AXIS.YP, 22 * p.turn, BM_AT.crown) },
  motes: (pose, p) => { bmCrown(pose, p); bmRound(pose, BM_AXIS.ZP, -14 * p.turn, BM_AT.crown) },
  tower_big_r: (pose, p) => bmTower(pose, p, 0), tower_big_l: (pose, p) => bmTower(pose, p, 1),
  tower_small_r: (pose, p) => bmTower(pose, p, 2), tower_small_l: (pose, p) => bmTower(pose, p, 3)
}
const BM_LIGHT = {
  back: (pose, p) => { bmCrown(pose, p); bmSized(pose, BM_AT.crown, p.wide * (1 + 0.12 * p.open + 0.5 * p.burst), false); bmRound(pose, BM_AXIS.ZP, 6 * p.turn, BM_AT.crown) },
  signs: (pose, p) => { bmCrown(pose, p); bmSized(pose, BM_AT.crown, p.wide * (1 + 0.12 * p.open + 0.5 * p.burst), false); bmRound(pose, BM_AXIS.ZP, -9 * p.turn, BM_AT.crown) },
  paths: (pose, p) => { bmCrown(pose, p); bmSized(pose, BM_AT.crown, p.wide * (1 + 0.07 * p.open), false) },
  tray: (pose, p) => bmFlat(pose, p, BM_AT.tray, 14, 1 + 0.3 * p.open + p.burst),
  tray_in: (pose, p) => bmFlat(pose, p, BM_AT.tray, -26, 1 + 0.3 * p.open + 0.7 * p.burst),
  foot: (pose, p) => bmFlat(pose, p, -21.6, -20, 1 + 0.2 * p.open),
  ribbon: (pose, p) => { bmSized(pose, 0, p.wide, true); bmRound(pose, BM_AXIS.YP, 70 * p.turn, 0) }
}
const BM_SOLID = ['staff', 'wing_r', 'wing_l', 'crown', 'piece', 'shrine', 'motes']
const BM_TOWERS = ['tower_big_r', 'tower_big_l', 'tower_small_r', 'tower_small_l']
// [height at rest, model, which way it turns, how far it slides and how much wider it gets while a spell is cast: the small ones clear the plates]
const BM_GYROS = [[15, 'gyro_big', 1, 0.6, 0.15], [7.6, 'gyro', -1.35, 1, 0.75], [-13.4, 'gyro', 1.2, 1.2, 0.75]]
const BM_VANES = { vane_up: [4.6, 1], vane_low: [-9.4, -1] }    // hinge, and which end is loose
const BM_PRONG = -23.4
const BM_GLASS = ['staff', 'wing_r', 'wing_l', 'crown', 'shrine']
const BM_LIGHTS = ['back', 'signs', 'paths', 'tray', 'tray_in', 'foot', 'ribbon']

function bmPart(at, part, place, p) {
  at.pose.pushPose()
  place(at.pose, p)
  at.items.renderStatic(bmStack(part), BM_CONTEXT.NONE, at.light, BM_OVERLAY, at.pose, at.buffers, at.level, 0)
  at.pose.popPose()
}

// The whole staff, upright, with the hand at the origin of at.pose.
function bmStaff(at, p) {
  BM_SOLID.forEach(n => bmPart(at, n, BM_PLACE[n], p))
  BM_TOWERS.forEach(n => bmPart(at, p.out ? n + '_out' : n, BM_PLACE[n], p))
  for (let k = 0; k < 4; k++) bmShell(at, p, k)
  BM_GYROS.forEach((g, k) => bmPart(at, g[1], pose => bmGyro(pose, p, g, k), p))
  BM_GLASS.forEach(n => bmPart(at, 'glass_' + n, BM_PLACE[n], p))
  BM_GYROS.forEach((g, k) => bmPart(at, 'glass_' + g[1], pose => bmGyro(pose, p, g, k), p))
  if (!p.out) BM_TOWERS.forEach(n => bmPart(at, 'glass_' + n, BM_PLACE[n], p))
  BM_LIGHTS.forEach(n => bmPart(at, 'light_' + n, BM_LIGHT[n], p))
  if (p.pillar > 0) bmPart(at, 'light_pillar', pose => bmSized(pose, 0, p.pillar, true), p)
  if (p.spell.charge > 0) bmWritten(at, p)
  if (p.spell.charge > 0.02) for (let k = 0; k < 4; k++) bmPulse(at, p, k)
  bmGlints(at, p)
}

// One side of what opens: a plate above the hand, one below it, a pinnacle of the foot.
function bmShell(at, p, k) {
  const shake = 1.5 * Math.sin(p.t * 14 + k * 1.6) * p.bloom    // the light under them makes them tremble
  Object.keys(BM_VANES).forEach(n => {
    const v = BM_VANES[n]
    bmPart(at, n, pose => {
      pose.mulPose(BM_AXIS.YP.rotationDegrees(90 * k))
      bmMove(pose, 0, v[0], 1.1 + 0.5 * p.bloom)
      pose.mulPose(BM_AXIS.XP.rotationDegrees(v[1] * (22 * p.bloom + shake)))
      bmMove(pose, 0, -v[0], -1.1)
    }, p)
  })
  bmPart(at, 'prong', pose => {
    pose.mulPose(BM_AXIS.YP.rotationDegrees(90 * k + 45))
    bmMove(pose, 0, BM_PRONG, 3)
    pose.mulPose(BM_AXIS.XP.rotationDegrees(-26 * p.bloom - 0.6 * shake))
    bmMove(pose, 0, -BM_PRONG, -3)
    pose.mulPose(BM_AXIS.YP.rotationDegrees(-45))
  }, p)
}

// A ring round the shaft. It leans a little and the lean goes round; with a spell it leans far.
function bmGyro(pose, p, g, k) {
  const lean = 5 + 26 * p.bloom
  const round = p.t * (40 + 60 * k) * g[2]
  bmMove(pose, 0, g[0] + 0.3 * Math.sin(p.t * 1.4 + k * 2) + g[3] * p.bloom * Math.sin(p.t * 3.2 + k * 2.1), 0)
  const size = Math.max(0.001, p.wide) * (1 + g[4] * p.bloom)
  pose.scale(size, size, size)
  pose.mulPose(BM_AXIS.YP.rotationDegrees(round))
  pose.mulPose(BM_AXIS.XP.rotationDegrees(lean))
  pose.mulPose(BM_AXIS.YP.rotationDegrees(p.gyre * g[2] - round))
}

// Light that climbs the shaft.
function bmPulse(at, p, k) {
  const u = (p.t * 0.9 + k / 4) % 1
  const size = p.spell.charge * (0.55 + 1.05 * Math.sin(u * 3.14159265))
  if (size > 0.02) bmPart(at, 'light_pulse', pose => { bmMove(pose, 0, -24 + 48 * u * (0.6 + 0.4 * u), 0); pose.scale(size, size, size); pose.mulPose(BM_AXIS.YP.rotationDegrees(200 * u + 40 * k)) }, p)
}

// The circle above the crown, as far as it is written.
function bmWritten(at, p) {
  const s = p.spell
  const place = (pose, way, size) => {
    bmCrown(pose, p)
    bmMove(pose, 0, BM_AT.crown + BM_RING.up, 0)
    pose.scale(size, 1, size)
    pose.mulPose(BM_AXIS.YP.rotationDegrees(way))
  }
  const size = Math.max(0.001, s.charge * (1 + 0.7 * s.flash))
  for (let k = 0; k < BM_STEPS && k < s.written * BM_STEPS; k++) bmPart(at, 'light_draw_' + k, pose => place(pose, s.whirl, size), p)
  if (s.whole > 0) bmPart(at, 'light_seal', pose => place(pose, -1.4 * s.whirl, size * s.whole), p)
}

// A glint on every crystal while a spell is cast, and when the gate shuts.
const BM_GLINTS = [[27.6, 0, 1], [BM_AT.wing, 2.9, 0.8], [BM_AT.wing, -2.9, 0.8], [-29, 0, 1.1]]
function bmGlints(at, p) {
  const bright = p.spell.charge * (0.55 + 0.2 * Math.sin(p.t * 9)) * (0.4 + 0.6 * p.spell.written) + 1.1 * p.spell.flash + 1.2 * p.burst
  if (bright < 0.03) return
  const glint = (pose, y, z, size) => { bmMove(pose, 0, y, z); pose.scale(bright * size, bright * size, bright * size) }
  BM_GLINTS.forEach(g => bmPart(at, 'light_flare', pose => glint(pose, g[0], g[1], g[2]), p))
  bmPart(at, 'light_flare', pose => { bmCrown(pose, p); glint(pose, BM_AT.crown - 1, 0, 1.4) }, p)
  if (!p.out) BM_HOME.forEach((home, k) => bmPart(at, 'light_flare', pose => { bmTower(pose, p, k); bmMove(pose, home[0], 0, 0); glint(pose, BM_AT.crown + home[1], 0, 1) }, p))
}

function bmAt(pose, buffers, light) {
  const mc = BM_MC.getInstance()
  return { pose: pose, buffers: buffers, light: light, level: mc.level, items: mc.getItemRenderer() }
}

// ---- in somebody's hand
function bmHides(entity) { return entity.isInvisible() || entity.isFallFlying() || entity.isVisuallySwimming() || entity.isSleeping() || !entity.isAlive() }

function bmTurned(entity, partial) { return entity.yBodyRotO + (((entity.yBodyRot - entity.yBodyRotO) % 360 + 540) % 360 - 180) * partial }

// Moves the pose of the event into the hand, upright. Returns where that is, as
// the body sees it. Also for eg_arcanist_staff_model.js.
function bmGrip(event, entity, partial) {
  const pose = event.getPoseStack()
  const model = event.getRenderer().getModel()
  const left = String(entity.getMainArm()) === 'LEFT'
  pose.mulPose(BM_AXIS.YP.rotationDegrees(180 - bmTurned(entity, partial)))
  const body = new BM_MATRIX4().set(pose.last().pose())
  // Only where the hand is comes from the arm. Which way the staff points does
  // not: Iron's casting animations throw the arm about, even behind the head.
  pose.pushPose()
  pose.scale(-1, -1, 1)
  if (entity.isPlayer()) pose.scale(0.9375, 0.9375, 0.9375)
  pose.translate(0, -1.501, 0)
  model.translateToHand(entity.getMainArm(), pose)
  pose.mulPose(BM_AXIS.XP.rotationDegrees(-90))
  pose.mulPose(BM_AXIS.YP.rotationDegrees(180))
  pose.translate((left ? -1 : 1) / 16, 0.125, -0.625)
  const hand = body.invert().mul(pose.last().pose()).getTranslation(new BM_VECTOR())
  pose.popPose()
  pose.translate(hand.x(), hand.y(), hand.z())
  if (entity.isPlayer()) pose.scale(0.9375, 0.9375, 0.9375)
  pose.mulPose(BM_AXIS.XP.rotationDegrees(-3 - 65 * Math.sin(entity.getAttackAnim(partial) * 3.14159265)))      // it goes with a blow
  return hand
}

function bmHeld(event) {
  const entity = event.getEntity()
  if (!bmHolds(entity) || bmHides(entity)) return
  const mc = BM_MC.getInstance()
  const partial = event.getPartialTick()
  const clock = bmClock(entity.getId(), partial)
  if (clock >= 0 && clock < BM_SHUT) return                     // it floats, see bmFloats
  if (entity === mc.player && !mc.screen && mc.options.getCameraType().isFirstPerson()) { bmBody = true; return }
  const p = bmPose(entity, clock)
  const pose = event.getPoseStack()
  pose.pushPose()
  bmGrip(event, entity, partial)
  bmStaff(bmAt(pose, event.getMultiBufferSource(), event.getPackedLight()), p)
  pose.popPose()
}

// ---- in one's own hand
function bmHand(event) {
  if (String(event.getHand()) !== 'MAIN_HAND' || String(event.getItemStack().id) !== BM_ITEM) return
  bmMine(event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight(), event.getPartialTick(), event.getSwingProgress(), event.getEquipProgress())
}

// pose: as the eye sees it, -z ahead.
function bmMine(pose, buffers, light, partial, swing, equip) {
  const player = BM_MC.getInstance().player
  const clock = bmClock(player.getId(), partial)
  if (clock >= 0 && clock < BM_SHUT) return
  const p = bmPose(player, clock)
  pose.pushPose()
  bmOwnGrip(pose, player, BM_MINE, BM_MINE.back * flSmooth(p.spell.charge, 0, 1), swing, equip)
  bmStaff(bmAt(pose, buffers, light), p)
  pose.popPose()
}

// Moves a pose from the eye into one's own hand. mine: as BM_MINE.
function bmOwnGrip(pose, player, mine, back, swing, equip) {
  const side = String(player.getMainArm()) === 'LEFT' ? -1 : 1
  const root = Math.sqrt(swing)
  const pi = 3.14159265
  pose.translate(side * (0.56 + mine.x - 0.4 * Math.sin(root * pi)), -0.52 + mine.y - 0.6 * equip + 0.2 * Math.sin(root * 2 * pi), -0.72 + mine.z - back - 0.2 * Math.sin(swing * pi))
  pose.mulPose(BM_AXIS.YP.rotationDegrees(side * -20 * Math.sin(swing * swing * pi)))
  pose.mulPose(BM_AXIS.ZP.rotationDegrees(side * (-mine.lean - 20 * Math.sin(root * pi))))
  pose.mulPose(BM_AXIS.XP.rotationDegrees(-mine.tilt - 50 * Math.sin(root * pi)))
  pose.scale(mine.size, mine.size, mine.size)
}

// After the level, where vanilla would draw the hand next, and over everything as that is.
function bmMineLast(event) {
  if (!bmBody) return
  bmBody = false
  const mc = BM_MC.getInstance()
  const eye = event.getCamera().getPosition()
  const pose = new BM_POSE()                                    // empty: that is what the eye sees
  const buffers = mc.renderBuffers().bufferSource()
  BM_SYSTEM.clear(256, true)
  const wider = Math.tan(mc.options.fov().get() * 0.00872665) / 0.7002      // the level is seen at the player's field of view, a hand always at 70
  pose.scale(wider, wider, 1)
  bmMine(pose, buffers, BM_LEVEL.getLightColor(mc.level, BM_POS.containing(eye.x(), eye.y(), eye.z())), event.getPartialTick(), 0, 0)
  buffers.endBatch()
}

// ---- in front of whoever opens a gate
function bmFloats(event) {
  const mc = BM_MC.getInstance()
  if (!mc.level || !mc.player) return
  const partial = event.getPartialTick()
  mc.level.getPlayers().forEach(player => bmFloat(mc, event, player, partial))
}

function bmFloat(mc, event, player, partial) {
  if (!bmHolds(player)) return
  const clock = bmClock(player.getId(), partial)
  if (clock < 0 || clock >= BM_SHUT) return
  const place = Java.loadClass('net.godwand.client.GatePose')['wand(net.godwand.client.SilentGateRenderer$Frame,net.minecraft.world.phys.Vec3,double)'](bmFrame(player.getId(), partial), player.getPosition(partial), bmFrame(player.getId(), partial).yaw())
  const up = place.axis()
  const front = place.face()
  const right = up.cross(front)
  const spot = place.pos()
  const eye = event.getCamera().getPosition()
  const pose = event.getPoseStack()
  const p = bmPose(player, clock)
  const buffers = mc.renderBuffers().bufferSource()
  const size = 0.4 + 0.6 * flSmooth(clock, 0, 14)
  pose.pushPose()
  pose.translate(spot.x() - eye.x(), spot.y() - eye.y(), spot.z() - eye.z())
  pose.mulPose(new BM_QUAT().setFromNormalized(new BM_MATRIX(right.x(), right.y(), right.z(), up.x(), up.y(), up.z(), front.x(), front.y(), front.z())))
  pose.scale(size, size, size)
  bmStaff(bmAt(pose, buffers, BM_LEVEL.getLightColor(mc.level, BM_POS.containing(spot.x(), spot.y(), spot.z()))), p)
  pose.popPose()
  buffers.endBatch()
}

global.EG_BROKEN_STAFF_HELD = event => bmTry(() => bmHeld(event))
global.EG_BROKEN_STAFF_HAND = event => bmTry(() => bmHand(event))
global.EG_BROKEN_STAFF_FLOAT = event => {
  if (BM_STAGE.equals(event.getStage())) bmTry(() => bmFloats(event))
  if (BM_LAST.equals(event.getStage())) bmTry(() => bmMineLast(event))
}

JEIEvents.hideItems(event => event.hide('egsf:broken_staff_part'))
