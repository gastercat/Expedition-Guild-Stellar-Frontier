// Expedition Guild: the window of the badge that carries voices
//
// server_scripts/eg_guild_radio.js sends 'egsf_radio' { kind, weight, who, words, face, sound,
// colour }, the last five as lists with | between. kind 'one': one person, page after page. 'group': a
// row for each line, the newest at the bottom, all gone together. One after the other.
//
// - The time only runs while it is seen: at a counter or in another window it waits.
// - A last line that ends in a dash is cut off, and everything with it.
//
// Picture: rena's, .claude/art-briefs/guild_radio (BRIEF.md says where each piece is). Faces:
// fdPart, FD_FIGURES (eg_guild_figures.js). gtWidth, GT_PIECE, VW_DRAW_STRING: client scripts
// share one scope. Only names of its own while it loads.

const VR_PICTURE = new (Java.loadClass('net.minecraft.resources.ResourceLocation'))('egsf:textures/gui/guild_radio.png')
const VR_GL = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem')
const VR_LIGHTS = Java.loadClass('com.mojang.blaze3d.platform.Lighting')
const VR_MINECRAFT = Java.loadClass('net.minecraft.client.Minecraft')
const VR_WIDE = 176
const VR_TOP = 56                       // under the signs of potions
const VR_ONE = { high: 52, v: 0, face: [5, 5, 40, 42], text: [54, 17], line: 116, lines: 3, size: 41, low: 80 }
const VR_ROW = { high: 34, v: 56, face: [4, 4, 26, 26], text: [37, 4], line: 133, lines: 3, size: 27, low: 53 }
const VR_STEP = 36
const VR_SLIDE = 7                      // ticks
const VR_LETTER = 0.8
const VR_READ = 2.6
const VR_LEAST = 90
const VR_NEXT = 26                      // ticks between the end of one row and the next
const VR_INK = 0x3A1F22
let vrWaiting = []
let vrTalk = null                       // { kind, lines, from, end }
let vrClock = 0
let vrSeen = false
let vrOff = false

function vrTry(run) {
  if (vrOff) return
  try { run() } catch (e) {
    vrOff = true
    console.error('[eg_guild_radio] off: ' + e)
  }
}

NetworkEvents.dataReceived('egsf_radio', event => {
  const part = name => String(event.data.getString(name)).split('|')
  const who = part('who')
  const words = part('words')
  const face = part('face')
  const sound = part('sound')
  const colour = part('colour')
  const weight = String(event.data.getString('weight'))
  if (weight === 'now') {                                      // small talk makes way
    vrWaiting = vrWaiting.filter(talk => talk.weight !== 'small')
    if (vrTalk && vrTalk.weight === 'small') vrTalk = null
  }
  vrWaiting.push({ weight: weight, kind: String(event.data.getString('kind')), lines: who.map((name, i) => ({ who: name, words: words[i], face: face[i], sound: sound[i], colour: parseInt(colour[i].slice(1), 16) })) })
})

ClientEvents.tick(event => {
  if (vrSeen) vrClock++
  vrSeen = false
})

// ---- when each line begins, and when all is over
function vrPlan(g, mc, talk) {
  const look = talk.kind === 'group' ? VR_ROW : VR_ONE
  let at = 0
  talk.lines.forEach((line, i) => {
    line.rows = vrWrap(g, mc, line, look, talk.kind === 'group')
    line.letters = line.rows.join('').length
    line.from = at
    line.spoken = at + line.letters * VR_LETTER
    line.until = at + Math.max(VR_LEAST, line.letters * (VR_LETTER + VR_READ))
    at = talk.kind === 'group' ? line.spoken + VR_NEXT + line.letters * 0.6 : line.until
  })
  const last = talk.lines[talk.lines.length - 1]
  talk.cut = last.words.slice(-1) === '—'
  talk.end = talk.cut ? last.spoken : last.until
  talk.born = vrClock
}

function vrName(line) { return '「' + line.who + '」' }

// A row begins with the name, so its first line is shorter.
function vrWrap(g, mc, line, look, row) {
  const rows = [row ? vrName(line) + '：' : '']
  line.words.match(GT_PIECE).forEach(piece => {
    const last = rows[rows.length - 1]
    if (last && gtWidth(g, mc, last + piece) > look.line) rows.push(piece)
    else rows[rows.length - 1] = last + piece
  })
  return rows
}

// ---- sounds
function vrPlay(mc, sound, volume, pitch) { mc.player.playSound(sound, volume, pitch) }

function vrHear(mc, line, age) {
  if (!line.begun) {
    line.begun = true
    vrPlay(mc, 'minecraft:block.note_block.chime', 0.35, 1.2)
  }
  if (!line.sound || line.rung) return
  const at = Math.max(0, line.rows.join('').indexOf('……'))
  if (age < at * VR_LETTER) return
  const beats = line.sound === 'beat' ? 3 : 2
  const step = line.sound === 'beat' ? 16 : 7
  const done = Math.min(beats, Math.floor((age - at * VR_LETTER) / step) + 1)
  if ((line.struck || 0) < done) {
    line.struck = done
    if (line.sound === 'beat') vrPlay(mc, 'minecraft:entity.warden.heartbeat', 1, 0.7)
    else vrPlay(mc, 'minecraft:block.wood.hit', line.sound === 'knock' ? 1.6 : 0.6, line.sound === 'knock' ? 0.8 : 1)
  }
  if (done >= beats) line.rung = true
}

// ---- drawing
function vrFace(g, mc, line, look, x, y, talking) {
  const figure = FD_FIGURES[line.who]
  if (!figure) return
  const now = Date.now()
  const at = { pose: g.pose(), buffers: g.bufferSource(), light: 15728880, level: mc.level, items: mc.getItemRenderer() }
  const nod = [['YP', 14 + Math.sin(now / 1700) * 4], ['XP', Math.sin(now / 1100) * 1.5 + (talking ? Math.sin(now / 130) * 1.2 : 0)]]
  g.enableScissor(x, y, x + look.face[2], y + look.face[3])
  at.pose.pushPose()
  at.pose.translate(x + look.face[2] / 2, y + look.low, 100)
  at.pose.scale(look.size, -look.size, look.size)
  VR_LIGHTS.setupForFlatItems()
  fdPart(at, figure.id + '_body', figure.neck, [['YP', 14]])
  if (figure.hair) fdPart(at, figure.id + '_hair', figure.neck, [['YP', 14 + Math.sin(now / 1700) * 1.4]])
  fdPart(at, figure.id + (line.face && (line.sound !== 'beat' || line.struck) ? '_head_' + line.face : now % FD_BLINK[0] < FD_BLINK[1] ? '_head_blink' : '_head'), figure.neck, nod)
  if (figure.top) fdPart(at, figure.id + '_top', figure.neck, nod, figure.top)
  g.flush()
  VR_LIGHTS.setupFor3DItems()
  at.pose.popPose()
  g.disableScissor()
}

function vrWords(g, mc, line, x, y, step, letters) {
  let left = letters
  line.rows.forEach((words, i) => {
    if (left > 0) g[VW_DRAW_STRING](mc.font, words.slice(0, left), x, y + i * step, VR_INK, false)
    left -= words.length
  })
}

function vrBox(g, mc, line, look, x, y, age, row) {
  const letters = Math.floor(age / VR_LETTER)
  VR_GL.enableBlend()
  g.blit(VR_PICTURE, x, y, 0, look.v, VR_WIDE, look.high, 256, 128)
  if (row) {
    VR_GL.setShaderColor((line.colour >> 16 & 255) / 255, (line.colour >> 8 & 255) / 255, (line.colour & 255) / 255, 1)
    g.blit(VR_PICTURE, x + 32, y + 4, 180, 56, 2, 26, 256, 128)
    VR_GL.setShaderColor(1, 1, 1, 1)
  } else g[VW_DRAW_STRING](mc.font, vrName(line), x + look.text[0] - 3, y + 5, VR_INK, false)
  vrWords(g, mc, line, x + look.text[0], y + (row ? line.rows.length > 2 ? 4 : 8 : look.text[1]), row ? 9 : 10, letters + (row ? vrName(line).length + 1 : 0))
  vrFace(g, mc, line, look, x + look.face[0], y + look.face[1], letters < line.letters)
}

// How far out it is, 0 to 1.
function vrOut(age, until) { return 1 - Math.pow(1 - Math.max(0, Math.min(1, age / VR_SLIDE, until / VR_SLIDE)), 3) }

function vrDraw(g) {
  const mc = VR_MINECRAFT.getInstance()
  if (!mc.level || !mc.player || !vrTalk && vrWaiting.length === 0 || awNow || awPages.length > 0) return
  vrSeen = true
  if (!vrTalk) {
    vrTalk = vrWaiting.shift()
    vrPlan(g, mc, vrTalk)
  }
  const age = vrClock - vrTalk.born + mc.getFrameTime()
  const over = vrTalk.end + (vrTalk.cut ? 0 : VR_SLIDE)
  if (age >= over) { vrTalk = null; return }
  const right = mc.getWindow().getGuiScaledWidth()
  const left = vrTalk.cut ? 99 : over - age
  const begun = vrTalk.lines.filter(line => age >= line.from)
  const newest = begun[begun.length - 1]
  const room = Math.max(2, Math.min(4, Math.floor((mc.getWindow().getGuiScaledHeight() - VR_TOP - 60) / VR_STEP)))
  vrHear(mc, newest, age - newest.from)
  g.pose().pushPose()
  g.pose().translate(0, 0, 50)
  if (vrTalk.kind === 'group') {
    begun.slice(-room).forEach((line, i) => { vrBox(g, mc, line, VR_ROW, right - Math.round((VR_WIDE + 6) * vrOut(age - line.from, left)), VR_TOP + i * VR_STEP, age - line.from, true) })
  } else vrBox(g, mc, newest, VR_ONE, right - Math.round((VR_WIDE + 6) * vrOut(age, left)), VR_TOP, age - newest.from, false)
  g.pose().popPose()
}

global.EG_RADIO_DRAW = g => { vrTry(() => vrDraw(g)) }
