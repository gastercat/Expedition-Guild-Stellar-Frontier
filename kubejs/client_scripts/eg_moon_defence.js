// Expedition Guild: the way of the next wave, on the floor of the outpost
//
// server_scripts/eg_moon_defence.js sends it DF_WARN seconds before they come: 'egsf_route'
// { id, y, points: 'x,z;x,z;...', warn }, from outside to a device; several at once, by id. It grows along the way,
// flows while they are awaited, and stays faint once they are there.
//
// Picture: scripts/art/build_route.py. RenderType.beaconBeam as in eg_star_mark.js, whose
// svCorner this uses (client scripts share one scope).

// Only names of its own when it loads: this file comes before eg_star_mark.js.
const DR_PICTURE = new (Java.loadClass('net.minecraft.resources.ResourceLocation'))('egsf:textures/effect/outpost_route.png')
const DR_HALF = 0.55                // half as wide as the strip
const DR_UP = 0.09                  // over the carpets
const DR_GROW = 50                  // ticks until it reaches the device
const DR_STAY = 700                 // ticks it is seen faintly
const DR_RED = [1, 0.27, 0.18]
const drWays = {}                   // id -> { y, points, sides, born, warn }
let drClock = 0
let drOff = false

function drTry(run) {
  if (drOff) return
  try { run() } catch (e) {
    drOff = true
    console.error('[eg_moon_defence] off: ' + e)
  }
}

// To the left of the way at every point, from the point before to the one after.
function drSide(points, i) {
  const a = points[Math.max(0, i - 1)]
  const b = points[Math.min(points.length - 1, i + 1)]
  const long = Math.sqrt((b[0] - a[0]) * (b[0] - a[0]) + (b[1] - a[1]) * (b[1] - a[1])) || 1
  return [(b[1] - a[1]) / long * DR_HALF, -(b[0] - a[0]) / long * DR_HALF]
}

NetworkEvents.dataReceived('egsf_route', event => {
  drTry(() => {
    const id = String(event.data.getString('id'))
    if (!String(event.data.getString('points'))) return Object.keys(drWays).forEach(one => { delete drWays[one] })          // it is over
    const points = String(event.data.getString('points')).split(';').map(p => p.split(',').map(Number))
    drWays[id] = { y: event.data.getInt('y') + DR_UP, points: points, sides: points.map((p, i) => drSide(points, i)), born: drClock, warn: event.data.getInt('warn') * 20 }
  })
})

ClientEvents.tick(event => { drClock++ })

// Seen from both sides.
function drPiece(way, at, m, buffer, i, flow, alpha) {
  const a = way.points[i]
  const b = way.points[i + 1]
  const p = way.sides[i]
  const q = way.sides[i + 1]
  const y = way.y
  const corners = [[[a[0] + p[0], y, a[1] + p[1]], 0, 1 + flow], [[a[0] - p[0], y, a[1] - p[1]], 1, 1 + flow], [[b[0] - q[0], y, b[1] - q[1]], 1, flow], [[b[0] + q[0], y, b[1] + q[1]], 0, flow]]
  for (let k = 0; k < 4; k++) svCorner(at, m, buffer, corners[k][0], corners[k][1], corners[k][2], alpha, DR_RED)
  for (let k = 3; k >= 0; k--) svCorner(at, m, buffer, corners[k][0], corners[k][1], corners[k][2], alpha, DR_RED)
}

function drDraw(event) {
  const mc = SV_MC.getInstance()
  const ids = Object.keys(drWays)
  if (ids.length === 0 || !mc.level || String(mc.level.dimension) !== 'ad_astra:moon') return
  const eye = event.getCamera().getPosition()
  const at = { x: eye.x(), y: eye.y(), z: eye.z() }
  const buffers = mc.renderBuffers().bufferSource()
  const type = SV_TYPES.beaconBeam(DR_PICTURE, true)
  const buffer = buffers.getBuffer(type)
  const m = event.getPoseStack().last().pose()
  ids.forEach((id, k) => { drOne(drWays[id], k * 0.004, at, m, buffer, event.getPartialTick()) })
  buffers.endBatch(type)
  ids.filter(id => drClock - drWays[id].born > drWays[id].warn + DR_STAY).forEach(id => { delete drWays[id] })
}

// up: two ways over each other would flicker
function drOne(way, up, at, m, buffer, part) {
  const age = drClock - way.born + part
  if (age < 0 || age > way.warn + DR_STAY) return
  const late = age - way.warn
  const alpha = late < 0 ? 0.8 + 0.15 * Math.sin(age / 5) : Math.max(0.28, 0.8 - late / 40) * Math.min(1, (DR_STAY - late) / 60)
  const shown = Math.min(way.points.length - 1, Math.ceil(age / DR_GROW * way.points.length))
  const over = { x: at.x, y: at.y - up, z: at.z }
  for (let i = 0; i < shown; i++) drPiece(way, over, m, buffer, i, (age * 0.05) % 1, alpha)
}

global.EG_DEFENCE_DRAW = event => { if (SV_STAGE.equals(event.getStage())) drTry(() => drDraw(event)) }
