// Expedition Guild: talking to a department head
//
// The camera steps up to the counter, the head stands on the left and what they
// say and buy floats on the right (Project Maintainer, 2026-12-23, after the
// transform bench). server_scripts/eg_guild_npc.js sends everything shown here
// and checks every click; this file only draws it.
//
// The camera, the step up to the counter and leaving come from bsEnter / bsStop
// (eg_repair_bench_scene.js), closing and the mouse from bdLeaving's way of
// doing it (eg_transform_bench_scene.js). Client scripts share one scope.
//
// The server waits for egsf_npc_seen: without it the talk opens as a book, so a
// broken window never stops anybody from handing in.

// From the middle of the screen, in GUI pixels; smaller screens shrink it.
const GT_ROOM = [400, 240]
const GT_LEFT = 14
const GT_WIDE = 176
const GT_SAY = { top: -112, high: 54 }
const GT_ROW = { top: -50, high: 27, step: 31, count: 4 }
const GT_CARD = { top: -50, high: 40, step: 43, count: 3 }   // rows of three lines: the classes at the reception
const GT_LINES = { top: -50, high: 22, step: 25, count: 5 }  // rows of one line: a piece and what it takes
const GT_BUTTON = { top: 80, high: 18 }
const GT_TIP = { left: -188, bottom: 98, wide: 176 }   // what the order under the mouse is about, below the face
const GT_LINE = 162                     // width of a line of speech
const GT_LETTERS = 2                    // letters a tick
const GT_PLATE = 0xB0141220 | 0
const GT_PLATE_HOVER = 0xD0263A66 | 0
const GT_PLATE_SAY = 0xC80E0C18 | 0
const GT_PLATE_TIP = 0xE80E0C18 | 0
const GT_PLATE_ERRAND = 0xB82C2140 | 0    // the head's own errand, above the rest
const GT_EDGE = 0xFF8A6A1F | 0
const GT_EDGE_HOVER = 0xFFFFD166 | 0
const GT_EDGE_DIM = 0xFF3A3A48 | 0
const GT_GOLD = 0xFFD166
const GT_WHITE = 0xFFFFFF
const GT_GRAY = 0xA0A5B1
const GT_GREEN = 0x8BE28B

const gtView = { eye: [1.05, 0.1, 1.62], look: [-1, 0.78, 1.38] }
const GT_KIND = { stand: 1.45, face: 1.45, first: gtView, third: gtView, bars: false, left: player => gtClose(), leaving: player => gtLeaving(player) }
const gtState = { talk: null, lines: [], page: 0, since: 0, got: 0, icons: {}, widths: {} }
global.EG_TALK_OPEN = false

// ---- opening and leaving
function gtReceive(player, data) {
  if (Number(data.getInt('open')) === 1) {
    player.sendData('egsf_npc_seen', {})
    if (!global.EG_TALK_OPEN) gtOpen(player, data)
  }
  if (!global.EG_TALK_OPEN) return
  const said = gtState.talk ? gtState.talk.line : null
  const shelf = gtState.talk ? gtState.talk.shelf + gtState.talk.pick : null
  gtState.talk = JSON.parse(String(data.getString('talk')))
  gtState.got = Date.now()
  if (gtState.talk.shelf + gtState.talk.pick !== shelf) gtState.page = 0
  if (global.EG_FIGURE_FACE) global.EG_FIGURE_FACE[gtState.talk.who] = gtState.talk.face
  if (gtState.talk.line === said) return
  gtState.lines = null
  gtState.since = Date.now()
}

function gtOpen(player, data) {
  // where the head stands, seen from the counter: [behind, to the right]
  const back = Number(data.getDouble('back'))
  const right = Number(data.getDouble('right'))
  gtView.look = [-back, right + 0.78, 1.38]
  gtView.eye = [1.05, right + 0.1, 1.62]
  // the upgrade altar has nobody behind it: it is what stands on the left itself
  if (Number(data.getInt('nobody')) === 1) {
    gtView.look = [0, 0.95, 1.2]
    gtView.eye = [2, 0.6, 1.75]
  }
  bsEnter(player, GT_KIND, data, 1000000)
  gtState.talk = null
  gtState.page = 0
  global.EG_TALK_OPEN = true
  global.EG_TALK_HUD(false)
  VW_MINECRAFT.getInstance().mouseHandler.releaseMouse()
}

function gtClose() {
  const mc = VW_MINECRAFT.getInstance()
  global.EG_TALK_OPEN = false
  global.EG_TALK_HUD(true)
  if (global.EG_FIGURE_FACE && gtState.talk) global.EG_FIGURE_FACE[gtState.talk.who] = ''
  if (!mc.screen) mc.mouseHandler.grabMouse()
}

// Escape opens the pause screen: here it only means leaving.
function gtLeaving(player) {
  const mc = VW_MINECRAFT.getInstance()
  if (!mc.screen || String(mc.screen.getClass().getName()) !== 'net.minecraft.client.gui.screens.PauseScreen') return false
  mc.setScreen(null)
  return true
}

// ---- text
// The font measures: drawString returns where the text ends (as vwText does),
// once for every letter, out of view.
function gtWidth(graphics, mc, text) {
  return text.split('').reduce((sum, ch) => {
    if (gtState.widths[ch] === undefined) gtState.widths[ch] = graphics[VW_DRAW_STRING](mc.font, ch, -5000, -5000, 0xFFFFFF, false) + 5000
    return sum + gtState.widths[ch]
  }, 0)
}

// What stays together: an English word, or one character, with the marks that
// open before it and close after it.
const GT_PIECE = /[「『（]*(?:[!-~]+|[\s\S])[，。、！？」』；：… ]*/g

function gtWrap(graphics, mc, text) {
  const lines = ['']
  text.match(GT_PIECE).forEach(piece => {
    const last = lines[lines.length - 1]
    if (last && gtWidth(graphics, mc, last + piece) > GT_LINE) lines.push(piece)
    else lines[lines.length - 1] = last + piece
  })
  return lines
}

function gtText(graphics, mc, text, x, y, colour) {
  const pose = graphics.pose()
  pose.pushPose()
  pose.translate(0, 0, 300)
  graphics[VW_DRAW_STRING](mc.font, text, Math.round(x), Math.round(y), colour, true)
  pose.popPose()
}

function gtIcon(id, tag) {
  const key = id + (tag || '')
  if (!gtState.icons[key]) gtState.icons[key] = tag ? Item.of(id, tag) : Item.of(id)
  return gtState.icons[key]
}

function gtItem(graphics, id, x, y, scale, tag) {
  const pose = graphics.pose()
  pose.pushPose()
  pose.translate(x, y, 0)
  pose.scale(scale, scale, 1)
  graphics.renderItem(gtIcon(id, tag), 0, 0)
  pose.popPose()
}

function gtPlate(graphics, x, y, wide, high, fill, edge) {
  graphics.fill(x, y, x + wide, y + high, fill)
  graphics.fill(x, y, x + wide, y + 1, edge)
  graphics.fill(x, y + high - 1, x + wide, y + high, edge)
  graphics.fill(x, y, x + 1, y + high, edge)
  graphics.fill(x + wide - 1, y, x + wide, y + high, edge)
}

// ---- what is where
function gtScale(mc) {
  const window = mc.getWindow()
  return Math.min(1, window.getGuiScaledWidth() / GT_ROOM[0], window.getGuiScaledHeight() / GT_ROOM[1])
}

function gtMouse(mc) {
  const window = mc.getWindow()
  const scale = window.getGuiScaledWidth() / window.getScreenWidth() / gtScale(mc)
  return [(mc.mouseHandler.xpos() - window.getScreenWidth() / 2) * scale, (mc.mouseHandler.ypos() - window.getScreenHeight() / 2) * scale]
}

function gtGrid() {
  const first = gtState.talk.rows[0] || {}
  return first.card ? GT_CARD : first.line ? GT_LINES : GT_ROW
}

function gtPages() {
  return Math.max(1, Math.ceil(gtState.talk.rows.length / gtGrid().count))
}

// Whether the mouse is on the row that is i-th on this page.
function gtOnRow(mouse, i) {
  const grid = gtGrid()
  return gtInside(mouse, GT_LEFT, grid.top + i * grid.step, GT_WIDE, grid.high)
}

function gtRows() {
  return gtState.talk.rows.slice(gtState.page * gtGrid().count, (gtState.page + 1) * gtGrid().count)
}

// The buttons below: what they say and do.
function gtButtons() {
  // in front of a shelf of the shop the first button goes back to all of them
  const buttons = [gtState.talk.shelf >= 0 ? { text: '返回', action: 'home' } : { text: gtState.talk.ask || '聊聊', action: 'talk' }]
  if (gtPages() > 1) buttons.push({ text: `下一頁 ${gtState.page + 1}/${gtPages()}`, action: 'page' })
  buttons.push({ text: '離開', action: 'leave' })
  const wide = (GT_WIDE - 4 * (buttons.length - 1)) / buttons.length
  return buttons.map((button, i) => Object.assign(button, { x: GT_LEFT + i * (wide + 4), y: GT_BUTTON.top, wide: wide, high: GT_BUTTON.high }))
}

function gtInside(mouse, x, y, wide, high) {
  return mouse[0] >= x && mouse[0] < x + wide && mouse[1] >= y && mouse[1] < y + high
}

// Seconds until this order opens again, counted on from what the server said.
function gtWait(row) {
  return Math.max(0, Math.ceil((row.wait - (Date.now() - gtState.got)) / 1000))
}

function gtClick(button) {
  const mc = VW_MINECRAFT.getInstance()
  if (button === 1) return bsStop(mc.player)
  if (button !== 0 || !gtState.talk) return
  const mouse = gtMouse(mc)
  gtRows().forEach((row, i) => {
    if (gtOnRow(mouse, i) && gtWait(row) === 0) mc.player.sendData('egsf_npc_do', { action: 'give', index: row.index })
  })
  const pressed = gtButtons().filter(b => gtInside(mouse, b.x, b.y, b.wide, b.high))[0]
  if (!pressed) return
  if (pressed.action === 'leave') bsStop(mc.player)
  else if (pressed.action === 'page') gtState.page = (gtState.page + 1) % gtPages()
  else mc.player.sendData('egsf_npc_do', { action: pressed.action, index: 0 })
}

// ---- drawing
function gtDraw(graphics) {
  const mc = VW_MINECRAFT.getInstance()
  if (!gtState.talk || mc.screen) return
  const grown = Math.max(0, (bsShare(mc.getFrameTime()) - 0.4) / 0.6)
  if (grown <= 0) return
  const pose = graphics.pose()
  const scale = gtScale(mc)
  const mouse = gtMouse(mc)
  pose.pushPose()
  pose.translate(mc.getWindow().getGuiScaledWidth() / 2, mc.getWindow().getGuiScaledHeight() / 2, 0)
  pose.scale(scale, scale, 1)
  VW_RENDER.enableBlend()
  gtDrawSpeech(graphics, mc, grown)
  gtRows().forEach((row, i) => gtDrawRow(graphics, mc, row, i, mouse, grown))
  gtButtons().forEach(button => gtDrawButton(graphics, mc, button, mouse, grown))
  gtDrawTip(graphics, mc, mouse)
  pose.popPose()
}

// Slides in from the right, the lower the later, then floats a little.
function gtShift(index, grown) {
  const late = Math.max(0, Math.min(1, grown * 1.6 - index * 0.12))
  return [(1 - late) * 60, Math.sin(Date.now() / 1100 + index * 1.3) * 0.9]
}

function gtMoved(graphics, index, grown, draw) {
  const shift = gtShift(index, grown)
  const pose = graphics.pose()
  pose.pushPose()
  pose.translate(shift[0], shift[1], 0)
  draw()
  pose.popPose()
}

function gtDrawSpeech(graphics, mc, grown) {
  gtMoved(graphics, 0, grown, () => {
    gtPlate(graphics, GT_LEFT, GT_SAY.top, GT_WIDE, GT_SAY.high, GT_PLATE_SAY, GT_EDGE)
    gtText(graphics, mc, gtState.talk.name, GT_LEFT + 7, GT_SAY.top + 6, GT_GOLD)
    gtDrawSaid(graphics, mc)
  })
}

// Letter by letter.
function gtDrawSaid(graphics, mc) {
  if (!gtState.lines) gtState.lines = gtWrap(graphics, mc, gtState.talk.line)
  let left = Math.floor((Date.now() - gtState.since) / 50 * GT_LETTERS)
  gtState.lines.forEach((line, i) => {
    if (left > 0) gtText(graphics, mc, line.slice(0, left), GT_LEFT + 7, GT_SAY.top + 18 + i * 11, GT_WHITE)
    left -= line.length
  })
}

// Grows upwards from the lower edge, so a long text does not reach the face.
function gtDrawTip(graphics, mc, mouse) {
  const row = gtRows().filter((r, i) => gtOnRow(mouse, i))[0]
  if (!row || !row.tip) return
  if (!row.lines) row.lines = gtWrap(graphics, mc, row.tip)
  const high = row.lines.length * 11 + 11
  gtPlate(graphics, GT_TIP.left, GT_TIP.bottom - high, GT_TIP.wide, high, GT_PLATE_TIP, GT_EDGE)
  row.lines.forEach((line, i) => gtText(graphics, mc, line, GT_TIP.left + 7, GT_TIP.bottom - high + 7 + i * 11, GT_WHITE))
}

// Attachments and the like: only the client knows what they are called.
function gtName(row) {
  if (!row.name) row.name = String(gtIcon(row.icon, row.tag).getHoverName().getString())
  return row.name
}

function gtDrawRow(graphics, mc, row, i, mouse, grown) {
  const grid = gtGrid()
  const y = grid.top + i * grid.step
  const wait = gtWait(row)
  const here = wait === 0 && gtOnRow(mouse, i)
  const ready = row.done || row.have >= row.need
  gtMoved(graphics, i + 1, grown, () => {
    gtPlate(graphics, GT_LEFT, y, GT_WIDE, grid.high, here ? GT_PLATE_HOVER : row.errand ? GT_PLATE_ERRAND : GT_PLATE, here || row.errand ? GT_EDGE_HOVER : wait > 0 ? GT_EDGE_DIM : GT_EDGE)
    gtItem(graphics, row.icon, GT_LEFT + 6, y + (grid.high - 17) / 2, 1, row.tag)
    gtText(graphics, mc, gtName(row), GT_LEFT + 28, y + (row.line ? 7 : 5), wait > 0 ? GT_GRAY : row.errand ? GT_GOLD : GT_WHITE)
    if (row.line) gtText(graphics, mc, row.side, GT_LEFT + GT_WIDE - 7 - gtWidth(graphics, mc, row.side), y + 7, ready ? GT_GREEN : GT_GRAY)
    else gtText(graphics, mc, gtRowNote(row, wait, here), GT_LEFT + 28, y + 15, wait > 0 ? GT_GRAY : ready && !row.card ? GT_GREEN : GT_GRAY)
    if (row.card) gtText(graphics, mc, row.more, GT_LEFT + 28, y + 26, ready ? GT_GREEN : GT_GRAY)
    row.pay.forEach((pay, k) => gtDrawPay(graphics, mc, pay, GT_LEFT + GT_WIDE - 40 - k * 36, y + 5))
  })
}

function gtRowNote(row, wait, here) {
  if (row.note) return row.note
  const again = row.buy ? '再賣' : '再收'
  if (wait > 60) return `${Math.ceil(wait / 60)} 分鐘後${again}`
  if (wait > 0) return `${wait} 秒後${again}`
  if (row.buy) return row.have >= row.need ? '點一下買' : `還差 ${row.need - row.have} 枚`
  if (row.done) return '點一下領錢'
  if (row.kills) return `打倒 ${row.have} / ${row.need}`
  const count = `${row.have} / ${row.need}`
  return here && row.have > 0 ? `${count}　點一下交貨` : count
}

function gtDrawPay(graphics, mc, pay, x, y) {
  gtItem(graphics, pay[0], x, y, 1)
  gtText(graphics, mc, `×${pay[1]}`, x + 18, y + 5, GT_GOLD)
}

function gtDrawButton(graphics, mc, button, mouse, grown) {
  const here = gtInside(mouse, button.x, button.y, button.wide, button.high)
  gtMoved(graphics, GT_ROW.count + 1, grown, () => {
    gtPlate(graphics, Math.round(button.x), button.y, Math.round(button.wide), button.high, here ? GT_PLATE_HOVER : GT_PLATE, here ? GT_EDGE_HOVER : GT_EDGE)
    gtText(graphics, mc, button.text, button.x + (button.wide - gtWidth(graphics, mc, button.text)) / 2, button.y + 5, here ? GT_GOLD : GT_WHITE)
  })
}

global.EG_TALK_DRAW = graphics => bsGuard('talk', () => gtDraw(graphics))
global.EG_TALK_CLICK = button => bsGuard('talk click', () => gtClick(button))
NetworkEvents.dataReceived('egsf_npc_talk', event => bsGuard('talk open', () => gtReceive(event.player, event.data)))
