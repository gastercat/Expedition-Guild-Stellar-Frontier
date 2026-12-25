// Expedition Guild: the 斷杖 as it is seen (docs/design/11 §13). PROTOTYPE.
//
// Its parts are items (egsf:broken_staff_part) drawn here one by one, because
// each moves on its own. Three places:
// - in somebody's hand: RenderLivingEvent$Post, hung on the arm as vanilla's
//   ItemInHandLayer hangs an item there
// - in one's own hand in first person: RenderHandEvent, as ItemInHandRenderer does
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
//
// Units are those of scripts/art/build_broken_staff.py, BM_U blocks each; y = 0
// is in the hand. Everything solid is drawn first, then glass and light, which
// share one sorted buffer.
//
// Sources: RenderLivingEvent$Post, RenderHandEvent (forge 47.4.10, javap);
// LivingEntityRenderer#render, ItemInHandLayer#renderArmWithItem and
// ItemInHandRenderer#renderArmWithItem (Minecraft 1.20.1) for the poses;
// GatePose, SilentGateRenderer$Frame (God Wand 1.10.6, javap). renderStatic,
// flSmooth and flSpring: eg_falling_star.js; client scripts share one scope.

const BM_MC = Java.loadClass('net.minecraft.client.Minecraft')
const BM_AXIS = Java.loadClass('com.mojang.math.Axis')
const BM_CONTEXT = Java.loadClass('net.minecraft.world.item.ItemDisplayContext')
const BM_STAGE = Java.loadClass('net.minecraftforge.client.event.RenderLevelStageEvent$Stage').AFTER_ENTITIES
const BM_MATRIX = Java.loadClass('org.joml.Matrix3f')
const BM_QUAT = Java.loadClass('org.joml.Quaternionf')
const BM_LEVEL = Java.loadClass('net.minecraft.client.renderer.LevelRenderer')
const BM_POS = Java.loadClass('net.minecraft.core.BlockPos')
const BM_ITEM = 'egsf:broken_staff'
const BM_OVERLAY = 655360
const BM_U = 0.03
const BM_AT = { wing: 21.6, crown: 51, tray: 35.3 }     // WING, CROWN and TRAY of the build script
const BM_AWAY = [1.806, 1.870]     // how far the missing piece has drifted, along 46 degrees
const BM_SHUT = 662
// To try out: how it sits in one's own hand. right, up, ahead in blocks, size, and how far it leans.
const BM_MINE = { x: 0.14, y: -0.12, z: -0.5, size: 0.62, lean: 6, tilt: 8 }

const BM_UPRIGHT = 28              // degrees: a resting arm holds a staff leaning forwards by as much

const bmStacks = {}
let bmStates = {}                  // entity id -> { born, last, turn, open }
let bmOff = false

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
function bmPose(id, clock) {
  const now = Date.now()
  const st = bmStates[id] || { born: now, last: now, turn: 0, open: 0 }
  bmStates[id] = st
  if (now - st.last > 1500) st.born = now                       // it was put away
  const dt = Math.min(0.1, (now - st.last) / 1000)
  const since = clock - BM_SHUT
  const want = clock >= 0 && since < 0 ? flSmooth(clock, 10, 130) : 0
  st.last = now
  st.open = since >= 0 ? 0 : st.open + (want - st.open) * (1 - Math.exp(-dt / 0.25))
  st.turn += dt * (1 + 4 * st.open)
  const breath = clock >= 0 && since < 0 ? flSmooth(clock, 640, 16) : 0
  const slam = since >= 0 ? 1 - flSmooth(since, 6, 50) : 0      // 1 at the blow, then it lets go
  const fall = since >= 0 ? flSmooth(since, 0, 3) : 0
  const t = now / 1000
  const grown = (now - st.born) / 1000
  return {
    t: t, turn: st.turn, open: st.open,
    grown: flSpring(grown, 0.15, 0.7), wide: flSpring(grown, 0.35, 0.8), unfold: 1 - flSmooth(grown, 0, 0.6),
    lift: 0.9 * Math.sin(t * 1.5) * (1 - slam) + 5 * st.open + 3.5 * breath + (since >= 0 ? 8.5 * (1 - fall) - 5.5 * fall * slam : 0),
    wings: 3 * Math.sin(t * 1.1) + 13 * st.open + 6 * breath - 58 * (1 - flSmooth(grown, 0, 0.6)) - 26 * fall * slam,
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
  bmCrown(pose, p)
  bmMove(pose, side * (1.6 * p.open + 0.35 * Math.sin(p.t * 0.9 + k * 2) - 2.2 * p.closed), 0.8 * Math.sin(p.t * 1.2 + k * 1.7), 0.8 * Math.cos(p.t * 0.8 + k * 2.3))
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
  BM_GLASS.forEach(n => bmPart(at, 'glass_' + n, BM_PLACE[n], p))
  if (!p.out) BM_TOWERS.forEach(n => bmPart(at, 'glass_' + n, BM_PLACE[n], p))
  BM_LIGHTS.forEach(n => bmPart(at, 'light_' + n, BM_LIGHT[n], p))
}

function bmAt(pose, buffers, light) {
  const mc = BM_MC.getInstance()
  return { pose: pose, buffers: buffers, light: light, level: mc.level, items: mc.getItemRenderer() }
}

// ---- in somebody's hand
// How far to lean it back: upright, whatever the arm does, but it goes with a blow.
function bmUpright(entity, arm, partial) {
  const blow = Math.sin(entity.getAttackAnim(partial) * 3.14159265)
  return Math.max(-20, Math.min(110, 88 + arm.xRot * 57.29578)) * (1 - blow) + BM_UPRIGHT * blow
}

function bmHeld(event) {
  const entity = event.getEntity()
  if (!bmHolds(entity) || entity.isInvisible() || entity.isFallFlying() || entity.isVisuallySwimming() || entity.isSleeping() || !entity.isAlive()) return
  const partial = event.getPartialTick()
  const clock = bmClock(entity.getId(), partial)
  if (clock >= 0 && clock < BM_SHUT) return                     // it floats, see bmFloats
  const p = bmPose(entity.getId(), clock)
  const pose = event.getPoseStack()
  const model = event.getRenderer().getModel()
  const left = String(entity.getMainArm()) === 'LEFT'
  const turned = entity.yBodyRotO + (((entity.yBodyRot - entity.yBodyRotO) % 360 + 540) % 360 - 180) * partial
  pose.pushPose()
  pose.mulPose(BM_AXIS.YP.rotationDegrees(180 - turned))
  pose.scale(-1, -1, 1)
  if (entity.isPlayer()) pose.scale(0.9375, 0.9375, 0.9375)
  pose.translate(0, -1.501, 0)
  model.translateToHand(entity.getMainArm(), pose)
  pose.mulPose(BM_AXIS.XP.rotationDegrees(-90))
  pose.mulPose(BM_AXIS.YP.rotationDegrees(180))
  pose.translate((left ? -1 : 1) / 16, 0.125, -0.625)
  pose.translate(0, 0, 0.078)
  pose.mulPose(BM_AXIS.XP.rotationDegrees(bmUpright(entity, left ? model.leftArm : model.rightArm, partial)))
  bmStaff(bmAt(pose, event.getMultiBufferSource(), event.getPackedLight()), p)
  pose.popPose()
}

// ---- in one's own hand
function bmHand(event) {
  if (String(event.getHand()) !== 'MAIN_HAND' || String(event.getItemStack().id) !== BM_ITEM) return
  const player = BM_MC.getInstance().player
  const clock = bmClock(player.getId(), event.getPartialTick())
  if (clock >= 0 && clock < BM_SHUT) return
  const p = bmPose(player.getId(), clock)
  const side = String(player.getMainArm()) === 'LEFT' ? -1 : 1
  const swing = event.getSwingProgress()
  const root = Math.sqrt(swing)
  const pi = 3.14159265
  const pose = event.getPoseStack()
  pose.pushPose()
  pose.translate(side * (0.56 + BM_MINE.x - 0.4 * Math.sin(root * pi)), -0.52 + BM_MINE.y - 0.6 * event.getEquipProgress() + 0.2 * Math.sin(root * 2 * pi), -0.72 + BM_MINE.z - 0.2 * Math.sin(swing * pi))
  pose.mulPose(BM_AXIS.YP.rotationDegrees(side * -20 * Math.sin(swing * swing * pi)))
  pose.mulPose(BM_AXIS.ZP.rotationDegrees(side * (-BM_MINE.lean - 20 * Math.sin(root * pi))))
  pose.mulPose(BM_AXIS.XP.rotationDegrees(-BM_MINE.tilt - 50 * Math.sin(root * pi)))
  pose.scale(BM_MINE.size, BM_MINE.size, BM_MINE.size)
  bmStaff(bmAt(pose, event.getMultiBufferSource(), event.getPackedLight()), p)
  pose.popPose()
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
  const p = bmPose(player.getId(), clock)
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
global.EG_BROKEN_STAFF_FLOAT = event => { if (BM_STAGE.equals(event.getStage())) bmTry(() => bmFloats(event)) }

JEIEvents.hideItems(event => event.hide('egsf:broken_staff_part'))
