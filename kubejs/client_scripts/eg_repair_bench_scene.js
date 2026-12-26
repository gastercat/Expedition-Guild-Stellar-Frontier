// Expedition Guild: the repair bench's scene on the client
//
// docs/design/11_EGSF_Guild_Arsenal.md §10.
// server_scripts/eg_guild_repair.js tells every client near who repairs where.
// The repair is done by then: this only shows it, so leaving early costs
// nothing.
// - Everybody near sees the player hammer (player_animation/repair_hammer.json)
//   with a hammer in hand. It is put there for the moment the player is drawn
//   and taken away right after; the real inventory never changes.
// - The player's own camera goes to the bench and back, black bars come in, and
//   they step up to the bench. In first person it looks down at the weapon, in
//   third person over the shoulder.
// - Walking, jumping, being hurt or opening a screen ends it.
//
// The camera: ComputeCameraAngles fires after vanilla has placed it. Camera#move
// is protected in vanilla; Ice and Fire CE and L_Ender's Cataclysm open it with
// their access transformers (m_90568_, META-INF/accesstransformer.cfg). Without
// them only the angles change. It moves along the camera's own axes, so the way
// in the world is projected onto them.
//
// Numbers of the bench and the blows: scripts/art/build_repair_scene.py.

const BS_ACCESS = Java.loadClass('dev.kosmx.playerAnim.minecraftApi.PlayerAnimationAccess')
const BS_REGISTRY = Java.loadClass('dev.kosmx.playerAnim.minecraftApi.PlayerAnimationRegistry')
const BS_LAYER = Java.loadClass('dev.kosmx.playerAnim.api.layered.ModifierLayer')
const BS_PLAYER = Java.loadClass('dev.kosmx.playerAnim.api.layered.KeyframeAnimationPlayer')
const BS_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const BS_FP_MODE = Java.loadClass('dev.kosmx.playerAnim.api.firstPerson.FirstPersonMode')
const BS_FP_CONFIG = Java.loadClass('dev.kosmx.playerAnim.api.firstPerson.FirstPersonConfiguration')
const BS_WEAK = Java.loadClass('java.util.WeakHashMap')
const BS_VEC3 = Java.loadClass('net.minecraft.world.phys.Vec3')
const BS_MINECRAFT = Java.loadClass('net.minecraft.client.Minecraft')
const BS_PRIORITY = 2200          // above the skills (eg_vanguard_forms_pose.js)
const BS_TICKS = 32               // how long the camera stays
const BS_STEP = 1 / 8             // of the way to the bench, a tick
const BS_FREE = 6                 // no leaving in the first ticks: the keys may still be down
const BS_RAD = 57.29577951
// From the bench's middle: back towards the player, to their right, up. eye and
// what it looks at.
const BS_FIRST = { eye: [0.62, 0, 1.42], look: [0.18, 0, 0.74] }
const BS_THIRD = { eye: [1.35, 0.8, 1.85], look: [0.3, 0, 0.95] }
// What differs between benches: where the player stands and how high they look,
// the two views, and bars. left(player) is called when a scene ends, leaving(player)
// says that it should. The transform bench has its own in
// eg_transform_bench_scene.js. still: only the camera goes, the player stays
// where they are and may have a screen open (eg_shop_scene.js).
const BS_REPAIR = { stand: 0.95, face: 0.7, first: BS_FIRST, third: BS_THIRD, bars: true }

const bsLayers = new BS_WEAK()    // by animation stack: see eg_vanguard_forms_pose.js
const bsScenes = {}               // entity id -> tick its hammering ends
const bsMe = { kind: BS_REPAIR, until: 0, since: 0, bench: null, now: 0, before: 0 }
const bsHand = { player: null, slot: 0, stack: null }
let bsHammer = null
let bsTime = 0
const bsLogged = {}

function bsGuard(label, action) {
  try {
    action()
  } catch (e) {
    if (bsLogged[label]) return
    bsLogged[label] = true
    console.error(`[eg_repair_bench_scene] ${label}: ${e}`)
  }
}

// ---- the hammering
function bsPlay(player, on) {
  const stack = BS_ACCESS.getPlayerAnimLayer(player)
  let layer = bsLayers.get(stack)
  if (!layer) {
    if (!on) return
    layer = new BS_LAYER()
    stack.addAnimLayer(BS_PRIORITY, layer)
    bsLayers.put(stack, layer)
  }
  const animation = on ? BS_REGISTRY.getAnimation(new BS_RL('egsf:repair_hammer')) : null
  if (!animation) {
    layer.setAnimation(null)
    return
  }
  const play = new BS_PLAYER(animation)
  play.setFirstPersonMode(BS_FP_MODE.THIRD_PERSON_MODEL)
  play.setFirstPersonConfiguration(new BS_FP_CONFIG(true, true, true, false))
  layer.setAnimation(play)
}

function bsStart(event) {
  const me = event.player
  const caster = me ? me.level.getEntity(event.data.getInt('id')) : null
  if (!caster || !caster.isPlayer()) return
  const time = Number(me.level.getTime())
  bsScenes[caster.getId()] = time + BS_TICKS
  bsPlay(caster, true)
  if (caster.getId() === me.getId()) bsEnter(me, BS_REPAIR, event.data, BS_TICKS)
}

// data: the block's x, y, z and the side (dx, dz) the player stands on.
function bsEnter(player, kind, data, ticks) {
  const time = Number(player.level.getTime())
  if (bsMe.until > time && bsMe.kind !== kind) bsStop(player)
  bsMe.kind = kind
  bsMe.until = time + ticks
  bsMe.since = time
  bsMe.bench = { x: data.getInt('x') + 0.5, y: data.getInt('y'), z: data.getInt('z') + 0.5, dx: data.getInt('dx'), dz: data.getInt('dz') }
}

function bsStop(player) {
  bsMe.until = 0
  if (bsMe.kind.left) bsMe.kind.left(player)
  delete bsScenes[player.getId()]
  bsPlay(player, false)
}

// A point given as [back, right, up] from the bench, in the world. (dx, dz)
// points from the bench to the player, whose right hand is at (dz, -dx).
function bsPoint(bench, at) {
  return [bench.x + bench.dx * at[0] + bench.dz * at[1], bench.y + at[2], bench.z + bench.dz * at[0] - bench.dx * at[1]]
}

// Yaw and pitch from one point to another.
function bsAngles(from, to) {
  const x = to[0] - from[0]
  const y = to[1] - from[1]
  const z = to[2] - from[2]
  return [Math.atan2(-x, z) * BS_RAD, -Math.atan2(y, Math.sqrt(x * x + z * z)) * BS_RAD]
}

function bsTurn(from, to, k) {
  return from + ((to - from) % 360 + 540) % 360 * k - 180 * k
}

// Steps up to the bench and faces it. Moved by speed, so walls still count.
function bsStepUp(player, time) {
  const spot = bsPoint(bsMe.bench, [bsMe.kind.stand, 0, 0])
  const x = spot[0] - player.getX()
  const z = spot[2] - player.getZ()
  if (time - bsMe.since < 10 && x * x + z * z > 0.0025) player.setDeltaMovement(new BS_VEC3(x * 0.35, player.getDeltaMovement().y(), z * 0.35))
  const face = bsAngles([player.getX(), player.getEyeY(), player.getZ()], bsPoint(bsMe.bench, [0, 0, bsMe.kind.face]))
  player.setYaw(bsTurn(player.getYaw(), face[0], 0.4))
  player.setPitch(player.getPitch() + (face[1] - player.getPitch()) * 0.4)
}

function bsLeaving(player, time) {
  if (bsMe.kind.leaving && bsMe.kind.leaving(player)) return true
  if (!player.isAlive() || player.hurtTime > 0 || (BS_MINECRAFT.getInstance().screen && !bsMe.kind.still)) return true
  const x = bsMe.bench.x - player.getX()
  const z = bsMe.bench.z - player.getZ()
  if (x * x + z * z > 25) return true
  const input = player.input
  return time - bsMe.since > BS_FREE && (input.forwardImpulse !== 0 || input.leftImpulse !== 0 || input.jumping)
}

function bsTick(player) {
  const time = Number(player.level.getTime())
  bsTime = time
  bsGiveBack()
  Object.keys(bsScenes).forEach(id => { if (bsScenes[id] <= time) delete bsScenes[id] })
  if (bsMe.until > time) {
    if (bsLeaving(player, time)) bsStop(player)
    else if (!bsMe.kind.still) bsStepUp(player, time)
  }
  const busy = bsMe.until > time
  global.EG_BENCH_BUSY = busy
  bsMe.before = bsMe.now
  bsMe.now = Math.max(0, Math.min(1, bsMe.now + (busy ? BS_STEP : -BS_STEP)))
}

// ---- the camera
// 0 the player's own view, 1 the bench.
function bsShare(partial) {
  const k = bsMe.before + (bsMe.now - bsMe.before) * partial
  return k * k * (3 - 2 * k)
}

function bsCamera(event) {
  if (!bsMe.bench || (bsMe.now === 0 && bsMe.before === 0)) return
  const k = bsShare(event.getPartialTick())
  const camera = event.getCamera()
  const view = BS_MINECRAFT.getInstance().options.getCameraType().isFirstPerson() ? bsMe.kind.first : bsMe.kind.third
  const eye = bsPoint(bsMe.bench, view.eye)
  const face = bsAngles(eye, bsPoint(bsMe.bench, view.look))
  event.setYaw(bsTurn(event.getYaw(), face[0], k))
  event.setPitch(event.getPitch() + (face[1] - event.getPitch()) * k)
  const at = camera.getPosition()
  const way = [(eye[0] - at.x()) * k, (eye[1] - at.y()) * k, (eye[2] - at.z()) * k]
  camera.move(bsAlong(way, camera.getLookVector()), bsAlong(way, camera.getUpVector()), bsAlong(way, camera.getLeftVector()))
}

function bsAlong(way, axis) {
  return way[0] * axis.x() + way[1] * axis.y() + way[2] * axis.z()
}

// ---- the hammer in hand, only while the player is drawn
function bsSwap(player, before) {
  if (!before) return bsGiveBack()
  if (!bsScenes[player.getId()]) return
  bsGiveBack()
  if (!bsHammer) bsHammer = Item.of('egsf:repair_hammer')
  const inventory = player.getInventory()
  const slot = inventory.selected
  bsHand.stack = inventory.getItem(slot)
  bsHand.slot = slot
  bsHand.player = player
  inventory.setItem(slot, bsHammer)
}

// Also every tick, should another mod cancel the drawing in between.
function bsGiveBack() {
  if (!bsHand.player) return
  bsHand.player.getInventory().setItem(bsHand.slot, bsHand.stack)
  bsHand.player = null
  bsHand.stack = null
}

// ---- the black bars
function bsBars(graphics) {
  if (!bsMe.kind.bars || (bsMe.now === 0 && bsMe.before === 0)) return
  const window = BS_MINECRAFT.getInstance().getWindow()
  const wide = window.getGuiScaledWidth()
  const high = window.getGuiScaledHeight()
  const bar = Math.round(high * 0.11 * bsShare(BS_MINECRAFT.getInstance().getFrameTime()))
  if (bar <= 0) return
  graphics.fill(0, 0, wide, bar, -16777216)
  graphics.fill(0, high - bar, wide, high, -16777216)
}

global.EG_BENCH_CAMERA = event => bsGuard('camera', () => bsCamera(event))
global.EG_BENCH_HAMMER = (player, before) => bsGuard('hammer', () => bsSwap(player, before))
global.EG_BENCH_BARS = graphics => bsGuard('bars', () => bsBars(graphics))
ClientEvents.tick(event => {
  if (event.player) bsGuard('tick', () => bsTick(event.player))
})
NetworkEvents.dataReceived('egsf_repair_scene', event => bsGuard('start', () => bsStart(event)))
