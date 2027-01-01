// Expedition Guild: the turrets of the outpost, turning, and their lasers
//
// server_scripts/eg_outpost_turrets.js says five times a second which there are and what each aims at ('egsf_turrets'
// { on, guns: "i,x,y,z[,aim x,y,z];..." }), and of every shot where it went ('egsf_turret_shot' { i, side, x, y, z }).
// Turned here, every frame: the yoke round the upright axis, the barrels round TR_PIVOT, the crystal round itself. With
// nothing to shoot at a turret looks about; without power it hangs its head (TR_DOWN) and its crystal is dark.
//
// Places from scripts/art/build_turret.py, in blocks. Drawn as the parts of eg_star_printer.js (spPart, spLine), the
// light of crystal and muzzle: cgGlow (eg_crystal_glow.js).

const TR_PIVOT = 12.65 / 16
const TR_MUZZLE = [2.52 / 16, 0, -12.61 / 16]       // from the pivot; side 1 is the right one
const TR_CRYSTAL = [0, 6.1 / 16, 1.3 / 16]
const TR_KICK = 0.45 / 16
const TR_DOWN = -25
const TR_LIVE = 60
const TR_BEAM = 170                                 // ms a laser is seen
const TR_BLUE = [0.45, 0.95, 1]
const trGuns = {}
let trOn = false
let trHeard = -1000
let trClock = 0
let trDrawn = 0
let trOff = false

NetworkEvents.dataReceived('egsf_turrets', event => {
  trOn = event.data.getBoolean('on')
  trHeard = trClock
  const there = []
  String(event.data.getString('guns')).split(';').filter(words => words).forEach(words => trHear(words.split(',').map(Number), there))
  Object.keys(trGuns).forEach(i => { if (there.indexOf(Number(i)) < 0) delete trGuns[i] })
})
function trHear(n, there) {
  const gun = trGuns[n[0]] || (trGuns[n[0]] = { yaw: 0, lean: TR_DOWN, spin: n[0] * 50, up: 0, shots: [] })
  gun.at = [n[1] + 0.5, n[2], n[3] + 0.5]
  gun.aim = n.length > 4 ? n.slice(4) : null
  there.push(n[0])
}
NetworkEvents.dataReceived('egsf_turret_shot', event => { trShot(event.data) })
function trShot(d) {
  const gun = trGuns[d.getInt('i')]
  if (gun) gun.shots = gun.shots.slice(-3).concat([{ side: d.getInt('side'), to: [d.getDouble('x'), d.getDouble('y'), d.getDouble('z')], born: Date.now() }])
}
ClientEvents.tick(event => { trClock++ })

function trNear(from, to, step) {
  const way = ((to - from) % 360 + 540) % 360 - 180
  return from + Math.max(-step, Math.min(step, way))
}

// A point of the barrels, from the pivot, where it is in the world.
function trPoint(gun, p, kick) {
  const a = gun.yaw * 0.0174532925, b = gun.lean * 0.0174532925
  const z = p[2] + kick
  const y = p[1] * Math.cos(b) - z * Math.sin(b)
  const back = p[1] * Math.sin(b) + z * Math.cos(b)
  return [gun.at[0] + p[0] * Math.cos(a) + back * Math.sin(a), gun.at[1] + TR_PIVOT + y, gun.at[2] - p[0] * Math.sin(a) + back * Math.cos(a)]
}

function trTurn(gun, dt, now) {
  let yaw = gun.yaw, lean = TR_DOWN
  if (trOn && gun.aim) {
    const d = [gun.aim[0] - gun.at[0], gun.aim[1] - gun.at[1] - TR_PIVOT, gun.aim[2] - gun.at[2]]
    yaw = Math.atan2(-d[0], -d[2]) * 57.29578
    lean = Math.atan2(d[1], Math.sqrt(d[0] * d[0] + d[2] * d[2])) * 57.29578
  } else if (trOn) {
    yaw = gun.at[0] * 37 % 360 + 55 * Math.sin(now / 2600 + gun.at[2])
    lean = 4
  }
  gun.yaw = trNear(gun.yaw, yaw, dt * (gun.aim ? 320 : 60))
  gun.lean += Math.max(-dt * 120, Math.min(dt * 120, lean - gun.lean))
  gun.up += ((trOn ? 1 : 0) - gun.up) * Math.min(1, dt * 3)
  gun.spin = (gun.spin + dt * gun.up * (gun.aim ? 220 : 36)) % 360
}

function trKick(gun, now) {
  const last = gun.shots.length > 0 ? now - gun.shots[gun.shots.length - 1].born : 1000
  return last < 260 ? TR_KICK * (1 - last / 260) : 0
}

function trParts(at, gun, kick) {
  const look = trOn ? 'on' : 'off'
  const yaw = gun.yaw, lean = gun.lean
  spPart(at, 'turret_yoke_' + look, gun.at, pose => { pose.mulPose(BM_AXIS.YP.rotationDegrees(yaw)) })
  spPart(at, 'turret_barrel_' + look, [gun.at[0], gun.at[1] + TR_PIVOT, gun.at[2]], pose => {
    pose.mulPose(BM_AXIS.YP.rotationDegrees(yaw))
    pose.mulPose(BM_AXIS.XP.rotationDegrees(lean))
    pose.translate(0, 0, kick)
  })
}

function trGem(at, gun, kick, part, turn) {
  const yaw = gun.yaw, lean = gun.lean
  spPart(at, `turret_${part}_${trOn ? 'on' : 'off'}`, trPoint(gun, TR_CRYSTAL, kick), pose => {
    pose.mulPose(BM_AXIS.YP.rotationDegrees(yaw))
    pose.mulPose(BM_AXIS.XP.rotationDegrees(lean))
    pose.mulPose(BM_AXIS.YP.rotationDegrees(turn))
  })
}

function trBeams(event, buffers, guns, now, eye) {
  const out = { buffer: buffers.getBuffer(SP_DRAWN.lightning()), m: event.getPoseStack().last().pose(), x: eye.x(), y: eye.y(), z: eye.z() }
  const flash = []
  guns.forEach(gun => {
    gun.shots = gun.shots.filter(shot => now - shot.born < TR_BEAM)
    gun.shots.forEach(shot => {
      const left = 1 - (now - shot.born) / TR_BEAM
      const from = trPoint(gun, [TR_MUZZLE[0] * shot.side, TR_MUZZLE[1], TR_MUZZLE[2]], 0)
      spLine(out, from, shot.to, 0.075 * left, [0.1, 0.65, 1], 0.4 * left)
      spLine(out, from, shot.to, 0.028, [0.85, 1, 1], left)
      flash.push([from, left], [shot.to, left])
    })
  })
  buffers.endBatch(SP_DRAWN.lightning())
  flash.forEach((one, i) => { cgGlow(event, one[0], (i % 2 ? 0.45 : 0.3) * (0.6 + 0.4 * one[1]), TR_BLUE, 0.9 * one[1]) })
}

function trDraw(event) {
  const mc = SP_MC.getInstance()
  if (trClock - trHeard > TR_LIVE || !mc.level || String(mc.level.dimension) !== 'ad_astra:moon' || !SP_STAGES.AFTER_BLOCK_ENTITIES.equals(event.getStage())) return
  const now = Date.now()
  const dt = Math.min(0.1, (now - trDrawn) / 1000)
  trDrawn = now
  const eye = event.getCamera().getPosition()
  const buffers = mc.renderBuffers().bufferSource()
  const at = { pose: event.getPoseStack(), eye: eye, items: mc.getItemRenderer(), buffers: buffers, level: mc.level, light: 0 }
  const guns = Object.keys(trGuns).map(i => trGuns[i])
  const light = gun => BM_LEVEL.getLightColor(mc.level, new SP_AT(Math.floor(gun.at[0]), gun.at[1] + 1, Math.floor(gun.at[2])))
  guns.forEach(gun => {
    trTurn(gun, dt, now)
    at.light = light(gun)
    trParts(at, gun, trKick(gun, now))
    if (trOn) at.light = 15728880
    trGem(at, gun, trKick(gun, now), 'heart', -gun.spin * 2)
  })
  buffers.endBatch()                    // the shells after what is seen through them, the light over all
  guns.forEach(gun => {
    at.light = trOn ? 15728880 : light(gun)
    trGem(at, gun, trKick(gun, now), 'crystal', gun.spin)
  })
  buffers.endBatch()
  guns.forEach(gun => { cgGlow(event, trPoint(gun, TR_CRYSTAL, 0), 0.34, TR_BLUE, 0.45 * gun.up) })
  trBeams(event, buffers, guns, now, eye)
}

global.EG_LASERS_DRAW = event => {
  if (trOff) return
  try { trDraw(event) } catch (e) {
    trOff = true
    console.error('[eg_outpost_turrets] off: ' + e)
  }
}
