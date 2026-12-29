// Expedition Guild: the crystal over the mana beacon in the hall of the outpost
//
// server_scripts/eg_lost_power.js says once a second where it is and whether it works:
// 'egsf_beacon' { x, y, z, lit }. Working it hangs high and turns once in ten seconds; without
// air it goes dark, sinks and stands still. Models: scripts/art/build_lost_power.py. Drawn as
// the parts of eg_star_printer.js (spPart); its light: cgGlow, eg_crystal_glow.js.

const MB_LIVE = 80                      // ticks without word
const MB_HIGH = { on: 24.4 / 16, off: 22.2 / 16 }     // HANG in the generator
let mbNews = null
let mbClock = 0
let mbTurn = 0
let mbUp = 1                            // 1 on, 0 off, on the way between
let mbDrawn = 0
let mbOff = false

NetworkEvents.dataReceived('egsf_beacon', event => {
  mbNews = { x: event.data.getInt('x'), y: event.data.getInt('y'), z: event.data.getInt('z'), lit: event.data.getBoolean('lit'), at: mbClock }
})
ClientEvents.tick(event => { mbClock++ })

function mbDraw(event) {
  const mc = SP_MC.getInstance()
  if (!mbNews || mbClock - mbNews.at > MB_LIVE || !mc.level || String(mc.level.dimension) !== 'ad_astra:moon' || !SP_STAGES.AFTER_BLOCK_ENTITIES.equals(event.getStage())) return
  const now = Date.now()
  const dt = Math.min(0.1, (now - mbDrawn) / 1000)
  mbDrawn = now
  mbUp += ((mbNews.lit ? 1 : 0) - mbUp) * Math.min(1, dt * 2)
  mbTurn = (mbTurn + dt * 36 * mbUp) % 360
  const buffers = mc.renderBuffers().bufferSource()
  const at = { pose: event.getPoseStack(), eye: event.getCamera().getPosition(), items: mc.getItemRenderer(), buffers: buffers, level: mc.level, light: mbNews.lit ? 15728880 : BM_LEVEL.getLightColor(mc.level, new SP_AT(mbNews.x, mbNews.y + 2, mbNews.z)) }
  const high = MB_HIGH.off + (MB_HIGH.on - MB_HIGH.off) * mbUp + 0.03 * Math.sin(now / 1100) * mbUp
  const spot = [mbNews.x + 0.5, mbNews.y + high, mbNews.z + 0.5]
  const look = mbNews.lit ? 'on' : 'off'
  spPart(at, 'mana_heart_' + look, spot, pose => { pose.mulPose(BM_AXIS.YP.rotationDegrees(-mbTurn * 2)) })
  buffers.endBatch()                    // the shell after what is seen through it, the light over both
  spPart(at, 'mana_crystal_' + look, spot, pose => { pose.mulPose(BM_AXIS.YP.rotationDegrees(mbTurn)) })
  buffers.endBatch()
  cgGlow(event, [spot[0], spot[1] + 0.07, spot[2]], 0.62 + 0.04 * Math.sin(now / 900), [0.45, 0.95, 1], 0.55 * mbUp)
}

global.EG_BEACON_DRAW = event => {
  if (mbOff) return
  try { mbDraw(event) } catch (e) {
    mbOff = true
    console.error('[eg_mana_beacon] off: ' + e)
  }
}
