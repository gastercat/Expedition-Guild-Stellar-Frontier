// Expedition Guild: the rocket on the pad, as it is seen
//
// docs/design/12_EGSF_Chapter_Content.md §3 "火箭組裝台". server_scripts/eg_rocket_stand.js
// says which parts are in (egsf_rocket_stand). A part that is new flies to its place on its
// own clock, so several can be under way at once. When the static fire is over the stand is
// gone and Ad Astra's tier_1_rocket is there: its own texture is clear and our model is
// drawn where it is. The legs leave with it and slide up into the hull (RK_GEAR).
//
// The pilot: Ad Astra seats them at the engine and the seat is a private final record, out
// of a script's reach. So only the eye goes up to the cabin (RK_EYE) and the body is not
// drawn; the hitbox stays below.
//
// Drawing: renderStatic, BM_*: eg_broken_staff_model.js. The camera is moved along its own
// axes as in eg_repair_bench_scene.js (bsAlong). Client scripts share one scope.
// JEIEvents.information addItem: kubejs-forge-2001.6.5 (javap), first use.
// Particles: ClientLevelKJS#spawnParticles with count 0 is position, then velocity.

const RK_TYPES = Java.loadClass('net.minecraft.core.particles.ParticleTypes')
const RK_REGISTRY = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
const RK_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const RK_SHIP_TYPE = 'ad_astra:tier_1_rocket'
const RK_TICKS = 28                 // a part's way to its place
const RK_FORGET = 120               // ticks without word from the server
const RK_FAR = 160
const RK_EYE = { up: 9.1, back: 0.75 }          // of the pilot, from the foot of the rocket
const RK_BELLS = [-1.075, 0, 1.075]          // across, in blocks: BELLS in scripts/art/build_lifting_body.py
const RK_THIRD = { up: 4.2, away: 3 }
const RK_GEAR = { wait: 14, ticks: 34, up: 1.36 }        // ticks after the launch, ticks it takes, blocks
const RK_YAWS = { north: 180, south: 0, west: 90, east: -90 }
// Where a part comes from, in blocks: [to its right, up, forward from the belly].
const RK_FROM = {
  engine: [0, 7, 0], hull_1: [0, 7, 0], bay_rp1: [0, 8, 0], bay_lox: [0, 8, 0], hull_2: [-6, 0, 0], hull_3: [6, 0, 0], hull_4: [0, 7, 0],
  circuit: [0, 0, -2], tiles: [0, 0, 5], nose: [0, 6, 0], wing_right: [5, 0, 0], wing_left: [-5, 0, 0], fin_right: [0, 0, -4], fin_left: [0, 0, -4]
}
const RK_JOINT = { engine: 0.4, hull_1: 1.4, bay_rp1: 2.6, bay_lox: 5.6, hull_2: 5, hull_3: 5, hull_4: 7.8, circuit: 9, tiles: 4, nose: 10.3, wing_right: 2.5, wing_left: 2.5, fin_right: 2.6, fin_left: 2.6 }
const rkStands = {}                 // key -> { x, y, z, yaw, done, came: [tick a part set out], heard, fire, over, want, desk }
const rkGear = {}                   // rocket's entity id -> tick it left the pad, 0 while it stands
const rkStacks = {}
let rkShips = []                    // rockets near
let rkClock = 0
let rkFlame = null
let rkOff = false

function rkTry(run) {
  if (rkOff) return
  try {
    run()
  } catch (e) {
    rkOff = true
    console.error('[eg_rocket_stand] off: ' + e)
  }
}

function rkStack(model) {
  if (!rkStacks[model]) {
    rkStacks[model] = Item.of('egsf:rocket_part')
    rkStacks[model].getOrCreateTag().putInt('CustomModelData', global.EG_ROCKET_MODELS.indexOf(model) + 1)
  }
  return rkStacks[model]
}

// ---- word from the server
function rkHear(data) {
  const key = String(data.getString('key'))
  const op = String(data.getString('op'))
  const stand = JSON.parse(String(data.getString('stand')))
  const old = rkStands[key]
  if (op === 'gone') {
    delete rkStands[key]
    return
  }
  if (op === 'done') {
    if (old) old.over = rkClock + 40        // until the rocket itself has arrived
    return
  }
  const spot = key.split('|')
  const now = old || { came: [] }
  now.x = stand.pad[0] + 0.5
  now.y = stand.pad[1] + 0.125
  now.z = stand.pad[2] + 0.5
  now.yaw = RK_YAWS[stand.turn]
  now.dim = spot[0]
  now.desk = [Number(spot[1]) + 0.5, Number(spot[2]) + 1.45, Number(spot[3]) + 0.5]
  for (let i = now.came.length; i < stand.done; i++) now.came.push(old || stand.done === 1 ? rkClock : -999)
  now.done = stand.done
  now.heard = rkClock
  now.over = 0
  now.want = stand.done < global.EG_ROCKET_STEPS.length ? global.EG_ROCKET_STEPS[stand.done].item : !stand.rp1 ? 'egsf:rp1_bucket' : !stand.lox ? 'egsf:lox_canister' : null
  if (op === 'fire') now.fire = rkClock + data.getInt('ticks')
  rkStands[key] = now
}

// ---- drawing
function rkPut(at, model, spot, yaw, move) {
  at.pose.pushPose()
  at.pose.translate(spot[0] - at.eye.x(), spot[1] - at.eye.y(), spot[2] - at.eye.z())
  at.pose.mulPose(BM_AXIS.YP.rotationDegrees(180 - yaw))
  if (move) at.pose.translate(move[0], move[1], move[2])
  at.items.renderStatic(rkStack(model), BM_CONTEXT.NONE, at.light, BM_OVERLAY, at.pose, at.buffers, at.level, 0)
  at.pose.popPose()
}

function rkLight(at, spot) { return BM_LEVEL.getLightColor(at.level, BM_POS.containing(spot[0], spot[1] + 12, spot[2])) }

function rkSettled(stand) {
  return stand.came.length === global.EG_ROCKET_STEPS.length && stand.came.every(t => rkClock - t > RK_TICKS)
}

function rkShaken(x, y, z, k) { return [x + (Math.random() - 0.5) * k, y, z + (Math.random() - 0.5) * k] }

function rkDrawStand(at, stand) {
  if (stand.done > 0) rkDrawBuilt(at, stand, rkShaken(stand.x, stand.y, stand.z, stand.fire > rkClock ? 0.02 : 0))
  if (stand.want && !stand.over) rkDrawWant(at, stand)
}

function rkDrawBuilt(at, stand, here) {
  at.light = rkLight(at, here)
  rkPut(at, 'legs', [stand.x, stand.y, stand.z], stand.yaw, null)
  if (rkSettled(stand)) rkPut(at, 'whole', here, stand.yaw, null)
  else stand.came.forEach((t, i) => rkDrawPart(at, global.EG_ROCKET_STEPS[i].model, here, stand.yaw, rkClock + at.partial - t))
}

function rkDrawPart(at, model, spot, yaw, age) {
  const left = Math.pow(1 - Math.max(0, Math.min(1, age / RK_TICKS)), 3)
  const from = RK_FROM[model]
  rkPut(at, model, spot, yaw, left > 0 ? [from[0] * left, from[1] * left, from[2] * left] : null)
}

// What the console asks for next turns over it.
function rkDrawWant(at, stand) {
  const d = stand.desk
  const far = Math.pow(d[0] - at.eye.x(), 2) + Math.pow(d[1] - at.eye.y(), 2) + Math.pow(d[2] - at.eye.z(), 2)
  if (far > 400) return
  if (!rkStacks[stand.want]) rkStacks[stand.want] = Item.of(stand.want)
  const time = rkClock + at.partial
  at.pose.pushPose()
  at.pose.translate(d[0] - at.eye.x(), d[1] + 0.05 * Math.sin(time * 0.08) - at.eye.y(), d[2] - at.eye.z())
  at.pose.mulPose(BM_AXIS.YP.rotationDegrees(time * 2))
  at.items.renderStatic(rkStacks[stand.want], BM_CONTEXT.GROUND, 15728880, BM_OVERLAY, at.pose, at.buffers, at.level, 0)
  at.pose.popPose()
}

function rkDrawShip(at, ship) {
  if (ship.isRemoved()) return
  const p = ship.getPosition(at.partial)
  const yaw = ship.getViewYRot(at.partial)
  const gear = rkGearUp(ship.getId(), at.partial)
  const here = rkShaken(p.x(), p.y(), p.z(), ship.isLaunching() || ship.hasLaunched() ? 0.03 : 0)
  at.light = rkLight(at, here)
  if (gear < 1) rkPut(at, 'legs', here, yaw, gear > 0 ? [0, gear * RK_GEAR.up, 0] : null)
  rkPut(at, 'whole', here, yaw, null)
}

// 0 down, 1 all the way in.
function rkGearUp(id, partial) {
  const left = rkGear[id]
  if (!left) return 0
  const k = Math.max(0, Math.min(1, (rkClock + partial - left - RK_GEAR.wait) / RK_GEAR.ticks))
  return k * k * (3 - 2 * k)
}

function rkDraw(event) {
  const mc = BM_MC.getInstance()
  const keys = Object.keys(rkStands)
  if (!mc.level || !mc.player || (keys.length === 0 && rkShips.length === 0)) return
  const buffers = mc.renderBuffers().bufferSource()
  const at = { pose: event.getPoseStack(), eye: event.getCamera().getPosition(), items: mc.getItemRenderer(), buffers: buffers, level: mc.level, light: 15728640, partial: event.getPartialTick() }
  const dim = String(mc.level.dimension)
  keys.forEach(key => { if (rkStands[key].dim === dim) rkDrawStand(at, rkStands[key]) })
  rkShips.forEach(ship => rkDrawShip(at, ship))
  buffers.endBatch()
}

// ---- every tick
function rkLook(level) {
  const found = []
  level.entitiesForRendering().forEach(e => { if (String(e.getType()) === RK_SHIP_TYPE) found.push(e) })
  rkShips = found
  const seen = {}
  found.forEach(ship => {
    seen[ship.getId()] = true
    if (rkGear[ship.getId()] === undefined) rkGear[ship.getId()] = ship.hasLaunched() ? -999 : 0      // met in flight: already in
    Object.keys(rkStands).forEach(key => { if (rkStands[key].over && Math.abs(rkStands[key].x - ship.getX()) < 1 && Math.abs(rkStands[key].z - ship.getZ()) < 1) delete rkStands[key] })
  })
  Object.keys(rkGear).forEach(id => { if (!seen[id]) delete rkGear[id] })
}

function rkTick(player) {
  rkClock++
  const level = player.level
  const waiting = Object.keys(rkStands).some(key => rkStands[key].over)
  if (rkClock % 10 === 0 || waiting) rkLook(level)
  Object.keys(rkStands).forEach(key => rkTickStand(level, key, rkStands[key]))
  rkShips.forEach(ship => {
    if (ship.isRemoved()) return
    if (ship.isLaunching()) rkSmoke(level, ship.getX(), ship.getY(), ship.getZ(), ship.getYaw(), 3)
    if (ship.hasLaunched() && rkGear[ship.getId()] === 0) rkGear[ship.getId()] = rkClock
    if (ship.hasLaunched()) rkBurn(level, ship.getX(), ship.getY(), ship.getZ(), ship.getYaw(), ship.getDeltaMovement().y() - 0.6, 0)
  })
}

function rkTickStand(level, key, stand) {
  if ((stand.over && rkClock > stand.over) || rkClock - stand.heard > RK_FORGET + 100) {
    delete rkStands[key]
    return
  }
  stand.came.forEach((t, i) => { if (rkClock - t === RK_TICKS - 2) rkSparks(level, stand, global.EG_ROCKET_STEPS[i].model) })
  if (stand.fire > rkClock) {
    rkBurn(level, stand.x, stand.y + 0.15, stand.z, stand.yaw, 0.02, 0.22)
    rkSmoke(level, stand.x, stand.y, stand.z, stand.yaw, 7)
  }
}

function rkSparks(level, stand, model) {
  const r = model === 'nose' || model === 'circuit' ? 0.8 : 2.2
  for (let i = 0; i < 22; i++) {
    let a = i / 22 * 6.283
    level.spawnParticles(RK_TYPES.ELECTRIC_SPARK, true, stand.x + Math.cos(a) * r, stand.y + RK_JOINT[model], stand.z + Math.sin(a) * r, Math.cos(a), 0.3, Math.sin(a), 0, 0.4)
  }
}

// Three flames, one under each bell. In flight Ad Astra draws the middle one, so all of
// ours go to the sides, spread over the way of a tick or they come in puffs.
// out: on the pad the ground turns them aside, to the front and the back.
function rkBurn(level, x, y, z, yaw, down, out) {
  if (!rkFlame) rkFlame = RK_REGISTRY.PARTICLE_TYPE.get(new RK_RL('ad_astra', 'large_flame'))
  const a = yaw / BS_RAD
  for (let i = 0; i < 20; i++) {
    let r = RK_BELLS[out ? i % 3 : i % 2 * 2] + (Math.random() - 0.5) * 0.45
    let low = out ? 0 : Math.random() * 2
    let deep = (Math.random() - 0.5) * 0.45
    let side = i % 2 ? out : -out
    level.spawnParticles(rkFlame, true, x + Math.cos(a) * r - Math.sin(a) * deep, y - low, z + Math.sin(a) * r + Math.cos(a) * deep, -Math.sin(a) * side + (Math.random() - 0.5) * 0.04, down, Math.cos(a) * side + (Math.random() - 0.5) * 0.04, 0, 1)
  }
}

function rkSmoke(level, x, y, z, yaw, count) {
  for (let i = 0; i < count; i++) {
    let a = Math.random() * 6.283
    let v = 0.25 + Math.random() * 0.35
    level.spawnParticles(i % 3 === 0 ? RK_TYPES.CAMPFIRE_COSY_SMOKE : RK_TYPES.CLOUD, true, x + Math.cos(a) * 2, y + 0.1, z + Math.sin(a) * 2, Math.cos(a), 0.08, Math.sin(a), 0, i % 3 === 0 ? v * 0.4 : v)
  }
}

// ---- the pilot
function rkAboard(player) {
  const ship = player ? player.getVehicle() : null
  return ship && String(ship.getType()) === RK_SHIP_TYPE ? ship : null
}

function rkCamera(event) {
  const mc = BM_MC.getInstance()
  const ship = rkAboard(mc.player)
  if (!ship) return
  const camera = event.getCamera()
  const p = ship.getPosition(event.getPartialTick())
  const at = camera.getPosition()
  if (mc.options.getCameraType().isFirstPerson()) {
    const a = ship.getViewYRot(event.getPartialTick()) / BS_RAD
    rkMove(camera, [p.x() - Math.sin(a) * RK_EYE.back - at.x(), p.y() + RK_EYE.up - at.y(), p.z() + Math.cos(a) * RK_EYE.back - at.z()])
    return
  }
  const look = camera.getLookVector()
  rkMove(camera, [-look.x() * RK_THIRD.away, RK_THIRD.up - look.y() * RK_THIRD.away, -look.z() * RK_THIRD.away])
}

function rkMove(camera, way) {
  camera.move(bsAlong(way, camera.getLookVector()), bsAlong(way, camera.getUpVector()), bsAlong(way, camera.getLeftVector()))
}

NetworkEvents.dataReceived('egsf_rocket_stand', event => {
  rkTry(() => rkHear(event.data))
})
ClientEvents.tick(event => { if (event.player) rkTry(() => rkTick(event.player)) })
global.EG_ROCKET_DRAW = event => { if (BM_STAGE.equals(event.getStage())) rkTry(() => rkDraw(event)) }
global.EG_ROCKET_CAMERA = event => rkTry(() => rkCamera(event))
global.EG_ROCKET_ABOARD = player => !rkOff && rkAboard(player) !== null
JEIEvents.hideItems(event => event.hide('egsf:rocket_part'))
// there is no recipe to look up any more
JEIEvents.information(event => {
  event.addItem('ad_astra:tier_1_rocket', [
    '在發射台上組裝：發射控制台放在發射台旁邊 8 格內，照它的順序拿零件右鍵。',
    '最後放一桶 RP-1 和一瓶液氧，通過靜態點火就完成了。'
  ])
})
