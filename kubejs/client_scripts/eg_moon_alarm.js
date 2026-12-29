// Expedition Guild: the bell and the lamp of the alarm tower on the moon, what moves on them
//
// server_scripts/eg_moon_outpost_terminal.js says once a second where they are and whether the
// outpost is attacked: 'egsf_alarm' { bell: 'x,y,z', lamp: 'x,y,z', red, rung }. The frame and
// the foot are blocks; the bell and the head of the lamp are parts (spPart, eg_star_printer.js).
// Models: scripts/art/build_alarm.py.

const AL_LIVE = 80                      // ticks without word
const AL_HANG = 18.6 / 16               // HANG in the generator
const AL_SWING = 3200                   // ms the bell swings after it was struck
const AL_BEAM = 16                      // blocks
let alNews = null
let alRung = 0
let alClock = 0
let alTurn = 0
let alHaste = 1
let alDrawn = 0
let alOff = false

function alTry(run) {
  if (alOff) return
  try { run() } catch (e) {
    alOff = true
    console.error('[eg_moon_alarm] off: ' + e)
  }
}

function alSpot(text) { return String(text).split(',').map(Number) }

NetworkEvents.dataReceived('egsf_alarm', event => {
  alNews = { bell: alSpot(event.data.getString('bell')), lamp: alSpot(event.data.getString('lamp')), red: event.data.getBoolean('red'), at: alClock }
  if (event.data.getBoolean('rung')) alRung = Date.now()
})

ClientEvents.tick(event => { alClock++ })

function alLight(at, p) { return BM_LEVEL.getLightColor(at.level, new SP_AT(p[0], p[1] + 1, p[2])) }

function alBell(at) {
  const p = alNews.bell
  const age = at.now - alRung
  const swing = age < AL_SWING ? 24 * Math.sin(age / 130) * Math.pow(1 - age / AL_SWING, 2) : 0
  at.light = alLight(at, p)
  spPart(at, alNews.red ? 'alarm_bell_red' : 'alarm_bell_calm', [p[0] + 0.5, p[1] + AL_HANG, p[2] + 0.5], pose => {
    pose.mulPose(BM_AXIS.YP.rotationDegrees(90))                                  // it looks to the west
    pose.mulPose(BM_AXIS.XP.rotationDegrees(swing))
    pose.translate(0, -AL_HANG, 0)
  })
}

// Eight seconds for a turn, two while they come.
function alLamp(at) {
  const p = alNews.lamp
  const dt = Math.min(0.1, (at.now - alDrawn) / 1000)
  alDrawn = at.now
  alHaste += ((alNews.red ? 4 : 1) - alHaste) * Math.min(1, dt * 2)
  alTurn = (alTurn + dt * 45 * alHaste) % 360
  at.light = alLight(at, p)
  spPart(at, alNews.red ? 'alarm_head_red' : 'alarm_head_calm', [p[0] + 0.5, p[1], p[2] + 0.5], pose => { pose.mulPose(BM_AXIS.YP.rotationDegrees(alTurn)) })
}

function alBeam(event) {
  const p = alNews.lamp
  const a = alTurn / 57.29578
  const eye = event.getCamera().getPosition()
  const buffers = SP_MC.getInstance().renderBuffers().bufferSource()
  const out = { buffer: buffers.getBuffer(SP_DRAWN.lightning()), m: event.getPoseStack().last().pose(), x: eye.x(), y: eye.y(), z: eye.z() }
  const from = [p[0] + 0.5 - Math.sin(a) * 0.25, p[1] + 0.95, p[2] + 0.5 - Math.cos(a) * 0.25]
  const to = far => [from[0] - Math.sin(a) * far, from[1], from[2] - Math.cos(a) * far]
  for (let k = 0; k < 8; k++) spLine(out, to(AL_BEAM * k / 8), to(AL_BEAM * (k + 1) / 8), 0.2, [1, 0.25, 0.2], 0.42 * (1 - k / 8))      // one after the other: on top of each other they flicker
  buffers.endBatch(SP_DRAWN.lightning())
}

function alDraw(event) {
  const mc = SP_MC.getInstance()
  if (!alNews || alClock - alNews.at > AL_LIVE || !mc.level || String(mc.level.dimension) !== 'ad_astra:moon') return
  if (SP_STAGE.equals(event.getStage())) return alNews.red ? alBeam(event) : null
  if (!SP_STAGES.AFTER_BLOCK_ENTITIES.equals(event.getStage())) return
  const buffers = mc.renderBuffers().bufferSource()
  const at = { pose: event.getPoseStack(), eye: event.getCamera().getPosition(), items: mc.getItemRenderer(), buffers: buffers, level: mc.level, light: 0, now: Date.now() }
  alBell(at)
  alLamp(at)
  buffers.endBatch()
}

global.EG_ALARM_DRAW = event => { alTry(() => alDraw(event)) }
