// Expedition Guild: the window in which 星音 speaks
//
// server_scripts/eg_astral_comms.js sends 'egsf_comms' { face, words, signal }. The window
// slides in at the right, says it page by page and goes. Several wait for each other.
//
// The face is the figure of the counter (fdPart, eg_guild_figures.js), drawn into the window.
// signal 0: only noise and a line that moves with the voice; 1 and 2: a picture that breaks up;
// 3: a clear one.
//
// Sources: GuiGraphics#enableScissor, #bufferSource, #flush, Lighting (Minecraft 1.20.1,
// javap). gtWidth, VW_DRAW_STRING: client scripts share one scope.

const AW_WIDE = 176
const AW_HIGH = 52
const AW_TOP = 56                       // under the signs of potions
const AW_FACE = [5, 5, 40, 42]
const AW_TEXT = [54, 17]
const AW_LINE = 116
const AW_LINES = 3
const AW_SLIDE = 7                      // ticks
const AW_LETTER = 0.8                   // ticks a letter takes to appear
const AW_READ = 2.2                     // ticks more a letter is left to be read
const AW_LEAST = 100
const AW_LIGHTS = Java.loadClass('com.mojang.blaze3d.platform.Lighting')
const AW_GL = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem')
const AW_PICTURE = new (Java.loadClass('net.minecraft.resources.ResourceLocation'))('egsf:textures/gui/astral_comms.png')
let awPages = []                        // { face, lines, letters, signal, first, last }
let awNow = null
let awClock = 0
let awOff = false

function awTry(run) {
  if (awOff) return
  try { run() } catch (e) {
    awOff = true
    console.error('[eg_astral_comms] off: ' + e)
  }
}

NetworkEvents.dataReceived('egsf_comms', event => {
  awPages.push({ face: String(event.data.getString('face')), words: String(event.data.getString('words')), signal: event.data.getInt('signal') })
})

function awWrap(g, mc, text) {
  const lines = ['']
  text.match(GT_PIECE).forEach(piece => {
    const last = lines[lines.length - 1]
    if (last && gtWidth(g, mc, last + piece) > AW_LINE) lines.push(piece)
    else lines[lines.length - 1] = last + piece
  })
  return lines
}

// Words that are too many for one window become several.
function awSplit(g, mc) {
  const one = awPages[0]
  if (one.lines) return
  const lines = awWrap(g, mc, one.words)
  const pages = []
  for (let i = 0; i < lines.length; i += AW_LINES) pages.push(awPage(one, lines.slice(i, i + AW_LINES)))
  awPages = pages.concat(awPages.slice(1))
}

function awPage(one, lines) { return { face: one.face, signal: one.signal, lines: lines, letters: lines.join('').length } }

// With more to say it does not wait as long.
function awStay(page) { return awPages.length > 0 ? page.letters * AW_LETTER + 30 : Math.max(AW_LEAST, page.letters * (AW_LETTER + AW_READ)) }

ClientEvents.tick(event => { awClock++ })

// ---- the picture
function awFigure(g, mc, x, y, page, talking) {
  const figure = FD_FIGURES['星音']
  const now = Date.now()
  const at = { pose: g.pose(), buffers: g.bufferSource(), light: 15728880, level: mc.level, items: mc.getItemRenderer() }
  const nod = [['YP', 14 + Math.sin(now / 1700) * 4], ['XP', Math.sin(now / 1100) * 1.5 + (talking ? Math.sin(now / 130) * 1.2 : 0)]]
  const face = now % FD_BLINK[0] < FD_BLINK[1] ? '_head_blink' : page.face ? '_head_' + page.face : '_head'
  at.pose.pushPose()
  at.pose.translate(x + AW_FACE[2] / 2, y + 80, 100)
  at.pose.scale(41, -41, 41)
  AW_LIGHTS.setupForFlatItems()
  fdPart(at, 'listener_body', figure.neck, [['YP', 14]])
  fdPart(at, 'listener_hair', figure.neck, [['YP', 14 + Math.sin(now / 1700) * 1.4]])
  fdPart(at, 'listener' + face, figure.neck, nod)
  g.flush()
  AW_LIGHTS.setupFor3DItems()
  at.pose.popPose()
}

// Two pictures of snow take turns, ten times a second.
function awSnow(g, x, y, alpha) {
  AW_GL.enableBlend()
  AW_GL.setShaderColor(1, 1, 1, alpha)
  g.blit(AW_PICTURE, x, y, Math.floor(Date.now() / 100) % 2 * 44, 68, AW_FACE[2], AW_FACE[3], 256, 128)
  AW_GL.setShaderColor(1, 1, 1, 1)
}

// Torn lines, much stronger than the snow.
function awTorn(g, x, y, much) {
  let seed = Math.floor(Date.now() / 100) * 7919 % 233280
  for (let i = 0; i < much; i++) {
    seed = (seed * 9301 + 49297) % 233280
    let a = Math.floor(seed / 233280 * AW_FACE[2])
    seed = (seed * 9301 + 49297) % 233280
    let b = Math.floor(seed / 233280 * AW_FACE[3])
    g.fill(x + a, y + b, Math.min(x + AW_FACE[2], x + a + 3 + i % 9), y + b + 1, i % 3 === 0 ? 0xB0E8FBFF | 0 : 0x705CE1E6 | 0)
  }
}

function awVoice(g, x, y, talking) {
  const now = Date.now()
  for (let i = 0; i < 17; i++) {
    let high = talking ? 1 + Math.abs(Math.sin(now / 90 + i * 1.7) * Math.sin(now / 210 + i * 0.6)) * 13 : 1
    g.fill(x + 3 + i * 2, Math.round(y + 21 - high), x + 4 + i * 2, Math.round(y + 21 + high), 0xFF5CE1E6 | 0)
  }
}

function awWindow(g, mc, x, y, page, talking) {
  const broken = page.signal === 0 || page.signal < 3 && Date.now() % 2200 < 420
  g.enableScissor(x, y, x + AW_FACE[2], y + AW_FACE[3])
  if (page.signal === 0) awVoice(g, x, y, talking)
  else awFigure(g, mc, x + (broken ? Math.floor(Math.sin(Date.now() / 30) * 3) : 0), y, page, talking)
  g.pose().pushPose()
  g.pose().translate(0, 0, 250)
  if (page.signal < 3) awSnow(g, x, y, page.signal === 0 ? 0.55 : broken ? 0.95 : 0.2)
  if (page.signal < 3) awTorn(g, x, y, page.signal === 0 ? 12 : broken ? 40 : 4)
  g.pose().popPose()
  g.disableScissor()
}

// ---- the window: rena's picture, .claude/art-briefs/outpost_grade_d (BRIEF.md says where each piece is)
function awFrame(g, x, y, signal) {
  AW_GL.enableBlend()
  g.blit(AW_PICTURE, x, y, 0, 0, AW_WIDE, AW_HIGH, 256, 128)
  g.blit(AW_PICTURE, x + 157, y + 5, signal * 14, 56, 12, 8, 256, 128)
}

function awLines(g, mc, page, x, y, letters) {
  let left = letters
  page.lines.forEach((line, i) => {
    if (left > 0) g[VW_DRAW_STRING](mc.font, line.slice(0, left), x, y + i * 10, 0xF2F6FF, false)
    left -= line.length
  })
}

function awDraw(g) {
  const mc = SV_MC.getInstance()
  if (!awNow && awPages.length === 0 || !mc.level) return
  if (!awNow) {
    awSplit(g, mc)
    awNow = awPages.shift()
    awNow.born = awClock
    awNow.slid = awClock
  }
  const partial = mc.getFrameTime()
  const age = awClock + partial - awNow.born
  const stay = awStay(awNow)
  if (age > stay && awPages.length > 0) {                              // the next page, without going away
    awSplit(g, mc)
    awPages[0].slid = awNow.slid
    awNow = awPages.shift()
    awNow.born = awClock
    return
  }
  if (age > stay + AW_SLIDE) { awNow = null; return }
  const there = Math.min(1, (awClock + partial - awNow.slid) / AW_SLIDE, (stay + AW_SLIDE - age) / AW_SLIDE)
  const x = mc.getWindow().getGuiScaledWidth() - Math.round((AW_WIDE + 6) * (1 - Math.pow(1 - Math.max(0, there), 3)))
  const letters = Math.floor(age / AW_LETTER)
  g.pose().pushPose()
  g.pose().translate(0, 0, 50)
  awFrame(g, x, AW_TOP, awNow.signal)
  g[VW_DRAW_STRING](mc.font, '星音', x + AW_TEXT[0], AW_TOP + 5, 0x8FF4FA, false)
  awLines(g, mc, awNow, x + AW_TEXT[0], AW_TOP + AW_TEXT[1], letters)
  awWindow(g, mc, x + AW_FACE[0], AW_TOP + AW_FACE[1], awNow, letters < awNow.letters)
  g.pose().popPose()
}

global.EG_COMMS_DRAW = g => { awTry(() => awDraw(g)) }
