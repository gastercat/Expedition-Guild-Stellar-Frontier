// Expedition Guild: the transform bench's discs
//
// docs/design/11_EGSF_Guild_Arsenal.md §10.
// Players cannot get the weapon yet: its quests come later.
// The camera goes to the bench (bsEnter, eg_repair_bench_scene.js) and the
// weapon's forms float round it as discs, the four it carries below (Project
// Maintainer, 2026-12-20, after the floating choices of an enchanting scene).
// Click a place, then the form that goes there; one that is carried already
// changes places. Every click counts at once: server_scripts/
// eg_vanguard_forms_bench.js checks and writes it, and the discs show what is on
// the weapon. Right click, walking, Escape or being hurt ends it.
//
// The discs are drawn on the HUD, not in the world: the mouse hits them exactly
// and no block can hide them. Their pictures, one for each state and step of the
// turning ring: scripts/art/build_form_discs.py. Text, icons, the known forms
// and the loadout come from the wheel (vw*, eg_vanguard_forms_wheel.js); client
// scripts share one scope.

const BD_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const BD_TEXTURE = new BD_RL('egsf', 'textures/gui/form_discs.png')
const BD_FRAME = 96
const BD_STEPS = 8
const BD_STATES = ['idle', 'carried', 'hover', 'locked', 'slot', 'chosen']
const BD_WIDE = BD_FRAME * BD_STEPS
const BD_HIGH = BD_FRAME * BD_STATES.length
// Middles, from the middle of the screen, in GUI pixels. The smallest screen is
// 320 by 240; narrower than BD_ROOM everything shrinks.
const BD_FORMS = [[-160, 8], [-140, -48], [-78, -86], [0, -92], [78, -86], [140, -48], [160, 8]]
const BD_PLACES = [[-66, 78], [-22, 78], [22, 78], [66, 78]]
const BD_FORM_SIZE = 44
const BD_PLACE_SIZE = 38
const BD_ROOM = [384, 238]
const BD_PLATE = 0xA0141220 | 0     // behind the two lines, which stand in front of the weapon
const BD_VIEW = { eye: [1.3, 0, 1.55], look: [0, 0, 1.4] }
const BD_KIND = { stand: 1.75, face: 1.4, first: BD_VIEW, third: BD_VIEW, bars: false, left: player => bdClose(), leaving: player => bdLeaving(player) }
const bdState = { place: 0 }
global.EG_DISCS_OPEN = false

// Holding the button clicks the bench again and again.
function bdOpen(player, data) {
  if (global.EG_DISCS_OPEN) return
  bsEnter(player, BD_KIND, data, 1000000)
  bdState.place = 0
  global.EG_DISCS_OPEN = true
  VW_MINECRAFT.getInstance().mouseHandler.releaseMouse()
}

function bdClose() {
  const mc = VW_MINECRAFT.getInstance()
  global.EG_DISCS_OPEN = false
  if (!mc.screen) mc.mouseHandler.grabMouse()
}

// Escape opens the pause screen: here it only means leaving.
function bdLeaving(player) {
  const mc = VW_MINECRAFT.getInstance()
  if (mc.screen && String(mc.screen.getClass().getName()) === 'net.minecraft.client.gui.screens.PauseScreen') {
    mc.setScreen(null)
    return true
  }
  return !vwFind(player)
}

// ---- what is where
function bdScale(mc) {
  const window = mc.getWindow()
  return Math.min(1, window.getGuiScaledWidth() / BD_ROOM[0], window.getGuiScaledHeight() / BD_ROOM[1])
}

function bdMouse(mc) {
  const window = mc.getWindow()
  const scale = window.getGuiScaledWidth() / window.getScreenWidth() / bdScale(mc)
  return [(mc.mouseHandler.xpos() - window.getScreenWidth() / 2) * scale, (mc.mouseHandler.ypos() - window.getScreenHeight() / 2) * scale]
}

function bdHit(points, size, mouse) {
  let hit = -1
  points.forEach((at, index) => {
    const x = mouse[0] - at[0]
    const y = mouse[1] - at[1]
    if (x * x + y * y <= size * size / 4) hit = index
  })
  return hit
}

// All forms of the weapon, the numbers it carries, and what the mouse points at.
function bdLook(mc) {
  const found = mc.player ? vwFind(mc.player) : null
  if (!found) return null
  const id = found.now.id
  const set = global.EG_FORM_SETS.filter(forms => forms.some(form => form.id === id))[0]
  const mouse = bdMouse(mc)
  return {
    set: set, held: found.held, now: found.now, carried: found.numbers,
    form: bdHit(BD_FORMS.slice(0, set.length), BD_FORM_SIZE, mouse),
    place: bdHit(BD_PLACES.slice(0, found.numbers.length), BD_PLACE_SIZE, mouse)
  }
}

function bdClick(button) {
  const mc = VW_MINECRAFT.getInstance()
  if (button === 1) return bsStop(mc.player)
  if (button !== 0) return
  const look = bdLook(mc)
  if (!look) return
  if (look.place >= 0) {
    bdState.place = look.place
    mc.player.sendData('egsf_forms_place', { place: look.place, form: -1 })
  } else if (look.form >= 0 && vwState.known.indexOf(look.form) >= 0) {
    mc.player.sendData('egsf_forms_place', { place: bdState.place, form: look.form })
  }
}

// ---- drawing
function bdDraw(graphics) {
  const mc = VW_MINECRAFT.getInstance()
  const look = bdLook(mc)
  if (!look || mc.screen) return
  // they grow out of the bench while the camera comes closer
  const grown = Math.max(0, (bsShare(mc.getFrameTime()) - 0.35) / 0.65)
  if (grown <= 0) return
  const pose = graphics.pose()
  const scale = bdScale(mc) * (0.6 + 0.4 * grown)
  pose.pushPose()
  pose.translate(mc.getWindow().getGuiScaledWidth() / 2, mc.getWindow().getGuiScaledHeight() / 2, 0)
  pose.scale(scale, scale, 1)
  VW_RENDER.enableBlend()
  look.set.forEach((form, number) => bdDrawForm(graphics, mc, look, form, number, grown))
  look.carried.forEach((number, place) => bdDrawPlace(graphics, mc, look, look.set[number], place, grown))
  bdDrawText(graphics, mc, look)
  pose.popPose()
}

// Everything floats a little, each disc in its own time.
function bdBob(index) {
  return Math.sin(Date.now() / 900 + index * 1.7) * 1.6
}

function bdDisc(graphics, state, x, y, size, index) {
  const pose = graphics.pose()
  const step = Math.floor(Date.now() / 120 + index * 3) % BD_STEPS
  pose.pushPose()
  pose.translate(x, y, 0)
  pose.scale(size / BD_FRAME, size / BD_FRAME, 1)
  graphics.blit(BD_TEXTURE, -BD_FRAME / 2, -BD_FRAME / 2, step * BD_FRAME, BD_STATES.indexOf(state) * BD_FRAME, BD_FRAME, BD_FRAME, BD_WIDE, BD_HIGH)
  pose.popPose()
}

function bdIcon(graphics, look, form, x, y, scale) {
  const pose = graphics.pose()
  pose.pushPose()
  pose.translate(x, y, 0)
  pose.scale(scale, scale, 1)
  graphics.renderItem(vwIcon(form, look.held), -8, -8)
  pose.popPose()
}

// In front of the icons, which are 150 deep (GuiGraphics#renderItem).
function bdText(graphics, mc, text, x, y, colour) {
  const pose = graphics.pose()
  pose.pushPose()
  pose.translate(0, 0, 300)
  vwText(graphics, mc, text, x, y, colour)
  pose.popPose()
}

function bdDrawForm(graphics, mc, look, form, number, grown) {
  const known = vwState.known.indexOf(number) >= 0
  const place = look.carried.indexOf(number)
  const x = BD_FORMS[number][0] * grown
  const y = BD_FORMS[number][1] * grown + bdBob(number)
  const here = look.form === number
  bdDisc(graphics, !known ? 'locked' : here ? 'hover' : place >= 0 ? 'carried' : 'idle', x, y, here ? BD_FORM_SIZE + 4 : BD_FORM_SIZE, number)
  bdIcon(graphics, look, form, x, y, here ? 1.7 : 1.5)
  bdText(graphics, mc, known ? form.name : `${form.name}（未學）`, x, y + BD_FORM_SIZE / 2 + 1, !known ? 0x8A8C98 : place >= 0 ? 0xFFD166 : 0xFFFFFF)
  if (known && place >= 0) bdText(graphics, mc, String(place + 1), x + 15, y - 20, 0xFFD166)
}

function bdDrawPlace(graphics, mc, look, form, place, grown) {
  const x = BD_PLACES[place][0] * grown
  const y = BD_PLACES[place][1] * grown
  const chosen = place === bdState.place
  bdDisc(graphics, chosen ? 'chosen' : 'slot', x, y, look.place === place ? BD_PLACE_SIZE + 4 : BD_PLACE_SIZE, place + 10)
  bdIcon(graphics, look, form, x, y, 1.3)
  bdText(graphics, mc, String(place + 1), x - 14, y - 18, chosen ? 0xFFD166 : 0xC9CBD6)
}

// Two lines about what the mouse points at, and how to leave.
function bdDrawText(graphics, mc, look) {
  const lines = bdLines(look)
  graphics.fill(-104, 28, 104, 54, BD_PLATE)
  bdText(graphics, mc, lines[0], 0, 32, 0xFFD166)
  bdText(graphics, mc, lines[1], 0, 43, 0xFFFFFF)
  bdText(graphics, mc, '左鍵選取，右鍵離開', 0, 104, 0xA0A5B1)
}

function bdLines(look) {
  if (look.place >= 0) return [`第 ${look.place + 1} 格：${look.set[look.carried[look.place]].name}`, look.place === bdState.place ? '正在換這一格' : '點一下，換這一格']
  if (look.form < 0) return [`正在換第 ${bdState.place + 1} 格`, '從上面挑一個型態放進來']
  const form = look.set[look.form]
  if (vwState.known.indexOf(look.form) < 0) return [`${form.name}（還沒學會）`, `從這裡學：${form.source}`]
  const at = look.carried.indexOf(look.form)
  const what = at === bdState.place ? '已經在這一格' : at >= 0 ? `跟第 ${at + 1} 格對調` : `放進第 ${bdState.place + 1} 格`
  return [`${form.name}：${what}`, form.note]
}

global.EG_DISCS_DRAW = graphics => bsGuard('discs', () => bdDraw(graphics))
global.EG_DISCS_CLICK = button => bsGuard('click', () => bdClick(button))
NetworkEvents.dataReceived('egsf_forms_scene', event => bsGuard('open', () => bdOpen(event.player, event.data)))
