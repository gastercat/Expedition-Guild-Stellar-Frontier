// Expedition Guild: the key and the looks of 元素刃
//
// What it is: startup_scripts/eg_star_mark.js. Rules:
// server_scripts/eg_star_mark_blade.js. Drawing helpers (sv...):
// eg_star_mark.js, which shares this scope. Only inside functions: files do
// not load by name, so nothing of it may be there yet while this one loads.
//
// The feel to reach (Project Maintainer, 2026-12-28): a blade that is suddenly
// many times as long, held up for a second, then across everything in three
// ticks, a stop, and back; the last one hit carries a star that grows and goes
// off. Slow to raise, quick to fall.
//
// The staff keeps its shape (Project Maintainer, 2026-12-28): a magic circle opens
// round its head, a thin beam shoots through it, and the beam unfolds into the
// blade. After the cuts it folds up the same way.
//
// Staff and blade are drawn in the world, from the hand along an angle in a
// tilted plane: 0 is ahead, positive to the right and up. In first person the
// hand is not drawn (RenderHandEvent). A blade is SHAPE of its build script
// (scripts/art) with the paint that makes; only its middle is stretched. The circle
// and all stars are pictures by rena (svGlow, svCard). Every staff of
// eg_arcanist_staffs.js has its own blade (SX_BLADES). The others the guild hands
// out have that of 啟明, and in first person are not to be seen while it is out.
//
// The arms follow the blade (Project Maintainer, 2026-12-28: they did not, with
// poses of their own). sxArms works them out of the same angles the blade is
// drawn from, in every frame: the hand that holds it points along it, the other
// reaches for the shaft, the shoulders turn. The animation file only holds the
// arms still under that.
//
// Sources: playerAnimator layers as in eg_vanguard_forms_pose.js, turned on top
// of the animation as in eg_thunder_bow_aim.js (AdjustmentModifier);
// ViewportEvent$ComputeCameraAngles as in eg_repair_bench_scene.js,
// getRoll / setRoll / getPitch / setPitch (forge 47.4.10).

const SX = global.EG_STARMARK.blade
const SX_ACCESS = Java.loadClass('dev.kosmx.playerAnim.minecraftApi.PlayerAnimationAccess')
const SX_REGISTRY = Java.loadClass('dev.kosmx.playerAnim.minecraftApi.PlayerAnimationRegistry')
const SX_LAYER = Java.loadClass('dev.kosmx.playerAnim.api.layered.ModifierLayer')
const SX_PLAYER = Java.loadClass('dev.kosmx.playerAnim.api.layered.KeyframeAnimationPlayer')
const SX_ADJUST = Java.loadClass('dev.kosmx.playerAnim.api.layered.modifier.AdjustmentModifier')
const SX_PART = Java.loadClass('dev.kosmx.playerAnim.api.layered.modifier.AdjustmentModifier$PartModifier')
const SX_VEC = Java.loadClass('dev.kosmx.playerAnim.core.util.Vec3f')
const SX_OPTIONAL = Java.loadClass('java.util.Optional')
const SX_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const SX_WEAK = Java.loadClass('java.util.WeakHashMap')
const SX_PRIORITY = 2060
const SX_AZURE = [0.5, 0.56, 1]
const SX_LILAC = [0.81, 0.6, 1]
const SX_ICE = [0.92, 0.93, 1]
const SX_LONG = SX.reach                // blocks of blade
const SX_U = 0.025                      // SIZE of the build script
// height, half the width, half of the flat in the middle, half as thick
const SX_SHAPES = {
  daystar: [[0, 0, 0, 0], [7, 4.2, 2.4, 0.95], [9.4, 3.6, 2.4, 1], [13, 6.1, 2.6, 1.1], [15.2, 4.9, 2.6, 1.1], [56, 3.9, 2.1, 0.9], [68, 0, 0, 0]],
  law: [[0, 0, 0, 0], [7, 5.6, 2.6, 0.95], [10.5, 8.8, 3, 1.1], [15.5, 6, 3.1, 1.1], [56, 4.8, 2.6, 0.9], [68.5, 0, 0, 0]],
  corona: [[0, 0, 0, 0], [5, 4, 1.6, 0.9], [8, 6.6, 1.9, 1.1], [9.5, 5.9, 1.9, 1.1], [45, 3.7, 1.2, 0.85], [60, 0, 0, 0]],
  winter: [[0, 0, 0, 0], [5, 3.6, 2, 0.9], [8, 5.6, 2.9, 1.1], [11, 5.4, 2.9, 1.1], [54, 5.4, 2.9, 1.1], [67, 0, 0, 0]],
  // narrow until it is out between the wings of 玉衡
  yuheng: [[0, 0, 0, 0], [1.2, 0.95, 0.5, 0.6], [4.8, 1.1, 0.5, 0.7], [8.4, 5.2, 2.6, 1.05], [11, 4.9, 2.7, 1.1], [54, 5.2, 2.8, 1.1], [67, 0, 0, 0]]
}
const SX_FIRE = { tone: [[1, 0.42, 0.1], [1, 0.64, 0.2], [1, 0.92, 0.68]], tint: [1, 0.8, 0.55], warm: true }
const SX_COLD = { tone: [[0.32, 0.78, 1], [0.58, 0.88, 1], [0.94, 1, 1]], tint: [0.68, 0.92, 1] }
const SX_BOLT = { tone: [[0.46, 0.28, 1], [0.7, 0.5, 1], [0.92, 0.9, 1]], tint: [0.88, 0.8, 1] }
const SX_DAWN = { tone: [SX_AZURE, SX_LILAC, SX_ICE], tint: [1, 1, 1] }
// picture, shape, how wide its paint is, colours. root, circle: blocks from the hand to
// where the blade begins, in the crystal (ROOT - HAND), and to the circle (CIRCLE -
// HAND). size: so much larger than on the picture.
function sxBladeOf(picture, shape, paint, root, circle, size, look) {
  return { picture: picture, shape: SX_SHAPES[shape], paint: paint, root: root, circle: circle, size: size, tone: look.tone, tint: look.tint, warm: !!look.warm }
}
const SX_BLADES = {
  daystar: sxBladeOf('blade', 'daystar', 13, 1.5, 1.8, 2.6, SX_DAWN),
  star_law: sxBladeOf('blade_star_law', 'law', 19, 1.46, 1.8, 2.3, SX_DAWN),
  fire_law: sxBladeOf('blade_fire_law', 'law', 19, 1.46, 1.8, 2.3, SX_FIRE),
  ice_law: sxBladeOf('blade_ice_law', 'law', 19, 1.46, 1.8, 2.3, SX_COLD),
  thunder_law: sxBladeOf('blade_thunder_law', 'law', 19, 1.46, 1.8, 2.3, SX_BOLT),
  corona_fire: sxBladeOf('blade_corona_fire', 'corona', 15, 1.7, 2.06, 2.6, SX_FIRE),
  corona_ice: sxBladeOf('blade_corona_ice', 'corona', 15, 1.7, 2.06, 2.6, SX_COLD),
  corona_thunder: sxBladeOf('blade_corona_thunder', 'corona', 15, 1.7, 2.06, 2.6, SX_BOLT),
  winter: sxBladeOf('blade_winter', 'winter', 13, 1.48, 1.85, 2.5, { tone: [[0.28, 0.52, 1], [0.68, 0.5, 1], [0.92, 0.96, 1]], tint: [0.8, 0.88, 1] }),
  starfall: sxBladeOf('blade_starfall', 'winter', 13, 1.48, 1.85, 2.5, { tone: [[0.54, 0.2, 0.95], [0.8, 0.45, 1], [1, 0.9, 1]], tint: [0.95, 0.76, 1] }),
  moonprayer: sxBladeOf('blade_moonprayer', 'winter', 13, 1.48, 1.85, 2.5, { tone: [[0.6, 0.7, 0.92], [0.82, 0.88, 1], [1, 1, 1]], tint: [0.88, 0.94, 1] })
}

// 玉衡 has the blade of the staff whose light is in it, out of its own ring.
;['winter', 'starfall', 'moonprayer'].forEach(name => {
  const old = SX_BLADES[name]
  SX_BLADES['yuheng_' + name] = sxBladeOf('blade_' + name, 'yuheng', 13, 1.5, 1.5, 2.5, { tone: old.tone, tint: old.tint })
})

function sxLook(player) {
  const stack = player.getMainHandItem()
  const name = dsNameOf(stack)
  return SX_BLADES[name === 'yuheng' ? 'yuheng_' + global.EG_STAFF_LIGHT(stack) : name] || SX_BLADES.daystar
}

const SX_UNFOLD = { circle: [0, 7], beam: [3, 5], wide: [6, 8], fold: 7 }     // ticks: from, how long
// Angle and tilt of the blade: held up, drawn back just before the first cut,
// after the first cut, after the second.
const SX_TURN = { up: [44, 60], before: 104, low: [-112, 32], back: [118, -20] }
// In one's own eyes it stays in front, or it would unfold out of sight, and its
// lower end would swing across the crosshair.
const SX_OWN = { up: [34, 80], before: 62, low: [-66, 24], back: [70, -16] }
const SX_REST = [90, 90]                // upright again, as it is held without the blade
const SX_AWAY = 5                       // ticks from the last of the blade until the staff is back in the hand
// How the arms go with it. The wrist does the last quarter of a swing, or the arm
// would go through the chest. raised: right, up and ahead of the arm while it
// fills. hand, second: from the shoulder to the hand, from there to the other one
// on the shaft, in sixteenths of a block.
const SX_ARM = { follow: 0.76, off: 3, lift: 0.5, raised: [0.25, 0.88, 0.4], down: 1.5, up: 5, twist: 0.45, most: 0.8, hand: 9, second: 4 }
const SX_CUT = 3                        // ticks a cut takes
const SX_ARC = 11                       // ticks its light stays
const SX_BOOM = 22                      // ticks the dust stays
const SX_BANDS = [                      // inner and outer edge, which of the tones, strength
  [0.3, 0.56, 0, 0.35],
  [0.56, 0.82, 1, 0.5],
  [0.82, 0.98, 2, 0.75]
]
const sxLayers = new SX_WEAK()
const sxHands = {}                      // player id -> where the hand is, from the feet, in blocks
const sxBlades = {}                     // player id -> { born, cut, frame, gone }
let sxArcs = []                         // { at, right, up, ahead, from, to, tilt, born }
let sxSeeds = []                        // { to, stars, born, p, wide, high }
let sxBooms = []                        // { p, born, stars, wide, dust, streaks }
let sxShake = 0
let sxHeld = false

// ---- the key, from eg_class_skill.js in every tick. pressed: since the last one
function sxAsk(mc, down) {
  sxHeld = down
  if (mc.player) mc.player.sendData('egsf_blade', { down: down })
}

// Not from the back of something: the same key takes a dragon down.
function sxKey(mc, pressed, down) {
  if (pressed && !sxHeld && !sxBlades[mc.player.getId()] && !mc.player.isPassenger() && svReady(mc)) sxAsk(mc, true)
  if (sxHeld && !down) sxAsk(mc, false)
}

function sxIsOut(mc) { return !!mc.player && !!sxBlades[mc.player.getId()] }

// ---- the arms
function sxLayer(id) {
  const layer = new SX_LAYER()
  layer.addModifierLast(new SX_ADJUST(part => sxPart(id, String(part))))
  return layer
}

function sxPose(player, name) {
  const stack = SX_ACCESS.getPlayerAnimLayer(player)
  let layer = sxLayers.get(stack)
  if (!layer) {
    if (!name) return
    layer = sxLayer(player.getId())
    stack.addAnimLayer(SX_PRIORITY, layer)
    sxLayers.put(stack, layer)
  }
  const animation = name ? SX_REGISTRY.getAnimation(new SX_RL('egsf:' + name)) : null
  layer.setAnimation(animation ? new SX_PLAYER(animation) : null)
}

// ---- the arms with the blade
// Pitch and yaw that point a hanging arm along v (scripts/art/build_thunder_bow.py).
function sxReach(v) {
  const size = Math.max(0.00001, Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]))
  return [-Math.acos(Math.max(-1, Math.min(1, v[1] / size))), Math.atan2(-v[0], -v[2])]
}

// From right, up, ahead of the look to the model: x to its left, y down, z back.
function sxToModel(frame, turned, v) {
  const a = turned * 0.0174533
  const w = [0, 1, 2].map(i => frame.right[i] * v[0] + frame.up[i] * v[1] + frame.ahead[i] * v[2])
  return [w[0] * Math.cos(a) + w[2] * Math.sin(a), -w[1], w[0] * Math.sin(a) - w[2] * Math.cos(a)]
}

function sxAlong(turn) {
  const a = turn[0] * 0.0174533
  const b = turn[1] * 0.0174533
  return [Math.sin(a) * Math.cos(b), Math.sin(a) * Math.sin(b), Math.cos(a)]
}

// Every part that moves, as [rotation, offset], at this moment.
function sxArms(player, blade, partial) {
  const now = svClock + partial
  const frame = sxFrame(player, partial)
  const turned = bmTurned(player, partial)
  const left = String(player.getMainArm()) === 'LEFT'
  const turn = sxTurn(blade, now, SX_TURN)
  const swung = sxAlong([turn[0] * SX_ARM.follow + SX_ARM.off, turn[1]])
  swung[1] *= SX_ARM.lift                                // or it is before the face
  const high = blade.cut < 0 ? 1 : Math.max(0, 1 - (now - blade.cut) / SX_ARM.down)
  const arm = sxUnit(sxToModel(frame, turned, sxUnit([0, 1, 2].map(i => swung[i] * (1 - high) + SX_ARM.raised[i] * high))))
  const staff = sxToModel(frame, turned, sxAlong(turn))
  const main = sxReach(arm)
  const twist = Math.max(-SX_ARM.most, Math.min(SX_ARM.most, main[1] * SX_ARM.twist))
  const c = Math.cos(twist) * 5
  const s = Math.sin(twist) * 5
  const rightAt = [-c, s]
  const leftAt = [c, -s]
  const from = left ? leftAt : rightAt
  const to = left ? rightAt : leftAt
  const shaft = [from[0] + arm[0] * SX_ARM.hand + staff[0] * SX_ARM.second - to[0], arm[1] * SX_ARM.hand + staff[1] * SX_ARM.second, from[1] + arm[2] * SX_ARM.hand + staff[2] * SX_ARM.second - to[1]]
  shaft[2] = Math.min(shaft[2], -3)                     // before the chest, not through it
  const other = sxReach(shaft)
  const k = flSmooth(now - blade.born, 0, SX_ARM.up) * (blade.gone < 0 ? 1 : Math.max(0, 1 - (now - blade.gone) / SX_AWAY))
  const right = left ? other : main
  const second = left ? main : other
  return {
    torso: [[0, twist * k, 0], [0, 0, 0]],
    rightArm: [[right[0] * k, right[1] * k, 0], [(rightAt[0] + 5) * k, 0, rightAt[1] * k]],
    leftArm: [[second[0] * k, second[1] * k, 0], [(leftAt[0] - 5) * k, 0, leftAt[1] * k]]
  }
}

function sxFind(id, blade, part) {
  const mc = SV_MC.getInstance()
  const partial = mc.getFrameTime()
  const player = mc.level.getEntity(id)
  if (!player) return null
  if (!blade.arms || blade.armsAt !== svClock + partial) {          // asked many times a frame
    blade.arms = sxArms(player, blade, partial)
    blade.armsAt = svClock + partial
  }
  return blade.arms[part]
}

function sxPart(id, part) {
  const blade = sxBlades[id]
  let p = null
  if (blade && (part === 'torso' || part === 'rightArm' || part === 'leftArm')) svTry(() => { p = sxFind(id, blade, part) })
  return p ? SX_OPTIONAL.of(new SX_PART(new SX_VEC(p[0][0], p[0][1], p[0][2]), new SX_VEC(p[1][0], p[1][1], p[1][2]))) : SX_OPTIONAL.empty()
}

// ---- where the blade is
// The hand, and what is ahead, to the right and up for this player.
function sxFrame(player, partial) {
  const mc = SV_MC.getInstance()
  const look = player.getViewVector(partial)
  const flat = Math.max(0.01, Math.sqrt(look.x() * look.x() + look.z() * look.z()))
  const ahead = [look.x(), look.y(), look.z()]
  const right = [-look.z() / flat, 0, look.x() / flat]
  const up = [right[1] * ahead[2] - right[2] * ahead[1], right[2] * ahead[0] - right[0] * ahead[2], right[0] * ahead[1] - right[1] * ahead[0]]
  const eye = player.getEyePosition(partial)
  const own = player.getId() === mc.player.getId() && mc.options.getCameraType().isFirstPerson()
  const k = own ? [0.6, 0.5, -0.5] : [0.45, 0.35, -0.25]
  const hand = own ? null : sxHands[player.getId()]
  const feet = player.getPosition(partial)
  const at = hand ? [feet.x() + hand[0], feet.y() + hand[1], feet.z() + hand[2]] : [eye.x(), eye.y(), eye.z()].map((v, i) => v + ahead[i] * k[0] + right[i] * k[1] + up[i] * k[2])
  return { at: at, ahead: ahead, right: right, up: up, own: own, stands: player.getId() === mc.player.getId() && !mc.options.getCameraType().isMirrored() }
}

// From the body to the world: eg_arcanist_staff_model.js finds the hand while it draws
// the body.
function sxHandIs(entity, hand, degrees) {
  const a = degrees * 0.0174533
  sxHands[entity.getId()] = [hand.x() * Math.cos(a) + hand.z() * Math.sin(a), hand.y(), -hand.x() * Math.sin(a) + hand.z() * Math.cos(a)]
}

function sxAt(frame, angle, tilt, far) {
  const a = angle * 0.0174533
  const b = tilt * 0.0174533
  const c = Math.cos(a) * far
  const r = Math.sin(a) * Math.cos(b) * far
  const u = Math.sin(a) * Math.sin(b) * far
  return [0, 1, 2].map(i => frame.at[i] + frame.ahead[i] * c + frame.right[i] * r + frame.up[i] * u)
}

function sxMix(from, to, t) {
  const k = Math.max(0, Math.min(1, t))
  return [from[0] + (to[0] - from[0]) * k, from[1] + (to[1] - from[1]) * k]
}

// Angle and tilt, this many ticks after letting go. w: SX_TURN or SX_OWN.
function sxSwing(t, w) {
  const first = SX.cuts[0] - 1
  const second = SX.cuts[1] - 1
  if (t < first) return sxMix(w.up, [w.before, w.low[1]], t / first)
  if (t < first + SX_CUT) return sxMix([w.before, w.low[1]], w.low, (t - first) / SX_CUT)
  if (t < second) return sxMix(w.low, [w.low[0] - 10, w.back[1]], (t - first - SX_CUT) / (second - first - SX_CUT))
  return sxMix([w.low[0] - 10, w.back[1]], w.back, (t - second) / SX_CUT)
}

// The same for all its time, from being raised to being put away.
function sxTurn(blade, now, w) {
  const turn = blade.cut >= 0 ? sxSwing(now - blade.cut, w) : [w.up[0] + Math.sin(now * 2.3) * 0.35, w.up[1]]
  return blade.gone < 0 ? turn : sxMix(turn, SX_REST, flSmooth(now - blade.gone, 0, SX_AWAY))
}

// How far everything is out, 0 to 1: the circle, the length, the width.
function sxOut(blade, now) {
  const age = now - blade.born
  const fold = blade.cut >= 0 ? (now - blade.cut - SX.over + SX_UNFOLD.fold) / SX_UNFOLD.fold : blade.gone >= 0 ? (now - blade.gone) / SX_AWAY : 0
  const left = 1 - Math.max(0, Math.min(1, fold))
  const filled = Math.min(1, age / SX.charge)
  return {
    circle: flSpring(age, SX_UNFOLD.circle[0], SX_UNFOLD.circle[1]) * Math.min(1, left * 2),
    long: flSmooth(age, SX_UNFOLD.beam[0], SX_UNFOLD.beam[1]) * (0.75 + 0.25 * filled) * Math.min(1, left * 1.6),
    wide: (0.05 + 0.95 * flSpring(age, SX_UNFOLD.wide[0], SX_UNFOLD.wide[1])) * (0.8 + 0.2 * filled) * left * left,
    full: blade.cut >= 0 || filled >= 1,
    filled: filled
  }
}

// ---- drawing staff, circle and blade
function sxUnit(v) {
  const size = Math.max(0.00001, Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]))
  return [v[0] / size, v[1] / size, v[2] / size]
}

function sxCross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]] }

// Where the blade points, its broad side and its thin side. While it is raised it
// shows its face to the camera; a cut turns the edge into the cut.
function sxAxes(at, frame, blade, now) {
  const turn = sxTurn(blade, now, frame.own ? SX_OWN : SX_TURN)
  const tip = sxAt(frame, turn[0], turn[1], 1)
  const on = sxAt(frame, turn[0] + 1, turn[1], 1)
  const up = sxUnit([0, 1, 2].map(i => tip[i] - frame.at[i]))
  const face = sxUnit(sxCross(up, [at.x - tip[0], at.y - tip[1], at.z - tip[2]]))
  const edge = [0, 1, 2].map(i => on[i] - tip[i])
  const same = edge[0] * face[0] + edge[1] * face[1] + edge[2] * face[2] < 0 ? -1 : 1
  const unit = sxUnit(edge)
  const k = blade.cut < 0 ? 0 : Math.min(1, (now - blade.cut) / 1.5)
  const mixed = [0, 1, 2].map(i => face[i] * (1 - k) + unit[i] * same * k)
  const thin = sxUnit(sxCross(mixed, up))
  return { at: frame.at, up: up, side: sxCross(up, thin), thin: thin }
}

// x, y, z in blocks along the axes.
function sxOn(axes, x, y, z) { return [0, 1, 2].map(i => axes.at[i] + axes.side[i] * x + axes.up[i] * y + axes.thin[i] * z) }

function sxDrawStaff(at, buffers, player, axes, blade, out) {
  const name = dsNameOf(player.getMainHandItem())
  if (!name) return
  const pose = at.pose
  pose.pushPose()
  pose.translate(axes.at[0] - at.x, axes.at[1] - at.y, axes.at[2] - at.z)
  pose.mulPose(new BM_QUAT().setFromNormalized(new BM_MATRIX(axes.side[0], axes.side[1], axes.side[2], axes.up[0], axes.up[1], axes.up[2], axes.thin[0], axes.thin[1], axes.thin[2])))
  const told = dsTold(bmAt(pose, buffers, BM_LEVEL.getLightColor(at.level, BM_POS.containing(axes.at[0], axes.at[1], axes.at[2]))), player, player.getMainHandItem())
  told.open = Math.min(1, out.circle)
  dsStaff(told, name, dsPose(player.getId(), blade.gone >= 0 ? 0 : 0.5 + 0.5 * out.filled), c6Beads(player.getId()))
  pose.popPose()
  buffers.endBatch()
}

function sxDrawCircle(at, buffers, look, axes, now, out) {
  if (out.circle < 0.02) return
  const buffer = buffers.getBuffer(svPicture('circle'))
  const size = 0.62 * out.circle * (1 + 0.05 * Math.sin(now * 0.9))
  const a = now * (0.06 + 0.1 * out.filled)
  const c = Math.cos(a) * size
  const d = Math.sin(a) * size
  svCard(at, buffer, [sxOn(axes, c - d, look.circle, d + c), sxOn(axes, -c - d, look.circle, -d + c), sxOn(axes, -c + d, look.circle, -d - c), sxOn(axes, c + d, look.circle, d - c)], SV_UV, 1, look.tint)
  buffers.endBatch(svPicture('circle'))
}

// Blocks from the root, for a height on the picture: root and point keep their
// shape, what lies between is stretched.
function sxHeight(shape, y, size, long) {
  const low = shape[shape.length - 3][0]
  const high = shape[shape.length - 2][0]
  const top = shape[shape.length - 1][0]
  if (y <= low) return y * size
  if (y >= high) return long - (top - y) * size
  return low * size + (long - (low + top - high) * size) * (y - low) / (high - low)
}

function sxDrawGlass(at, buffers, look, axes, out, long) {
  const size = Math.min(SX_U * look.size, long / 30)
  const wide = size * out.wide
  const top = look.shape[look.shape.length - 1][0]
  const row = look.shape.map(q => ({ y: look.root + sxHeight(look.shape, q[0], size, long), edge: q[1] * wide, flat: q[2] * wide, thick: q[3] * wide, v: Math.min(0.998, q[0] / top), ue: q[1] / look.paint, uf: q[2] / look.paint }))
  const buffer = buffers.getBuffer(svPicture(look.picture))
  for (let i = 1; i < row.length; i++) {
    let a = row[i - 1]
    let b = row[i]
    for (let k = 0; k < 4; k++) {
      let s = k % 2 === 0 ? 1 : -1
      let f = k < 2 ? 1 : -1
      svCard(at, buffer, [sxOn(axes, s * a.edge, a.y, 0), sxOn(axes, s * b.edge, b.y, 0), sxOn(axes, s * b.flat, b.y, f * b.thick), sxOn(axes, s * a.flat, a.y, f * a.thick)],
        [[0.5 + s * a.ue, a.v], [0.5 + s * b.ue, b.v], [0.5 + s * b.uf, b.v], [0.5 + s * a.uf, a.v]], 1)
      svCard(at, buffer, [sxOn(axes, s * a.flat, a.y, f * a.thick), sxOn(axes, s * b.flat, b.y, f * b.thick), sxOn(axes, 0, b.y, f * b.thick * 1.2), sxOn(axes, 0, a.y, f * a.thick * 1.2)],
        [[0.5 + s * a.uf, a.v], [0.5 + s * b.uf, b.v], [0.5, b.v], [0.5, a.v]], 1)
    }
  }
  buffers.endBatch(svPicture(look.picture))
}

// Two bands of light round it, broad in the middle.
function sxDrawRibbons(at, flat, look, axes, now, out, long) {
  const far = 8.6 * SX_U * look.size * out.wide
  for (let band = 0; band < 2; band++) {
    let last = null
    for (let i = 0; i <= 22; i++) {
      let t = i / 22
      let a = band * 2.6 + t * 6.6 - now * 0.16
      let p = sxOn(axes, Math.cos(a) * far, look.root + long * (0.2 + 0.36 * band + 0.3 * t), Math.sin(a) * far * 0.7)
      let w = 0.055 * Math.sin(3.14159 * t) * out.wide
      if (last) svStrip(at, flat, last[0], p, last[1], w, (i + band * 5) % 12 < 6 ? look.tone[1] : look.tone[0], 0.85, 0.85, 1)
      last = [p, w]
    }
  }
}

function sxDrawBeam(at, flat, buffer, look, axes, now, out, long) {
  const root = sxOn(axes, 0, look.root, 0)
  const tip = sxOn(axes, 0, look.root + long * 0.97, 0)
  const beat = 1 + 0.2 * Math.sin(now * 1.4) * (out.full ? 1 : 0.3)
  svStrip(at, flat, root, tip, 0.09 * beat, 0.04, look.tone[0], 0.45, 0.35, 1)
  svStrip(at, flat, root, tip, 0.04 * beat, 0.015, look.tone[2], 0.95, 0.95, 0.998)
  svStrip(at, buffer, root, tip, 0.02 * beat, 0.01, SV_WHITE, 0.9, 0.9, 0.996)
}

function sxDrawBlade(at, buffers, id, partial) {
  const player = at.level.getEntity(Number(id))
  if (!player) return
  const blade = sxBlades[id]
  const look = sxLook(player)
  const now = svClock + partial
  const out = sxOut(blade, now)
  const axes = sxAxes(at, sxFrame(player, partial), blade, now)
  const long = (SX_LONG - look.root) * out.long
  sxDrawStaff(at, buffers, player, axes, blade, out)
  sxDrawCircle(at, buffers, look, axes, now, out)
  if (long < 0.1) return
  sxDrawBeam(at, buffers.getBuffer(SV_TYPES.debugQuads()), null, look, axes, now, out, long)
  buffers.endBatch(SV_TYPES.debugQuads())
  sxDrawGlass(at, buffers, look, axes, out, long)
  sxDrawRibbons(at, buffers.getBuffer(SV_TYPES.debugQuads()), look, axes, now, out, long)
  buffers.endBatch(SV_TYPES.debugQuads())
  sxDrawBeam(at, null, buffers.getBuffer(SV_TYPES.lightning()), look, axes, now, out, long)
  buffers.endBatch(SV_TYPES.lightning())
  svGlow(at, 'flare', sxOn(axes, 0, look.circle, 0), 0.75 * out.circle * (out.full ? 1 : 0.7), 0.5 * out.circle, 0.99, look.tint)
  if (blade.cut >= 0) return
  // light runs up the blade while it fills
  for (let i = 0; i < 3; i++) svStar(at, sxOn(axes, 0, look.root + long * ((now * 0.05 + i / 3) % 1), 0), 0.26, 0.9, 0.98, !look.warm && i !== 1)
}

// ---- drawing the arc a cut leaves
function sxQuad(at, buffer, a, b, c, d, colour, inner, outer) {
  const m = at.pose.last().pose()
  const corner = (p, f) => buffer.vertex(m, p[0] - at.x, p[1] - at.y, p[2] - at.z).color(colour[0], colour[1], colour[2], f).endVertex()
  corner(a, inner)
  corner(b, outer)
  corner(c, outer)
  corner(d, inner)
  corner(d, inner)
  corner(c, outer)
  corner(b, outer)
  corner(a, inner)
}

// A cut goes through the player's own eyes nearly edge on, so to them, also from
// behind their back, it would be a line. There it is a crescent instead: standing up from the plane
// of the cut, thick in the middle, its bright edge in front.
function sxArcPoint(arc, angle, t, far) {
  if (!arc.stands) return sxAt(arc, angle, arc.tilt, far * SX_LONG)
  const p = sxAt(arc, angle, arc.tilt, 5.5)
  const b = arc.tilt * 0.0174533
  const lift = (0.9 - far) * (arc.side > 0 ? -4 : -3.4) * Math.pow(Math.max(0, Math.sin(3.14159 * t)), 0.8) * arc.side
  return [0, 1, 2].map(i => p[i] + (arc.up[i] * Math.cos(b) - arc.right[i] * Math.sin(b)) * lift)
}

function sxDrawArc(at, flat, buffer, arc, partial) {
  const age = svClock + partial - arc.born
  const drawn = Math.min(1, age / SX_CUT)
  const fade = Math.max(0, 1 - Math.max(0, age - SX_CUT) / (SX_ARC - SX_CUT))
  if (age <= 0 || fade <= 0) return
  const force = fade * fade
  const pieces = 16
  for (let i = 0; i < pieces; i++) {
    let t = i / pieces
    let u = (i + 1) / pieces
    if (t >= drawn) break
    let a = arc.from + (arc.to - arc.from) * t
    let b = arc.from + (arc.to - arc.from) * Math.min(u, drawn)
    let tail = force * (0.25 + 0.75 * Math.pow(Math.min(1, t / Math.max(0.05, drawn)), 0.7))
    let ends = Math.min(1, t * 6 + 0.1) * tail
    // the inside burns away first
    let eaten = (1 - fade) * 0.5
    SX_BANDS.forEach(band => {
      if (!flat || band[1] < eaten) return
      const near = Math.max(band[0], eaten)
      sxQuad(at, flat, sxArcPoint(arc, a, t, near), sxArcPoint(arc, a, t, band[1]), sxArcPoint(arc, b, u, band[1]), sxArcPoint(arc, b, u, near), arc.tone[band[2]], band[3] * ends * 0.55, band[3] * ends)
    })
    if (buffer) sxQuad(at, buffer, sxArcPoint(arc, a, t, 0.9), sxArcPoint(arc, a, t, 1.02), sxArcPoint(arc, b, u, 1.02), sxArcPoint(arc, b, u, 0.9), SV_WHITE, 0, 0.9 * ends)
  }
}

// ---- drawing the burst
// The stars that were eaten fall from over the head into the one that was struck,
// one after the other. Each makes the light in there larger; it holds its breath,
// and goes off on the spot: a flash, two rings, streaks and dust. As on rena's
// sheet (.claude/art-briefs/arcanist_staff/light_fx/rena_fx_sheet.webp).
function sxPoint(p, side, out, up) {
  return [p[0] + side[0] * out, p[1] + up, p[2] + side[1] * out]
}

// How far to draw it towards the camera, so that a big body does not hide it.
function sxNear(at, p, wide) {
  const x = p[0] - at.x
  const y = p[1] - at.y
  const z = p[2] - at.z
  return Math.max(0.45, 1 - (wide * 0.75 + 0.3) / Math.max(0.1, Math.sqrt(x * x + y * y + z * z)))
}

function sxSeek(at, seed, partial) {
  const mob = at.level.getEntity(seed.to)
  if (!mob) return
  seed.p = tdMiddle(seed.to, partial)
  seed.wide = mob.getBbWidth()
  seed.high = mob.getBbHeight() * 0.4 + 0.9
}

function sxDrawSeed(at, seed, partial) {
  sxSeek(at, seed, partial)
  if (!seed.p) return
  const age = svClock + partial - seed.born
  const side = svPlane(at, seed.p)
  const near = sxNear(at, seed.p, seed.wide)
  let inside = 1
  for (let i = 0; i < seed.stars; i++) {
    let k = Math.max(0, (age - i * 2) / 9)
    if (k >= 1) {
      inside++
      continue
    }
    let from = (i - (seed.stars - 1) / 2) * 0.5
    let e = k * k
    let swing = Math.sin(3.14159 * k) * (i % 2 === 0 ? 0.9 : -0.9)
    svStar(at, sxPoint(seed.p, side, from * (1 - e) + swing, seed.high * (1 - e) + 0.3 * Math.sin(3.14159 * k)), 0.42 - 0.12 * k, 1, near, false)
  }
  const breath = Math.max(0, Math.min(1, (age - SX.bloom + 5) / 5))       // small once more before it goes off
  const beat = 1 + 0.1 * Math.sin((svClock + partial) * (1 + age * 0.05))
  const size = (0.35 + 0.18 * inside) * Math.min(1, age / 5) * beat * (1 - 0.65 * breath * breath)
  svGlow(at, 'flare', seed.p, size * 1.25, 0.95, near)
  svStar(at, seed.p, size * 0.8, 1, near * 0.99, false)
  if (breath > 0) svGlow(at, 'ring', seed.p, 0.45 + 1.3 * (1 - breath), breath, near * 0.995)
}

function sxDust(stars) {
  const out = []
  for (let i = 0; i < 18 + stars * 8; i++) {
    let up = Math.random() * 2 - 1
    let a = Math.random() * 6.28319
    let flat = Math.sqrt(1 - up * up)
    let far = (0.35 + 0.65 * Math.random()) * (2.4 + stars * 0.45)
    out.push({
      way: [Math.cos(a) * flat * far, up * far * 0.8, Math.sin(a) * flat * far],
      size: 0.13 + Math.random() * 0.26,
      blue: i % 3 === 0,
      beat: Math.random() * 6.28319
    })
  }
  return out
}

function sxStreaks(stars) {
  const out = []
  const count = 9 + stars
  for (let i = 0; i < count; i++) {
    let up = 1 - 2 * (i + Math.random()) / count
    let a = i * 2.39996 + Math.random() * 0.5
    let far = (2.6 + stars * 0.4) * (0.7 + 0.5 * Math.random())
    let flat = Math.sqrt(1 - up * up)
    out.push([Math.cos(a) * flat * far, up * far, Math.sin(a) * flat * far])
  }
  return out
}

// Straight lines of light that leave the middle and thin out.
function sxDrawStreaks(at, flat, buffer, boom, out, force, near) {
  for (let i = 0; i < boom.streaks.length; i++) {
    let way = boom.streaks[i]
    let a = [0, 1, 2].map(k => boom.p[k] + way[k] * out * 0.45)
    let b = [0, 1, 2].map(k => boom.p[k] + way[k] * out)
    svStrip(at, flat, a, b, 0.13 * force, 0, SV_GOLD, force, force, near)
    svStrip(at, buffer, a, b, 0.05 * force, 0, SV_WHITE, force, force, near * 0.998)
  }
}

// A ring that lies flat, round its middle.
function sxDrawWave(at, flat, p, size, wide, force) {
  if (!flat) return
  for (let i = 0; i < 32; i++) {
    let a = i * 0.19635
    let b = a + 0.19635
    let spot = (angle, far) => [p[0] + Math.cos(angle) * far, p[1], p[2] + Math.sin(angle) * far]
    sxQuad(at, flat, spot(a, size - wide), spot(a, size), spot(b, size), spot(b, size - wide), SV_VIOLET, 0, force)
  }
}

function sxDrawBoom(at, flat, buffer, boom, partial) {
  const age = svClock + partial - boom.born
  const t = age / SX_BOOM
  if (t < 0 || t >= 1) return
  const out = 1 - Math.pow(1 - t, 3)
  const near = sxNear(at, boom.p, boom.wide)
  const fade = Math.max(0, 1 - t * 1.7)
  const size = 2.4 + boom.stars * 0.45
  if (fade > 0) {
    sxDrawWave(at, flat, boom.p, size * 1.35 * out, 0.9 * fade, fade * 0.6)
    sxDrawStreaks(at, flat, buffer, boom, out, fade, near)
  }
}

// The part of it that is pictures.
function sxGlowBoom(at, boom, partial) {
  const age = svClock + partial - boom.born
  const t = age / SX_BOOM
  if (t < 0 || t >= 1) return
  const out = 1 - Math.pow(1 - t, 3)
  const near = sxNear(at, boom.p, boom.wide)
  const size = 2.4 + boom.stars * 0.45
  svGlow(at, 'ring', boom.p, size * 1.25 * out, 1 - t * 1.7, near)
  if (age < 9) {
    svGlow(at, 'flare', boom.p, size * (0.75 + 0.3 * out), 1 - age / 9, near * 0.99)
    svStar(at, boom.p, size * 0.5 * (1 - age / 14), 1 - age / 9, near * 0.98, false)
  }
  boom.dust.forEach(d => {
    const p = [boom.p[0] + d.way[0] * out, boom.p[1] + d.way[1] * out - 1.3 * t * t, boom.p[2] + d.way[2] * out]
    svStar(at, p, d.size * (1 - t * t) * (1 + 0.45 * Math.sin(age * 1.1 + d.beat)), 1 - t * t, near, d.blue)
  })
}

// Strips of plain colour, in both ways of mixing.
function sxStrips(at, flat, buffer, partial) {
  sxArcs.forEach(arc => sxDrawArc(at, flat, buffer, arc, partial))
  sxBooms.forEach(boom => sxDrawBoom(at, flat, buffer, boom, partial))
}

function sxDraw(event) {
  const mc = SV_MC.getInstance()
  if (!mc.level || Object.keys(sxBlades).length + sxArcs.length + sxSeeds.length + sxBooms.length === 0) return
  const eye = event.getCamera().getPosition()
  const buffers = mc.renderBuffers().bufferSource()
  const at = { pose: event.getPoseStack(), level: mc.level, x: eye.x(), y: eye.y(), z: eye.z() }
  const partial = event.getPartialTick()
  Object.keys(sxBlades).forEach(id => sxDrawBlade(at, buffers, id, partial))
  sxStrips(at, buffers.getBuffer(SV_TYPES.debugQuads()), null, partial)
  buffers.endBatch(SV_TYPES.debugQuads())
  sxStrips(at, null, buffers.getBuffer(SV_TYPES.lightning()), partial)
  buffers.endBatch(SV_TYPES.lightning())
  sxSeeds.forEach(seed => sxDrawSeed(at, seed, partial))
  sxBooms.forEach(boom => sxGlowBoom(at, boom, partial))
  svFlush(at, buffers)
}

global.EG_BLADE_DRAW = event => { if (SV_STAGE.equals(event.getStage())) svTry(() => sxDraw(event)) }

// ---- the camera: a jolt when it lands
function sxCamera(event) {
  if (sxShake < 0.05) return
  const t = svClock + event.getPartialTick()
  event.setRoll(event.getRoll() + Math.sin(t * 2.9) * sxShake)
  event.setPitch(event.getPitch() + Math.sin(t * 3.7 + 1) * sxShake * 0.6)
}

global.EG_BLADE_CAMERA = event => svTry(() => sxCamera(event))

// ---- news and time
function sxCutAt(id, k) {
  const player = SV_MC.getInstance().level.getEntity(Number(id))
  if (!player) return
  const frame = sxFrame(player, 1)
  const first = k === 0
  frame.from = first ? SX_TURN.before : SX_TURN.low[0] - 10
  frame.to = first ? SX_TURN.low[0] : SX_TURN.back[0]
  frame.tilt = first ? SX_TURN.low[1] : SX_TURN.back[1]
  frame.side = first ? 1 : -1
  frame.born = svClock
  frame.tone = sxLook(player).tone
  sxArcs.push(frame)
}

function sxStruck(ids) {
  const level = SV_MC.getInstance().level
  ids.forEach(id => {
    const p = tdMiddle(id, 1)
    if (!p) return
    level.spawnParticles(TD_VIOLET, true, p[0], p[1], p[2], 0.25, 0.4, 0.25, 8, 0.2)
    level.spawnParticles('minecraft:electric_spark', true, p[0], p[1], p[2], 0.2, 0.3, 0.2, 8, 0.6)
  })
}

function sxGoOff(p, stars, wide, mine) {
  sxBooms.push({ p: p, born: svClock, stars: stars, wide: wide, dust: sxDust(stars), streaks: sxStreaks(stars) })
  if (mine) sxShake = Math.max(sxShake, 1.8)
}

function sxNews(mc, data) {
  const op = String(data.getString('op'))
  const from = data.getInt('from')
  const mine = from === mc.player.getId()
  const player = mc.level.getEntity(from)
  if (op === 'blade') {
    sxBlades[from] = { born: svClock, cut: -1, gone: -1 }
    if (player) sxPose(player, 'element_blade')
  }
  if (op === 'cut' && sxBlades[from]) sxBlades[from].cut = svClock
  if (op === 'sheathe' && sxBlades[from]) sxBlades[from].gone = svClock
  if (op === 'struck') {
    sxStruck(String(data.getString('ids')).split(',').map(n => Number(n)))
    if (mine) sxShake = 2.6
  }
  if (op === 'seed') sxSeeds.push({ to: data.getInt('to'), stars: data.getInt('stars'), born: svClock, p: null, wide: 0.6, high: 1.6 })
  if (op === 'boom') sxGoOff([data.getDouble('x'), data.getDouble('y'), data.getDouble('z')], data.getInt('stars'), data.getDouble('wide'), mine)
}

function sxTickBlade(id) {
  const blade = sxBlades[id]
  const age = svClock - blade.cut
  if (blade.cut >= 0) SX.cuts.forEach((tick, k) => { if (age === tick - 1) sxCutAt(id, k) })
  if (blade.gone >= 0 ? svClock - blade.gone <= SX_AWAY : svClock - blade.born <= 200) return
  delete sxBlades[id]
  const player = SV_MC.getInstance().level.getEntity(Number(id))
  if (player) sxPose(player, '')
}

function sxTick(mc) {
  Object.keys(sxBlades).forEach(id => sxTickBlade(id))
  sxArcs = sxArcs.filter(arc => svClock - arc.born < SX_ARC)
  sxSeeds = sxSeeds.filter(seed => svClock - seed.born < SX.bloom)
  sxBooms = sxBooms.filter(boom => svClock - boom.born < SX_BOOM)
  sxShake *= 0.72
  global.EG_BLADE_HIDES = !!sxBlades[mc.player.getId()]
  if (sxHeld && (mc.screen || !mc.player.isAlive())) sxAsk(mc, false)
}

NetworkEvents.dataReceived('egsf_star', event => svTry(() => sxNews(SV_MC.getInstance(), event.data)))

ClientEvents.tick(event => { if (event.player && event.player.level) svTry(() => sxTick(SV_MC.getInstance())) })
