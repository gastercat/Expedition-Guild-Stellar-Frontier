// Expedition Guild: 天穹裁決 · 墜星 as it looks (docs/design/11_EGSF_Guild_Arsenal.md §9)
//
// TaCZ does all that is a gun: drawing it takes 7 seconds (it unfolds), holding
// the button charges for one second and then fires 20 times a second until the
// heat is full, R loads 軌道星核. Its model in tacz/egsf_armory is empty; this
// script draws the cannon instead, every frame, on the shoulder of whoever
// holds it, maids included, and for oneself a floating panel and the numbers
// over whatever is hit.
//
// First person: a thing twice as small and twice as near looks the same. So for
// a close target the whole cannon is drawn small, and its muzzle, 105 blocks
// away at full size, stays in front of the target. In third person it is always
// as large as it is.
//
// The numbers are for show (docs/design/11 §3): 1.6x10^22 is what the panel of
// a satellite would say, the damage itself is in the gun's data. Only
// EgTrueForce really deals it, see startup_scripts/eg_falling_star.js.
//
// It comes out of the circle folded, and is never quite still after that
// (Project Maintainer, 2026-12-24): the barrel comes out like a telescope, tube
// after tube, the wings open like an umbrella. Then gears, pistons, wings and
// two rings round the barrel move all the time, faster while it charges and
// fires. While it is loaded, the magazine under its belly slides out. FL_FOLD
// says when.
//
// The first moment of a shot runs down the barrel: each tube is knocked back
// into the one behind it, the front one first, and springs out again. Put away,
// it folds up backwards into the circle (Project Maintainer, 2026-12-24).
//
// Models and sounds: scripts/art/build_falling_star.py --ship. Sources:
// RenderLevelStageEvent as in eg_vanguard_forms_slash.js, renderStatic as in
// eg_guild_figures.js. TaCZ 1.2.0 (javap): IGun,
// IClientPlayerGunOperator#getDataHolder. RenderType.guiOverlay,
// Font#drawInBatch8xOutline: Minecraft 1.20.1. Seen in game 2026-12-24.

const FL_MC = Java.loadClass('net.minecraft.client.Minecraft')
const FL_AXIS = Java.loadClass('com.mojang.math.Axis')
const FL_CONTEXT = Java.loadClass('net.minecraft.world.item.ItemDisplayContext')
const FL_STAGE = Java.loadClass('net.minecraftforge.client.event.RenderLevelStageEvent$Stage')
const FL_LEVEL = Java.loadClass('net.minecraft.client.renderer.LevelRenderer')
const FL_POS = Java.loadClass('net.minecraft.core.BlockPos')
const FL_TYPES = Java.loadClass('net.minecraft.client.renderer.RenderType')
const FL_WORDS = Java.loadClass('net.minecraft.network.chat.Component')
const FL_SOUND = Java.loadClass('net.minecraft.client.resources.sounds.SimpleSoundInstance')
const FL_EVENT = Java.loadClass('net.minecraft.sounds.SoundEvent')
const FL_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const FL_GUN = Java.loadClass('com.tacz.guns.api.item.IGun')
const FL_HANDS = Java.loadClass('com.tacz.guns.api.client.gameplay.IClientPlayerGunOperator')
const FL_GUNS = Java.loadClass('com.tacz.guns.api.TimelessAPI')
const FL_ROOM = Java.loadClass('com.tacz.guns.util.AttachmentDataUtils')
const FL_OPERATOR = Java.loadClass('com.tacz.guns.api.entity.IGunOperator')
const FL_OVERLAY = 655360
const FL_BRIGHT = 15728880

// To try out: these decide how it looks in the hand.
const FL_FEEL = {
  keel: 9.6, half: 4,              // blocks from its axis down to the keel, and half the keel's width: that lies on the right shoulder
  mine: { right: 10.5, up: 2.5, back: 14 },   // in first person instead: under its belly there would be nothing to see
  away: { up: 9, back: 46 },       // and put away in first person: it draws back over the shoulder by this much, out of sight
  show: { right: 42, up: 14, back: -78, turn: 62, from: 88, length: 34 },     // and while it unfolds: in the sky ahead, seen from the side. Then it comes down on the shoulder
  back: 16,                        // how far its middle is behind the one who carries it
  near: 0.6,                       // the muzzle is this far on the way to the target, at most
  sway: 0.07,                      // seconds it lags behind the view
  own: { orb: 1.9, beam: 1.5, hit: 4.5 },   // how much larger the light is for the one who fires: he sees it end on, past his own barrel
  panel: [0.05, -0.37, 1.15]         // right, up, ahead
}
// The two attachments, see server_scripts/eg_falling_star_mods.js: how far and
// wide the light of the prism goes, as FM there; and the wings: blocks per tick
// away from where one aims, that much more in the first shots, and how far down
// one has to look.
const FL_FAN = { range: 50, half: 32, rays: 9 }
const FL_NOZZLE = [14.1, -16.6]     // of a nozzle's mouth: blocks from the axis, and along it
const FL_PUSH = { speed: 0.54, blast: 0.9, down: -0.2, pitch: 11.5 }     // pitch: down again, in degrees
const FL_READY = 141               // ticks to unfold, as in charge_motion.py; draw_time in the gun's data
const FL_AWAY = { from: 106, pace: 3.4 }     // put away: from where in the unfolding it runs backwards, and how many times as fast
// The shot in the barrel: how much of a tube is knocked in, ticks from one tube
// to the next, ticks in and out, and how much narrower it is then, not to
// flicker inside the one behind it.
const FL_KNOCK = { deep: 0.5, wave: 1.1, rise: 1.8, fall: 13, thin: 0.05 }
const FL_FOCUS = 105
const FL_WHEEL = 5.3333
const FL_HINGE = 4.2
// Ticks: [start, length]. Places in blocks, from the shape in build_falling_star.py
// (TUBE): each of the tubes takes step ticks and is long blocks long; before that
// it is thin times as wide, about the middle of its half of the barrel.
const FL_FOLD = {
  out: [18, 16], tubes: 36, step: 7, count: 5, long: 8.4, thin: 0.8, middle: 3.13,
  back: [40, 18], wing: [57, 20], rings: [84, 20], lean: 60, inside: 6, gear: 9.067, ring: [36, 48, 76]
}
const FL_BEAM = 170
const FL_FAR = 230
const FL_HEAT = 120                // as in the gun's data
const FL_CORE = 120                 // shots in one 軌道星核

let flLast = 0
let flAll = {}                     // entity id -> state
let flGoing = []                   // states of those that were put away and are still folding
let fl = null                      // the state of the one being drawn
let flOff = false
const flStacks = {}

function flNew(entity, own) {
  return {
    entity: entity, me: own,
    time: 0,                       // how far it is unfolded, in ticks
    charge: 0,                     // 0 to 1
    burn: 0,                       // ticks the beam has been on
    end: 0,                        // ticks since it went out
    knock: 999,                    // ticks since the shot began
    mods: {},                      // { prism, thrust }: what is mounted
    leaving: false,                // put away: it folds up again
    spin: 0, clock: 0,
    gear: 0, ring: 0,              // degrees they have turned
    vent: 0, load: 0,              // how far the wings hang and the magazine is out, 0 to 1
    own: own,                      // seen in first person
    sway: null,                    // { yaw, pitch }
    far: 0,                        // logarithm of the blocks to the target
    seen: 0, reach: 170,
    shot: 0,                       // when it last fired
    state: null,                   // what the panel says
    loop: null, hum: null          // { sound, next }
  }
}

function flStack(part) {
  if (!flStacks[part]) {
    flStacks[part] = Item.of('egsf:falling_star_part')
    flStacks[part].getOrCreateTag().putInt('CustomModelData', global.EG_FALLING_STAR.parts.indexOf(part) + 1)
  }
  return flStacks[part]
}

function flSmooth(t, start, length) {
  const u = Math.min(1, Math.max(0, (t - start) / length))
  return u * u * (3 - 2 * u)
}

function flSpring(t, start, length) {
  const u = Math.min(1, Math.max(0, (t - start) / length)) - 1
  return 1 + 2.2 * u * u * u + 1.2 * u * u
}

function flNear(a) {
  return ((a % 360) + 540) % 360 - 180
}

// Stereo is as loud everywhere, so far away it has to be played softer.
function flPlay(mc, name, loud) {
  if (!fl.me) loud *= Math.max(0, 0.85 - Math.sqrt(mc.player.distanceToSqr(fl.entity)) / 190)
  if (loud <= 0.02) return null
  const sound = FL_SOUND.forUI(FL_EVENT.createVariableRangeEvent(new FL_RL('egsf', 'falling_star.' + name)), 1, loud)
  mc.getSoundManager().play(sound)
  return sound
}

function flStop(mc, playing) {
  if (playing && playing.sound) mc.getSoundManager().stop(playing.sound)
}

function flHush(mc) {
  flStop(mc, fl.loop)
  flStop(mc, fl.hum)
  fl.loop = null
  fl.hum = null
}

function flHolds(stack) {
  return String(stack.getId()) === 'tacz:modern_kinetic_gun' && stack.nbt && String(stack.nbt.getString('GunId')) === 'egsf:falling_star'
}

// How many cores go into it: four, or more with an affix or a gem for capacity,
// which GunsmithLib adds in here. Only whole ones are ever loaded.
function flCores(stack) {
  const index = FL_GUNS.getCommonGunIndex(new FL_RL(global.EG_FALLING_STAR.gun))
  return index.isPresent() ? Math.max(1, Math.floor(FL_ROOM.getAmmoCountWithAttachment(stack, index.get().getGunData()) / FL_CORE)) : 4
}

// What TaCZ says about the gun, once a frame. How far somebody else has
// charged is not known here; that he fired is (startup_scripts/eg_falling_star.js).
function flAsk(now) {
  const stack = fl.entity.getMainHandItem()
  const gun = FL_GUN.getIGunOrNull(stack)
  const heat = gun.getHeatAmount(stack) / FL_HEAT
  const ammo = gun.getCurrentAmmoCount(stack)
  const locked = gun.isOverheatLocked(stack)
  fl.mods = global.EG_FALLING_STAR.mods(fl.entity)
  if (fl.state && (heat > fl.state.heat + 0.0001 || ammo < fl.state.ammo)) fl.shot = now             // hotter: a shot
  fl.state = {
    heat: heat, locked: locked, ammo: ammo, cores: fl.me ? flCores(stack) : 4,
    charge: fl.me ? Math.max(0, Math.min(1, FL_HANDS.fromLocalPlayer(fl.entity).getDataHolder().chargeProgress / 100)) : 0,
    firing: now - fl.shot < 220 && !(fl.me && locked),
    reload: FL_OPERATOR.fromLivingEntity(fl.entity).getSynReloadState().getStateType().isReloading()
  }
}

function flUnfoldSounds(mc, before) {
  const at = { open: 0, emerge: 18, unfold: 36, wings: 60, spin: 60 }
  Object.keys(at).forEach(name => { if (before <= at[name] && fl.time > at[name]) flPlay(mc, name, 1) })
}

function flAdvance(mc, dt, now) {
  const ticks = dt * 20
  const before = fl.time
  const pace = fl.leaving ? -FL_AWAY.pace : fl.state.firing ? 6 : 1                               // a maid does not wait for it
  fl.time = Math.min(FL_READY, fl.time + ticks * pace)
  if (!fl.leaving) flUnfoldSounds(mc, before)
  if (fl.time >= FL_READY && (!fl.hum || now > fl.hum.next)) fl.hum = { sound: flPlay(mc, 'hum', 0.6), next: now + 6000 }
  fl.charge += (fl.state.charge - fl.charge) * Math.min(1, dt * 14)
  if (fl.state.firing) {
    if (fl.burn === 0 || fl.end > 0) { fl.burn = 0; fl.knock = 0; flPlay(mc, 'strike', 1) }
    if (!fl.loop || now > fl.loop.next) fl.loop = { sound: flPlay(mc, 'burn', 1), next: now + 3000 }
    fl.burn += ticks
    fl.end = 0
  } else if (fl.burn > 0) {
    if (fl.end === 0) { flStop(mc, fl.loop); fl.loop = null; flPlay(mc, 'fade', 1) }
    fl.end += ticks
    if (fl.end > 12) { fl.burn = 0; fl.end = 0 }
  }
  fl.clock += ticks
  fl.knock += ticks
  const busy = Math.max(fl.charge, fl.burn > 0 ? 1 : 0)
  const calm = fl.state.locked ? 0.3 : 1
  fl.gear += ticks * calm * (fl.time < FL_READY ? 7 : 2 + 12 * busy)
  fl.ring += ticks * calm * (3 + 15 * busy)
  fl.vent += ((fl.state.locked ? 1 : 0) - fl.vent) * (1 - Math.exp(-dt * 5))
  fl.load += ((fl.state.reload ? 1 : 0) - fl.load) * (1 - Math.exp(-dt * 4))
  fl.spin += ticks * flSmooth(fl.time, 60, 80) * (fl.state.locked ? 1.5 : 4 + 8 * busy)
}

// The view it follows, a little late; and how far the target is.
function flLook(partial, dt) {
  const player = fl.entity
  const yaw = player.getViewYRot(partial)
  const pitch = player.getViewXRot(partial)
  if (!fl.sway) fl.sway = { yaw: yaw, pitch: pitch }
  const k = 1 - Math.exp(-dt / FL_FEEL.sway)
  fl.sway.yaw = yaw - Math.max(-7, Math.min(7, flNear(yaw - fl.sway.yaw) * (1 - k)))
  fl.sway.pitch = pitch - Math.max(-5, Math.min(5, (pitch - fl.sway.pitch) * (1 - k)))
  const eye = player.getEyePosition(partial)
  fl.seen = Math.max(1.5, Math.sqrt(player.pick(FL_FAR, partial, false).getLocation().distanceToSqr(eye)))
  fl.far = fl.far === 0 ? Math.log(fl.seen) : fl.far + (Math.log(fl.seen) - fl.far) * (1 - Math.exp(-dt / 0.08))
}

// One part. how(pose) puts it in place, seen with the muzzle at +z.
function flPart(at, part, light, how) {
  at.pose.pushPose()
  how(at.pose)
  at.pose.mulPose(FL_AXIS.YP.rotationDegrees(180))
  at.items.renderStatic(flStack(part), FL_CONTEXT.NONE, light, FL_OVERLAY, at.pose, at.buffers, at.level, 0)
  at.pose.popPose()
}

function flAbout(pose, z, sx, sy, sz) {
  pose.translate(0, 0, z)
  pose.scale(sx, sy, sz)
  pose.translate(0, 0, -z)
}

function flStage(name) {
  return flSmooth(fl.time, FL_FOLD[name][0], FL_FOLD[name][1])
}

// How far a wing leans back: shut like an umbrella at first, then breathing.
// They draw together while it charges and are thrown open by the shot.
function flLean(i, t) {
  const open = flSpring(t, FL_FOLD.wing[0] + 3 * i, FL_FOLD.wing[1])
  const fired = fl.burn > 0 ? Math.exp(-fl.burn / 5) * -9 : 0
  return FL_FOLD.lean * (1 - open) + Math.min(1, open) * (2 * Math.sin(fl.clock / 22 + i * 1.047) + 13 * fl.charge * (fl.burn > 0 ? 0 : 1) + fired + 16 * fl.vent)
}

// Turned round an axis across the barrel, at height y and z.
function flTilt(pose, y, z, degrees) {
  pose.translate(0, y, z)
  pose.mulPose(FL_AXIS.XP.rotationDegrees(degrees))
  pose.translate(0, -y, -z)
}

// How far a tube is knocked into the one behind it, in tubes: in at once, out
// again slowly and a little too far.
function flKnock(tube) {
  const t = fl.knock - (FL_FOLD.count - tube) * FL_KNOCK.wave
  if (t <= 0 || t >= FL_KNOCK.rise + FL_KNOCK.fall) return 0
  return FL_KNOCK.deep * (t < FL_KNOCK.rise ? flSmooth(t, 0, FL_KNOCK.rise) : 1 - flSpring(t, FL_KNOCK.rise, FL_KNOCK.fall))
}

function flKnocked(tube) {
  let sum = 0
  for (let k = 1; k <= tube; k++) sum += flKnock(k)
  return sum
}

// How far tube 1 to 5 still has to go, in tubes. The muzzle goes out with the
// last one, and every further tube pushes all before it on.
function flLeft(tube) {
  let left = 0
  for (let k = FL_FOLD.count - tube; k < FL_FOLD.count; k++) left += 1 - flSmooth(fl.time, FL_FOLD.tubes + k * FL_FOLD.step, FL_FOLD.step)
  return left + flKnocked(tube)
}

// Narrow while it slides out of the base, then it snaps to full size.
function flTube(pose, side, tube) {
  const born = FL_FOLD.tubes + (FL_FOLD.count - tube) * FL_FOLD.step
  const wide = (FL_FOLD.thin + (1 - FL_FOLD.thin) * flSpring(fl.time, born + FL_FOLD.step * 0.6, 5)) * (1 - FL_KNOCK.thin * Math.max(0, flKnocked(tube)) / FL_KNOCK.deep)
  pose.translate(0, side * FL_FOLD.middle, -FL_FOLD.long * flLeft(tube))
  pose.scale(wide, wide, 1)
  pose.translate(0, -side * FL_FOLD.middle, 0)
}

function flBarrel(body, side) {
  const k = side > 0 ? 1 : 2
  const still = fl.knock > FL_KNOCK.rise + FL_KNOCK.fall + FL_FOLD.count * FL_KNOCK.wave
  if (still && fl.time > FL_FOLD.tubes + FL_FOLD.count * FL_FOLD.step + 6) return body('barrel_' + k)
  body('rail_' + k)
  body('muzzle_' + k, pose => pose.translate(0, 0, -FL_FOLD.long * flLeft(FL_FOLD.count)))
  for (let i = 1; i <= FL_FOLD.count; i++) flOneTube(body, k, side, i)
}

function flOneTube(body, k, side, i) {
  if (fl.time > FL_FOLD.tubes + (FL_FOLD.count - i) * FL_FOLD.step) body('tube_' + k + '_' + i, pose => flTube(pose, side, i))
}

function flPiston(which) {
  if (fl.burn > 0 && fl.end === 0) return 1.45 * Math.abs(Math.sin(fl.clock * 0.55 + which * 1.5708))
  return 0.4 * (1 + Math.sin(fl.clock / 14 + which * 3.1416)) + 0.6 * fl.charge
}

// Two rings round the barrel, one against the other.
function flRing(pose, which) {
  const out = flStage('rings')
  const wave = fl.burn > 0 ? 3 * Math.sin(fl.clock * 0.6 - which * 1.6) : 1.6 * Math.sin(fl.clock / 26 + which * 2)
  const size = Math.max(0.01, out)
  pose.translate(0, 0, FL_FOLD.ring[0] + (FL_FOLD.ring[which] - FL_FOLD.ring[0]) * out + (wave + 5 * fl.charge - FL_FOLD.long * flKnocked(which === 1 ? 1 : 4)) * out)
  pose.scale(size, size, size)
  pose.mulPose(FL_AXIS.ZP.rotationDegrees(which === 1 ? fl.ring : -fl.ring * 0.8))
}

function flWing(pose, i, t, size, back) {
  const a = 60 * i - 30
  pose.translate(0, 0, back)
  pose.scale(size, size, size)
  pose.mulPose(FL_AXIS.ZP.rotationDegrees(fl.spin + a))
  pose.translate(FL_HINGE, 0, -FL_WHEEL)
  pose.mulPose(FL_AXIS.YP.rotationDegrees(flLean(i, t)))
  pose.translate(-FL_HINGE, 0, FL_WHEEL)
  pose.mulPose(FL_AXIS.ZP.rotationDegrees(-a))
}

// How far the whole cannon is pushed back while it fires.
function flBack() {
  return -5 * flSmooth(fl.burn, 0, 6) * (1 - flSmooth(fl.end, 0, 12)) + (fl.burn > 0 ? Math.sin(fl.clock * 1.9) * 0.12 : 0)
}

function flSolid(at, light) {
  const t = fl.time
  const size = flSpring(t, FL_FOLD.out[0], FL_FOLD.out[1])
  if (size < 0.02) return
  const back = flBack()
  const behind = back + FL_FOLD.inside * (1 - flStage('back'))
  const body = (part, how) => flPart(at, part, light, pose => { pose.translate(0, 0, back); pose.scale(size, size, size); if (how) how(pose) })
  body('hull')
  flBarrel(body, 1)
  flBarrel(body, -1)
  body('gears', pose => flTilt(pose, 0, FL_FOLD.gear, fl.gear))
  body('scope', pose => pose.translate(0, 0, 0.35 * Math.sin(fl.clock / 17) + 0.8 * fl.charge))
  body('keel', pose => pose.translate(0, 0, 6.5 * fl.load))
  body('piston_1', pose => pose.translate(0, 0, flPiston(0)))
  body('piston_2', pose => pose.translate(0, 0, flPiston(1)))
  if (flStage('rings') > 0.02) {
    body('ring_1', pose => flRing(pose, 1))
    body('ring_2', pose => flRing(pose, 2))
  }
  flPart(at, 'turn', light, pose => { pose.translate(0, 0, behind); pose.scale(size, size, size); pose.mulPose(FL_AXIS.ZP.rotationDegrees(fl.spin)) })
  for (let i = 1; i <= 6; i++) flOneWing(at, light, i, t, size, behind)
  flPrism(at, light)
  const orb = flOrb()
  if (orb > 0.02) flPart(at, 'orb', FL_BRIGHT, pose => flAbout(pose, FL_FOCUS, orb, orb, orb))
  const wide = flWide()
  if (wide > 0.02) flPart(at, 'beam_core', FL_BRIGHT, pose => flAbout(pose, FL_FOCUS, wide, wide, fl.reach / FL_BEAM))
}

function flOneWing(at, light, i, t, size, back) {
  flPart(at, 'wing_' + i, light, pose => flWing(pose, i, t, size, back))
  if (fl.mods.thrust) flPart(at, 'kit_' + i, light, pose => flWing(pose, i, t, size, back))
}

// The prism floats round the ball at the muzzle.
function flPrism(at, light) {
  const out = flSpring(fl.time, FL_FOLD.rings[0], FL_FOLD.rings[1])
  if (!fl.mods.prism || out < 0.02) return
  const size = out * (1 + (fl.burn > 0 ? 0.05 * Math.sin(fl.clock * 1.3) : 0) - 0.12 * fl.charge)
  flPart(at, 'prism', light, pose => {
    flAbout(pose, FL_FOCUS, size, size, size)
    pose.translate(0, 0, FL_FOCUS)
    pose.mulPose(FL_AXIS.ZP.rotationDegrees(-fl.ring * 0.35))
  })
}

// Fire out of the nozzles while the wings push. Where they are: NOZZLE in
// build_falling_star.py.
function flFlame(at, i, back) {
  const turn = 60 * i - 30
  const a = turn * 0.0174533
  const wide = 0.3 + 0.08 * Math.sin(fl.clock * 2.1 + i)
  flPart(at, 'beam_glow', FL_BRIGHT, pose => {
    flWing(pose, i, fl.time, 1, back)
    pose.translate(FL_NOZZLE[0] * Math.cos(a), FL_NOZZLE[0] * Math.sin(a), FL_NOZZLE[1])
    pose.mulPose(FL_AXIS.ZP.rotationDegrees(turn))
    pose.mulPose(FL_AXIS.YP.rotationDegrees(180 + 18))              // back, and with the lean of the wing
    pose.translate(0, 0, -FL_FOCUS)
    flAbout(pose, FL_FOCUS, wide, wide, 0.09 + 0.02 * Math.sin(fl.clock * 1.6 + i * 2))
  })
}

function flWide() {
  if (fl.burn <= 0 || fl.mods.prism) return 0
  return (fl.own ? FL_FEEL.own.beam : 1) * (1.35 - 0.35 * flSmooth(fl.burn, 0, 6) + 0.05 * Math.sin(fl.clock * 1.05)) * (1 - flSmooth(fl.end, 0, 12)) * flSmooth(fl.burn, 0, 1.5)
}

function flOrb() {
  if (fl.burn > 0) return (fl.own ? FL_FEEL.own.orb : 1) * (1.5 * (1 - flSmooth(fl.end, 0, 12)) + 0.06 * Math.sin(fl.clock * 0.9))
  return (0.25 * flSmooth(fl.time, 120, 21) + 0.85 * fl.charge) * (fl.own ? 1.4 : 1)
}

function flGlass(at) {
  const t = fl.time
  const b = FL_BRIGHT
  const circle = (part, start, speed) => {
    const s = flSpring(t, start, 18)
    if (s > 0.02) flPart(at, part, b, pose => { flAbout(pose, -14.5, s, s, s); pose.mulPose(FL_AXIS.ZP.rotationDegrees(speed * fl.clock)) })
  }
  circle('outer', 0, 0)
  circle('inner', 6, -3)
  circle('orbits', 10, 6)
  const flow = flSmooth(t, 99, 36)
  if (flow > 0.02) flPart(at, 'flow', b, pose => flAbout(pose, 36.5, 1, 1, flow))
  const orb = flOrb()
  const gather = fl.burn > 0 ? 0 : fl.charge
  if (gather > 0.02) flPart(at, 'gather', b, pose => flAbout(pose, FL_FOCUS, gather, gather, gather))
  if (orb > 0.02) flPart(at, 'halo', b, pose => flAbout(pose, FL_FOCUS, orb, orb, orb))
  if (fl.mods.thrust && fl.burn > 0 && fl.end === 0 && fl.sway && fl.sway.pitch > FL_PUSH.pitch) for (let i = 1; i <= 6; i++) flFlame(at, i, flBack())
  const wide = flWide()
  const long = fl.reach / FL_BEAM
  const end = (fl.own ? FL_FEEL.own.hit : 1) * (1.5 + 0.2 * Math.sin(fl.clock * 1.3))
  const ring = 0.3 + 3.4 * flSmooth(fl.burn, 0, 21)
  if (wide > 0.02) {
    flPart(at, 'beam', b, pose => flAbout(pose, FL_FOCUS, wide, wide, long))
    flPart(at, 'beam_glow', b, pose => flAbout(pose, FL_FOCUS, wide, wide, long))
    flPart(at, 'halo', b, pose => { pose.translate(0, 0, fl.reach); flAbout(pose, FL_FOCUS, end, end, end) })
  }
  if (fl.burn > 0 && fl.burn < 24) {
    flPart(at, 'shock', b, pose => { pose.translate(0, 0, 26 * flSmooth(fl.burn, 0, 24)); flAbout(pose, FL_FOCUS, ring, ring, ring) })
  }
  const rays = flSpring(t, 12, 24)
  if (rays > 0.02) flPart(at, 'rays', b, pose => { flAbout(pose, -16, rays, rays, rays); pose.mulPose(FL_AXIS.ZP.rotationDegrees(3 * fl.clock)) })
}

// The panel: right-handed pixels, x to the right, y down, the middle of it at 0, 0.
// Colours from 0 to 1: Rhino takes vertex colours as fractions, whole numbers too.
function flBox(at, x0, y0, x1, y1, r, g, b, a) {
  const m = at.pose.last().pose()
  const v = at.buffers.getBuffer(FL_TYPES.guiOverlay())
  v.vertex(m, x0, y1, 0).color(r, g, b, a).endVertex()
  v.vertex(m, x1, y1, 0).color(r, g, b, a).endVertex()
  v.vertex(m, x1, y0, 0).color(r, g, b, a).endVertex()
  v.vertex(m, x0, y0, 0).color(r, g, b, a).endVertex()
}

function flText(at, text, x, y, size, color) {
  at.pose.pushPose()
  at.pose.translate(x, y, 0)
  at.pose.scale(size, size, 1)
  // as on a glowing sign. Not drawInBatch: Rhino cannot tell its versions apart
  at.font.drawInBatch8xOutline(FL_WORDS.literal(text).getVisualOrderText(), 0, 0, color, 0xFF1A0B2A | 0, at.pose.last().pose(), at.buffers, FL_BRIGHT)
  at.pose.popPose()
}

function flWords() {
  if (fl.time < FL_READY) return ['展開中 ' + Math.floor(fl.time / FL_READY * 100) + '%', 0xFFFFC46A | 0]
  if (fl.state.locked) return ['過熱 強制冷卻', 0xFFFF5A5A | 0]
  if (fl.state.reload) return ['裝填星核', 0xFF7AD7FF | 0]
  if (fl.state.ammo <= 0) return ['星核耗盡 按 R', 0xFFFF5A5A | 0]
  if (fl.burn > 0 && fl.end === 0) return ['照射中', 0xFFFF9DEB | 0]
  if (fl.state.charge > 0.02) return ['聚能 ' + Math.floor(fl.state.charge * 100) + '%', 0xFFFFC46A | 0]
  return ['待命', 0xFFFFFFFF | 0]
}

function flPanel(at) {
  const seen = flSmooth(fl.time, 4, 14)
  if (seen < 0.02) return
  const words = flWords()
  const hot = Math.max(0, Math.min(1, fl.state.heat))
  const blink = fl.state.locked && Math.floor(fl.clock / 5) % 2 === 0
  const energy = Math.max(0, fl.state.ammo) / FL_CORE
  const cells = Math.max(fl.state.cores, Math.ceil(energy))
  const step = 110.4 / cells
  const cell = step - Math.min(3, step * 0.25)
  at.pose.pushPose()
  at.pose.translate(-FL_FEEL.panel[0], FL_FEEL.panel[1] + Math.sin(fl.clock / 22) * 0.004, FL_FEEL.panel[2])
  at.pose.mulPose(FL_AXIS.YP.rotationDegrees(-8))
  at.pose.mulPose(FL_AXIS.XP.rotationDegrees(14))
  at.pose.scale(-0.0052 * seen, -0.0052, 0.0052)
  flBox(at, -62, -30, 62, 31, 0.07, 0.04, 0.12, 0.45)
  flBox(at, -62, -30, 62, -29, 1, 0.77, 0.42, 0.9)
  flBox(at, -62, 30, 62, 31, 1, 0.77, 0.42, 0.45)
  flBox(at, -62, -30, -60, 31, 1, 0.41, 0.78, 0.95)
  for (let i = 0; i < 24; i++) {                                   // heat
    if (i / 24 < hot) flBox(at, -55 + i * 4.6, 7, -51.6 + i * 4.6, 13, 1, blink ? 0.15 : 0.62 - 0.45 * i / 24, blink ? 0.2 : 0.85 - 0.6 * i / 24, 0.95)
    else flBox(at, -55 + i * 4.6, 7, -51.6 + i * 4.6, 13, 1, 1, 1, 0.13)
  }
  for (let i = 0; i < cells; i++) {                                // energy, one cell for each core
    flBox(at, -55 + i * step, 22, -55 + i * step + cell, 25, 1, 1, 1, 0.13)
    flBox(at, -55 + i * step, 22, -55 + i * step + cell * Math.max(0, Math.min(1, energy - i)), 25, 1, 0.77, 0.42, 0.95)
  }
  at.buffers.endBatch(FL_TYPES.guiOverlay())
  flText(at, '天穹裁決 · 墜星', -55, -25, 0.95, 0xFFFFC46A | 0)
  flText(at, fl.seen >= FL_FAR - 1 ? '--- m' : Math.round(fl.seen) + ' m', 34, -24, 0.7, 0xFFD9C8FF | 0)
  flText(at, words[0], -55, -12, 1.35, words[1])
  flText(at, '熱量', -55, 0.2, 0.7, 0xFFB9A6D8 | 0)
  flText(at, '星核 ' + Math.ceil(energy) + ' / ' + cells, -55, 14.8, 0.7, 0xFFB9A6D8 | 0)
  at.buffers.endBatch()
  at.pose.popPose()
}

// The numbers over what it hits: they rise and are gone after FL_NUMBERS.life.
const FL_NUMBERS = { text: '1.6×10²²', life: 900, every: 160, colors: [0xFFFF9DEB | 0, 0xFFFFE66D | 0, 0xFF7AF5DE | 0] }
let flNumbers = []                 // { x, y, z, side, born, color }
let flLastNumber = {}              // entity id -> when its last one came
let flCount = 0

global.EG_FS_HIT = entity => {
  const now = Date.now()
  const id = entity.getId()
  if (flLastNumber[id] && now - flLastNumber[id] < FL_NUMBERS.every) return
  flLastNumber[id] = now
  flCount++
  flNumbers.push({
    x: entity.getX(), y: entity.getY() + entity.getBbHeight() * 0.75, z: entity.getZ(),
    side: (flCount * 0.618 % 1 - 0.5) * 3, born: now, color: FL_NUMBERS.colors[flCount % 3]
  })
}

function flDrawNumber(at, camera, number, now) {
  const age = (now - number.born) / FL_NUMBERS.life
  const eye = camera.getPosition()
  const x = number.x - eye.x()
  const y = number.y - eye.y()
  const z = number.z - eye.z()
  const away = Math.max(4, Math.sqrt(x * x + y * y + z * z))
  // as large to the eye from afar, up to a point; it pops up and shrinks away
  const size = 0.0042 * Math.min(away, 90) * flSpring(age, 0, 0.18) * (1 - flSmooth(age, 0.7, 0.3))
  if (size <= 0.0005) return
  at.pose.pushPose()
  at.pose.translate(x * (1 - 2 / away), y * (1 - 2 / away), z * (1 - 2 / away))      // a little nearer: in front of the light
  at.pose.mulPose(camera.rotation())
  at.pose.scale(-size, -size, size)
  flText(at, FL_NUMBERS.text, -at.font.width(FL_NUMBERS.text) / 2 + number.side * 12, -10 - 26 * age, 1, number.color)
  at.pose.popPose()
}

function flDrawNumbers(at, camera, now) {
  if (flNumbers.length === 0) return
  flNumbers = flNumbers.filter(number => now - number.born < FL_NUMBERS.life)
  flNumbers.forEach(number => flDrawNumber(at, camera, number, now))
  if (flNumbers.length === 0) flLastNumber = {}
  at.buffers.endBatch()
}

// Moves one on by dt. Before anything of it is drawn.
function flStep(mc, partial, dt, now) {
  fl.own = fl.me && mc.options.getCameraType().isFirstPerson()
  if (fl.leaving) fl.state = { heat: 0, locked: false, ammo: 0, cores: 4, charge: 0, firing: false, reload: false }
  else flAsk(now)
  flAdvance(mc, dt, now)
  flLook(partial, dt)
}

function flDraw(mc, event, at, solid) {
  const camera = event.getCamera().getPosition()
  const eye = fl.entity.getEyePosition(event.getPartialTick())
  const pose = at.pose
  const far = Math.max(fl.own ? 0 : 150, Math.min(fl.mods.prism ? FL_FAN.range : 999, Math.exp(fl.far)))         // seen from outside it must not swing across the one who carries it
  const size = fl.own ? Math.max(0.02, Math.min(1, FL_FEEL.near * far / FL_FOCUS)) : 1
  const tall = fl.entity.getBbHeight()
  const show = fl.own && !fl.leaving ? 1 - flSmooth(fl.time, FL_FEEL.show.from, FL_FEEL.show.length) : 0
  const mine = name => FL_FEEL.mine[name] + (FL_FEEL.show[name] - FL_FEEL.mine[name]) * show
  const right = (fl.own ? mine('right') : fl.entity.getBbWidth() * 0.5 + FL_FEEL.half) * size
  const gone = fl.own && fl.leaving ? 1 - flSmooth(fl.time, 0, FL_AWAY.from) : 0
  const up = (fl.own ? mine('up') + FL_FEEL.away.up * gone : tall * 0.8 - fl.entity.getEyeHeight() + FL_FEEL.keel) * size
  const back = (fl.own ? mine('back') + FL_FEEL.away.back * gone : FL_FEEL.back) * size
  const ahead = far + back
  fl.reach = Math.max(2, Math.sqrt(right * right + up * up + ahead * ahead) / size - FL_FOCUS)
  pose.pushPose()
  pose.translate(eye.x() - camera.x(), eye.y() - camera.y(), eye.z() - camera.z())
  pose.mulPose(FL_AXIS.YP.rotationDegrees(-fl.sway.yaw))
  pose.mulPose(FL_AXIS.XP.rotationDegrees(fl.sway.pitch))
  pose.translate(-right, up, -back)
  pose.mulPose(FL_AXIS.YP.rotationDegrees(Math.atan2(right, ahead) * 57.29578))
  pose.mulPose(FL_AXIS.XP.rotationDegrees(Math.atan2(up, ahead) * 57.29578))
  if (show > 0) pose.mulPose(FL_AXIS.YP.rotationDegrees(FL_FEEL.show.turn * show))
  pose.scale(size, size, size)
  if (solid) flSolid(at, FL_LEVEL.getLightColor(mc.level, FL_POS.containing(eye.x(), eye.y(), eye.z())))
  else flGlass(at)
  at.buffers.endBatch()
  pose.popPose()
}

// The prism: a fan of light from where the shooter stands, and waves that run
// out through it.
function flFan(event, at) {
  if (!fl.mods.prism || fl.burn <= 0) return
  const camera = event.getCamera().getPosition()
  const eye = fl.entity.getEyePosition(event.getPartialTick())
  const on = flSmooth(fl.burn, 0, 3) * (1 - flSmooth(fl.end, 0, 12))
  at.pose.pushPose()
  at.pose.translate(eye.x() - camera.x(), eye.y() - camera.y() - 0.9, eye.z() - camera.z())
  at.pose.mulPose(FL_AXIS.YP.rotationDegrees(-fl.sway.yaw))
  at.pose.mulPose(FL_AXIS.XP.rotationDegrees(fl.sway.pitch))
  for (let i = 0; i < FL_FAN.rays; i++) flRay(at, i, on)
  for (let i = 0; i < 3; i++) flWave(at, (fl.burn / 9 + i / 3) % 1, on)
  at.buffers.endBatch()
  at.pose.popPose()
}

function flRay(at, i, on) {
  const side = (i / (FL_FAN.rays - 1) * 2 - 1) * FL_FAN.half
  const wide = on * (0.085 + 0.03 * Math.sin(fl.clock * 1.7 + i * 2.3))
  at.pose.pushPose()
  at.pose.mulPose(FL_AXIS.YP.rotationDegrees(side + 2 * Math.sin(fl.clock * 0.5 + i)))
  at.pose.translate(0, 0, 6 - FL_FOCUS)                            // nearer they would fill the view
  flPart(at, 'beam', FL_BRIGHT, pose => flAbout(pose, FL_FOCUS, wide, wide, (FL_FAN.range - 4) / FL_BEAM))
  flPart(at, 'beam_glow', FL_BRIGHT, pose => flAbout(pose, FL_FOCUS, wide * 1.8, wide * 1.8, (FL_FAN.range - 4) / FL_BEAM))
  at.pose.popPose()
}

function flWave(at, u, on) {
  const size = on * (0.15 + 1.5 * u) * (1 - flSmooth(u, 0.8, 0.2))
  if (size > 0.02) flPart(at, 'shock', FL_BRIGHT, pose => { pose.translate(0, 0, 3 + FL_FAN.range * u - FL_FOCUS); flAbout(pose, FL_FOCUS, size, size * 0.45, size) })
}

// The thrust wings: pushed away from where one aims. Only for oneself: a client
// moves its own player.
let flPushed = { last: 0, shots: 0 }
function flPush(player) {
  const now = Date.now()
  const look = player.getLookAngle()
  flPushed.shots = now - flPushed.last > 400 ? 0 : flPushed.shots + 1
  flPushed.last = now
  if (look.y() > FL_PUSH.down) return
  const speed = FL_PUSH.speed + FL_PUSH.blast * Math.exp(-flPushed.shots / 6)
  player.setMotion(-look.x() * speed, -look.y() * speed, -look.z() * speed)
}

// Those that were put away. Gone when folded, or when their holder is.
function flDrawGoing(mc, event, at, solid, dt, now) {
  if (flGoing.length === 0) return
  if (solid) flGoing = flGoing.filter(one => one.time > 0 && one.entity.isAlive() && mc.level.getEntity(one.entity.getId()) === one.entity)
  for (let i = 0; i < flGoing.length; i++) {
    fl = flGoing[i]
    if (solid) flStep(mc, event.getPartialTick(), dt, now)
    flDraw(mc, event, at, solid)
  }
}

function flFrame(event, solid) {
  const mc = FL_MC.getInstance()
  if (!mc.player || !mc.level) return
  const now = Date.now()
  const dt = Math.min(0.1, Math.max(0, (now - flLast) / 1000))
  const at = { pose: event.getPoseStack(), buffers: mc.renderBuffers().bufferSource(), level: mc.level, items: mc.getItemRenderer(), font: mc.font }
  const ids = Object.keys(flAll)
  if (solid) flLast = now
  for (let i = 0; i < ids.length; i++) {
    fl = flAll[ids[i]]
    if (solid && flHolds(fl.entity.getMainHandItem())) flStep(mc, event.getPartialTick(), dt, now)
    if (fl.state) flDraw(mc, event, at, solid)
    if (fl.state && !solid) flFan(event, at)
  }
  flDrawGoing(mc, event, at, solid, dt, now)
  if (!solid) flDrawNumbers(at, event.getCamera(), now)
  fl = flAll[mc.player.getId()]
  if (solid || !fl || !fl.state) return
  at.pose.pushPose()                                               // the panel hangs in front of the camera, over the shoulder as well
  at.pose.mulPose(FL_AXIS.YP.rotationDegrees(-fl.sway.yaw))
  at.pose.mulPose(FL_AXIS.XP.rotationDegrees(fl.sway.pitch))
  flPanel(at)
  at.pose.popPose()
}

// Who holds one: players, maids, anything alive.
function flLookRound() {
  const mc = FL_MC.getInstance()
  const found = {}
  if (mc.player && mc.level) mc.level.entitiesForRendering().forEach(entity => flNotice(mc, found, entity))
  Object.keys(flAll).forEach(id => {
    if (found[id]) return
    fl = flAll[id]
    flHush(mc)
    if (mc.level && fl.state) flPutAway(mc)
  })
  flAll = found
}

function flPutAway(mc) {
  fl.leaving = true
  fl.time = Math.min(fl.time, FL_AWAY.from)
  if (fl.time > FL_FOLD.tubes) flPlay(mc, 'stow', 1)
  flGoing.push(fl)
}

function flNotice(mc, found, entity) {
  if (!entity.isLiving() || !flHolds(entity.getMainHandItem())) return
  const id = entity.getId()
  if (!flAll[id]) flGoing = flGoing.filter(one => one.entity !== entity)                           // taken out again: it starts anew
  found[id] = flAll[id] && flAll[id].entity === entity ? flAll[id] : flNew(entity, entity === mc.player || id === mc.player.getId())
}

let flTicks = 0
ClientEvents.tick(event => {
  if (flOff || flTicks++ % 4 !== 0) return
  try {
    flLookRound()
  } catch (e) {
    flOff = true
    console.error('[eg_falling_star] off: ' + e)
  }
})

// Somebody fired: from TaCZ's own message, so it is known for others as well.
global.EG_FS_SHOT = entity => {
  const one = flAll[entity.getId()]
  if (!one) return
  one.shot = Date.now()
  if (one.me && one.mods.thrust) flPush(entity)
}

// What the fan has hit, for the numbers.
NetworkEvents.dataReceived('egsf_fs_fan', event => {
  const level = FL_MC.getInstance().level
  String(event.data.getString('ids')).split(',').forEach(id => {
    const mob = level.getEntity(Number(id))
    if (mob) global.EG_FS_HIT(mob)
  })
})

global.EG_FS_DRAW = event => {
  if (flOff) return
  const solid = FL_STAGE.AFTER_ENTITIES.equals(event.getStage())
  if (!solid && !FL_STAGE.AFTER_PARTICLES.equals(event.getStage())) return
  try {
    flFrame(event, solid)
  } catch (e) {
    flOff = true
    console.error('[eg_falling_star] off: ' + e)
  }
}

JEIEvents.hideItems(event => event.hide('egsf:falling_star_part'))
