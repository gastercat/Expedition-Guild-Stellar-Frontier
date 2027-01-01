// Expedition Guild: the shield of the Harbinger and the lights that feed it
//
// server_scripts/eg_harbinger.js says four times a second ('egsf_harbinger' { boss: its number, or -1, lights: "x,y,z;...",
// stun }). A light is a red glow with two turning rings and a thread to the Harbinger; the shield is three rings round it
// that turn against each other, and while it is stunned sparks run up them in blue. All lines: spLine (eg_star_printer.js);
// glow: cgGlow (eg_crystal_glow.js). Red is its own colour: the guild's is cyan.

const HC_RED = [1, 0.3, 0.16]
const HC_HOT = [1, 0.75, 0.55]
const HC_BLUE = [0.45, 0.95, 1]
const HC_LIVE = 40
let hcNews = null
let hcClock = 0
let hcHeard = 0
let hcUp = 0                            // how far the shield is raised
let hcDrawn = 0
let hcOff = false

NetworkEvents.dataReceived('egsf_harbinger', event => {
  const d = event.data
  hcHeard = hcClock
  hcNews = d.getInt('boss') < 0 ? null : { boss: d.getInt('boss'), stun: d.getBoolean('stun'), lights: String(d.getString('lights')).split(';').filter(words => words).map(words => words.split(',').map(Number)) }
})
ClientEvents.tick(event => { hcClock++ })

// A ring of lines round p, tilted; turn and tilt in radians.
function hcRing(out, p, size, tilt, turn, wide, colour, alpha) {
  let last = null
  for (let k = 0; k <= 28; k++) {
    let a = k / 28 * 6.2831853
    let x = Math.cos(a) * size, y = Math.sin(a) * size * Math.sin(tilt), z = Math.sin(a) * size * Math.cos(tilt)
    let at = [p[0] + x * Math.cos(turn) + z * Math.sin(turn), p[1] + y, p[2] - x * Math.sin(turn) + z * Math.cos(turn)]
    if (last) spLine(out, last, at, wide, colour, alpha)
    last = at
  }
}

function hcLight(out, p, now, heart) {
  hcRing(out, p, 1.15, 0.5, now / 420, 0.06, HC_RED, 0.9)
  hcRing(out, p, 0.85, -0.9, -now / 300, 0.05, HC_HOT, 0.9)
  const flick = 0.75 + 0.25 * Math.sin(now / 70 + p[0])
  spLine(out, p, heart, 0.07 * flick, HC_RED, 0.28)
  spLine(out, p, heart, 0.022, HC_HOT, 0.8 * flick)
}

function hcShield(out, heart, now, up) {
  for (let i = 0; i < 3; i++) hcRing(out, heart, 2.9 * up, [0.35, -0.8, 1.35][i], now / [900, -700, 1100][i] + i, 0.05, i === 1 ? HC_HOT : HC_RED, 0.75 * up)
}

function hcSparks(out, heart, now) {
  for (let i = 0; i < 3; i++) hcRing(out, [heart[0], heart[1] - 1.6 + ((now / 900 + i / 3) % 1) * 3.2, heart[2]], 1.7, 0, now / 400 + i, 0.04, HC_BLUE, 0.7)
}

function hcDraw(event) {
  const mc = SP_MC.getInstance()
  if (!hcNews || hcClock - hcHeard > HC_LIVE || !mc.level || String(mc.level.dimension) !== 'ad_astra:moon' || !SP_STAGES.AFTER_BLOCK_ENTITIES.equals(event.getStage())) return
  const boss = mc.level.getEntity(hcNews.boss)
  if (!boss) return
  const now = Date.now(), part = event.getPartialTick(), eye = event.getCamera().getPosition()
  const dt = Math.min(0.1, (now - hcDrawn) / 1000)
  hcDrawn = now
  hcUp += ((hcNews.lights.length > 0 ? 1 : 0) - hcUp) * Math.min(1, dt * 5)
  const spot = boss.getPosition(part)
  const heart = [spot.x(), spot.y() + 1.9, spot.z()]
  const buffers = mc.renderBuffers().bufferSource()
  const out = { buffer: buffers.getBuffer(SP_DRAWN.lightning()), m: event.getPoseStack().last().pose(), x: eye.x(), y: eye.y(), z: eye.z() }
  hcNews.lights.forEach(p => { hcLight(out, p, now, heart) })
  if (hcUp > 0.03) hcShield(out, heart, now, hcUp)
  if (hcNews.stun) hcSparks(out, heart, now)
  buffers.endBatch(SP_DRAWN.lightning())
  hcNews.lights.forEach(p => { cgGlow(event, p, 3.2, HC_RED, 0.8); cgGlow(event, p, 1.5, HC_HOT, 1) })
}

global.EG_HARBINGER_DRAW = event => {
  if (hcOff) return
  try { hcDraw(event) } catch (e) {
    hcOff = true
    console.error('[eg_harbinger] off: ' + e)
  }
}

// Words that are fixed in docs/design/13 §3.
ItemEvents.tooltip(event => {
  event.add('cataclysm:witherite_block', Text.of({ text: '它一直重複同一句話。奧術院翻了三天，只翻出「不准」兩個字。', color: 'gray', italic: true }))
})
