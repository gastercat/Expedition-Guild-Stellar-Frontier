// Expedition Guild: what the 斷杖 looks like when its gate falls shut
// (docs/design/11 §13). PROTOTYPE, test branch only.
//
// God Wand's camera looks at the doors until they meet, and hides the HUD, so the
// blow itself was never seen (Project Maintainer, 2026-12-26: not heavy enough).
// Now: silence, the doors meet, the caster looks through their own eyes again at
// what they aimed at, and there it lands: a flash, a pillar of light that is cut
// off, rings over the ground, and one number.
//
// The number is for show, like that of 墜星 (docs/design/11 §3), and on the same
// scale: 1.6x10^22 for a real 45 makes about 5x10^24 of this. 5.97x10^24 is what
// the Earth weighs, in kilograms.
//
// Sources: God Wand 1.10.6 (javap): SilentGateCinematic.skip (what Esc does),
// GodWandCinematicEngine addTrauma / setFovPunch / setVacuumSilence /
// onCinematicEvent; event 6 of CinematicFxPayload ends the silence. flText and
// flSmooth: eg_falling_star.js, client scripts share one scope. RenderType
// lightning and vertex: eg_prowler_turret.js, eg_falling_star.js.

const BQ_STAGE = Java.loadClass('net.minecraftforge.client.event.RenderLevelStageEvent$Stage').AFTER_PARTICLES
const BQ_MC = Java.loadClass('net.minecraft.client.Minecraft')
const BQ_TYPES = Java.loadClass('net.minecraft.client.renderer.RenderType')
const BQ = {
  main: '5.97×10²⁴', other: '2.39×10²⁴',     // others take 0.4 of it: BS.others
  life: 2800, stamp: 130,                     // milliseconds: all in all, and to land
  flash: 420, white: 0.6,
  pillar: 700, tall: 170, wide: 5,
  ring: 1500, reach: 64, rings: 3
}
let bqHit = null      // { born, main: [x, y, z, height], hit, others }
let bqOff = false

function bqTry(run) {
  if (bqOff) return
  try {
    run()
  } catch (e) {
    bqOff = true
    console.error('[eg_broken_staff] off: ' + e)
  }
}

function bqEngine() { return Java.loadClass('net.godwand.client.GodWandCinematicEngine') }

function bqFace(place) {
  const player = BQ_MC.getInstance().player
  const x = place[0] - player.getX()
  const y = place[1] + place[3] / 2 - player.getEyeY()
  const z = place[2] - player.getZ()
  player.setYaw(Math.atan2(-x, z) * 57.29578)
  player.setPitch(-Math.atan2(y, Math.sqrt(x * x + z * z)) * 57.29578)
}

function bqSlam(data) {
  const read = text => String(text).split(',').map(Number)
  const others = String(data.getString('others'))
  bqHit = { born: Date.now(), main: read(data.getString('main')), hit: data.getBoolean('hit'), others: others === '' ? [] : others.split(';').map(read) }
  if (data.getBoolean('own')) {
    Java.loadClass('net.godwand.client.SilentGateCinematic').skip()
    bqFace(bqHit.main)
  }
  const Fx = Java.loadClass('net.godwand.network.CinematicFxPayload')
  bqEngine().onCinematicEvent(new Fx(6, 0, 0, 0, 1, 1))
  bqEngine().addTrauma(1, 36)
  bqEngine().setFovPunch(1.22, 5)
}

NetworkEvents.dataReceived('egsf_staff', event => bqTry(() => {
  if (String(event.data.getString('op')) === 'hush') bqEngine().setVacuumSilence(event.data.getInt('ticks'))
  else bqSlam(event.data)
}))

// ---- in the world
// Both sides: RenderType.lightning leaves out what is seen from behind.
function bqQuad(v, m, a, b, c, d, color, near, far) {
  const put = (p, f) => v.vertex(m, p[0], p[1], p[2]).color(color[0], color[1], color[2], f).endVertex()
  put(a, near); put(b, far); put(c, far); put(d, near)
  put(d, near); put(c, far); put(b, far); put(a, near)
}

function bqRing(v, m, u, strength) {
  const out = BQ.reach * (1 - (1 - u) * (1 - u))
  const inner = Math.max(0, out - 3 - 9 * u)
  const light = strength * (1 - u)
  for (let i = 0; i < 48; i++) {
    let a = i * 0.1308997
    let b = a + 0.1308997
    bqQuad(v, m, [Math.cos(a) * inner, 0, Math.sin(a) * inner], [Math.cos(a) * out, 0, Math.sin(a) * out],
      [Math.cos(b) * out, 0, Math.sin(b) * out], [Math.cos(b) * inner, 0, Math.sin(b) * inner], [0.55, 1, 0.9], 0, light)
  }
}

function bqPillar(v, m, u) {
  const wide = BQ.wide * (1 - u) * (1 - u)
  for (let i = 0; i < 4; i++) {
    let x = Math.cos(i * 0.785398) * wide
    let z = Math.sin(i * 0.785398) * wide
    bqQuad(v, m, [-x, 0, -z], [-x, BQ.tall, -z], [x, BQ.tall, z], [x, 0, z], [0.85, 1, 0.97], 0.5 * (1 - u), 0.15 * (1 - u))
  }
}

function bqNumber(at, camera, place, text, large, age) {
  const eye = camera.getPosition()
  const x = place[0] - eye.x()
  const y = place[1] + place[3] + 0.6 - eye.y()
  const z = place[2] - eye.z()
  const away = Math.max(4, Math.sqrt(x * x + y * y + z * z))
  const land = Math.min(1, age / BQ.stamp)
  const shake = age < 420 ? Math.sin(age * 0.09) * (1 - age / 420) * 5 : 0
  const size = 0.0042 * Math.min(away, 90) * large * (1 + 1.8 * (1 - land) * (1 - land)) * (1 - flSmooth(age, BQ.life - 500, 500))
  if (size <= 0.0005) return
  at.pose.pushPose()
  at.pose.translate(x * (1 - 2 / away), y * (1 - 2 / away), z * (1 - 2 / away))
  at.pose.mulPose(camera.rotation())
  at.pose.scale(-size, -size, size)
  flText(at, text, -at.font.width(text) / 2 + shake, -10 - 5 * age / BQ.life, 1, large > 2 ? 0xFFFFF3C4 | 0 : 0xFF9DF5E4 | 0)
  at.pose.popPose()
}

function bqDraw(event) {
  if (!bqHit) return
  const age = Date.now() - bqHit.born
  if (age > BQ.life) { bqHit = null; return }
  const mc = BQ_MC.getInstance()
  const camera = event.getCamera()
  const eye = camera.getPosition()
  const at = { pose: event.getPoseStack(), buffers: mc.renderBuffers().bufferSource(), font: mc.font }
  const v = at.buffers.getBuffer(BQ_TYPES.lightning())
  at.pose.pushPose()
  at.pose.translate(bqHit.main[0] - eye.x(), bqHit.main[1] + 0.15 - eye.y(), bqHit.main[2] - eye.z())
  const m = at.pose.last().pose()
  if (age < BQ.pillar) bqPillar(v, m, age / BQ.pillar)
  for (let i = 0; i < BQ.rings; i++) {
    let u = (age - i * 170) / BQ.ring
    if (u > 0 && u < 1) bqRing(v, m, u, 0.75 - i * 0.2)
  }
  at.buffers.endBatch()
  at.pose.popPose()
  bqHit.others.forEach(place => bqNumber(at, camera, place, BQ.other, 1.4, age))
  if (bqHit.hit) bqNumber(at, camera, bqHit.main, BQ.main, 3.6, age)
  at.buffers.endBatch()
}

global.EG_BROKEN_STAFF_DRAW = event => { if (bqHit && BQ_STAGE.equals(event.getStage())) bqTry(() => bqDraw(event)) }

// One flash, and it only fades.
global.EG_BROKEN_STAFF_FLASH = event => {
  if (!bqHit) return
  const left = 1 - (Date.now() - bqHit.born) / BQ.flash
  if (left <= 0) return
  const graphics = event.getGuiGraphics()
  graphics.fill(0, 0, graphics.guiWidth(), graphics.guiHeight(), (Math.floor(255 * BQ.white * left * left) << 24) | 0xF2FFFB)
}
