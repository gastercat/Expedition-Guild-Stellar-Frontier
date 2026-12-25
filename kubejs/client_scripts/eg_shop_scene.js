// Expedition Guild: Lightman's Currency screens that float beside their block
//
// Project Maintainer, 2026-12-26: the shops should feel like talking to a
// department head (eg_guild_talk_scene.js). The camera leans in to the block and
// the screen floats on the right as a dark see-through plate, larger than other
// screens, without the dark sheet over the world. The tabs are a menu with
// words, so nobody has to guess what a picture means.
// It stays Lightman's own screen: every click, slot and coin goes its way, this
// file only moves and dresses it. The ATM is the first one.
//
// How (lightmanscurrency 2.3.0.6 and forge 47.4.10, javap):
// - EasyMenuScreen#recalculateCorner puts the panel at (width - its width) / 2.
//   It runs in Screen#init, between ScreenEvent.Init.Pre and .Post, so a wider
//   `width` in between moves the panel and all its widgets, and the mouse still
//   fits. JEI sees the real width and uses what is left of the right side.
// - Larger: the window's GUI scale itself, from Init.Pre until Closing. The mouse
//   and every other mod read it from the window, so all of them agree.
// - Screen#renderBackground fills width by height with the dark sheet and then
//   posts BackgroundRendered: with width 0 until then nothing is filled.
// - The panel is drawn right after that without touching the blend state, so
//   blending is turned on there (scripts/art/build_lc_gui.py, FLOATING).
// - Its text is 0x404040. The fog colour does nothing in a GUI, so it carries a
//   mark that assets/minecraft/shaders/core/rendertype_text.* looks for.
// - The tab buttons (TabButton) are taken off the screen (EasyMenuScreen#
//   removeChild) and get their click from the menu; hiding them does not last,
//   their addons show them again every frame.
//
// Without its block (the portable ATM) a screen floats and the camera stays.
// Client scripts share one scope: bs* is eg_repair_bench_scene.js, gt* and GT_*
// eg_guild_talk_scene.js, VW_* eg_vanguard_forms_wheel.js.

const EX_MINECRAFT = Java.loadClass('net.minecraft.client.Minecraft')
const EX_RENDER = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem')
const EX_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const EX_SCREENS = 'io.github.lightman314.lightmanscurrency.client.gui.screen.inventory.'
const EX_TAB_BUTTON = 'io.github.lightman314.lightmanscurrency.client.gui.widget.button.tab.TabButton'
const EX_ICONS = new EX_RL('egsf', 'textures/gui/shop_menu_icons.png')
const EX_ICON_COUNT = 7
const EX_RIGHT = 40         // free space right of the panel, in GUI pixels
const EX_SHARE = 0.74       // of the window's height, for the panel
const EX_SLIDE = 28         // how far the panel comes in from
const EX_SLIDE_MS = 220
const EX_MARK = [0.1234, 0.5678, 0.9012]
const EX_MENU = { wide: 76, high: 22, step: 25, gap: 4, icon: 3, text: 23 }

// The view is from the block's middle, [back, right, up] as in bsPoint. It looks
// past the block's right side, which puts the block left of the panel.
const exView = (eye, look) => ({ stand: 0, face: 0, first: { eye: eye, look: look }, third: { eye: eye, look: look }, bars: false, still: true, left: player => exLeft(), leaving: player => !exState.screen })
const EX_KINDS = {}
// tabs: the class of the tab -> its words and its picture in EX_ICONS
EX_KINDS[EX_SCREENS + 'ATMScreen'] = {
  wide: 176, high: 243, block: 'lightmanscurrency:atm', view: exView([2.2, 0.15, 1.4], [0, 0.62, 1.05]),
  tabs: {
    ExchangeTab: ['換面額', 0], SelectionTab: ['選擇帳戶', 1], InteractionTab: ['存錢領錢', 2], NotificationTab: ['餘額通知', 3],
    LogTab: ['帳戶紀錄', 4], TransferTab: ['轉帳', 5], SalaryTab: ['發薪水', 6]
  }
}

const EX_FRONT = { north: [0, 1], south: [0, -1], west: [1, 0], east: [-1, 0] }   // the way from the block to who placed it
const exState = { screen: null, kind: null, wide: 0, since: 0, slid: 0, menu: [], broken: false }
global.EG_SHOP_OPEN = false

function exGuard(label, action) {
  if (exState.broken) return
  try {
    return action()
  } catch (e) {
    // the plain screen always works: give everything back and stay out of the way
    exState.broken = true
    console.error(`[eg_shop_scene] ${label}: ${e}`)
    if (exState.screen) exState.menu.forEach(entry => exState.screen.addChild(entry.button))
    if (exState.screen && exState.wide) exState.screen.width = exState.wide
    exEnd()
  }
}

// ---- opening and leaving
function exInit(screen, before) {
  const kind = EX_KINDS[String(screen.getClass().getName())]
  if (!kind) return
  if (!before) {
    screen.width = exState.wide
    exFindTabs(screen, kind)
    return
  }
  exLarger(screen, kind)
  exState.wide = screen.width
  const shift = Math.max(0, Math.floor((screen.width - kind.wide) / 2) - EX_RIGHT)
  screen.width = screen.width + shift * 2
  if (exState.screen === screen) return     // only a new window size
  exState.screen = screen
  exState.kind = kind
  exState.since = Date.now()
  global.EG_SHOP_OPEN = true
  global.EG_TALK_HUD(false)
  exLook(kind)
}

function exScale(mc) {
  return mc.getWindow().calculateScale(mc.options.guiScale().get(), mc.isEnforceUnicode())
}

// Whole steps only, so pixels stay square; never smaller than the player's own.
function exLarger(screen, kind) {
  const mc = EX_MINECRAFT.getInstance()
  const window = mc.getWindow()
  const own = exScale(mc)
  const scale = Math.max(own, Math.floor(window.getHeight() * EX_SHARE / kind.high))
  window.setGuiScale(scale)
  screen.width = window.getGuiScaledWidth()
  screen.height = window.getGuiScaledHeight()
}

// Leans in when the screen belongs to the block the player looks at.
function exLook(kind) {
  const mc = EX_MINECRAFT.getInstance()
  const hit = mc.hitResult
  if (!mc.player || !hit || String(hit.getType()) !== 'BLOCK') return
  const block = mc.player.level.getBlock(hit.getBlockPos())
  if (String(block.id) !== kind.block) return
  const front = EX_FRONT[String(block.properties.get('facing'))]
  if (!front) return
  const data = { x: block.x, y: block.y - (String(block.properties.get('bottom')) === 'false' ? 1 : 0), z: block.z, dx: front[0], dz: front[1] }
  bsEnter(mc.player, kind.view, { getInt: key => data[key] }, 1000000)
}

function exEnd() {
  if (!exState.screen) return
  const mc = EX_MINECRAFT.getInstance()
  exState.screen = null
  exState.menu = []
  global.EG_SHOP_OPEN = false
  mc.getWindow().setGuiScale(exScale(mc))
  global.EG_TALK_HUD(true)
}

function exLeft() {}

ClientEvents.tick(event => exGuard('tick', () => {
  if (exState.screen && EX_MINECRAFT.getInstance().screen !== exState.screen) exEnd()
}))

// ---- the menu
// A tab this file does not know keeps its own button.
function exFindTabs(screen, kind) {
  exState.menu = []
  screen.children().forEach(child => {
    if (String(child.getClass().getName()) !== EX_TAB_BUTTON) return
    const words = kind.tabs[String(child.tab.getClass().getSimpleName())]
    if (!words) return
    exState.menu.push({ button: child, text: words[0], icon: words[1] })
  })
  exState.menu.forEach(entry => screen.removeChild(entry.button))
}

function exMenuAt(screen, index) {
  return { x: screen.getGuiLeft() - EX_MENU.gap - EX_MENU.wide, y: screen.getGuiTop() + index * EX_MENU.step }
}

function exMenuUnder(screen, x, y) {
  let found = -1
  exState.menu.forEach((entry, index) => {
    const at = exMenuAt(screen, index)
    if (x >= at.x && x < at.x + EX_MENU.wide && y >= at.y && y < at.y + EX_MENU.high) found = index
  })
  return found
}

function exClick(screen, x, y) {
  if (screen !== exState.screen) return false
  const index = exMenuUnder(screen, x, y)
  if (index < 0) return false
  const button = exState.menu[index].button
  if (button.tab === screen.currentTab()) return true
  button.setActive(true)
  button.mouseClicked(button.getX() + 5, button.getY() + 5, 0)
  return true
}

function exDrawMenu(screen, graphics) {
  const mc = EX_MINECRAFT.getInstance()
  const window = mc.getWindow()
  const under = exMenuUnder(screen, mc.mouseHandler.xpos() * window.getGuiScaledWidth() / window.getScreenWidth(), mc.mouseHandler.ypos() * window.getGuiScaledHeight() / window.getScreenHeight())
  exState.menu.forEach((entry, index) => {
    const at = exMenuAt(screen, index)
    const open = entry.button.tab === screen.currentTab()
    const lit = open || index === under
    gtPlate(graphics, at.x, at.y, EX_MENU.wide, EX_MENU.high, open ? GT_PLATE_HOVER : lit ? GT_PLATE_SAY : GT_PLATE, open ? GT_EDGE_HOVER : GT_EDGE)
    EX_RENDER.enableBlend()
    graphics.blit(EX_ICONS, at.x + EX_MENU.icon, at.y + 3, entry.icon * 16, 0, 16, 16, EX_ICON_COUNT * 16, 16)
    graphics[VW_DRAW_STRING](mc.font, entry.text, at.x + EX_MENU.text, at.y + 7, open ? GT_GOLD : GT_WHITE, true)
  })
}

// ---- drawing
function exDraw(screen, graphics, step) {
  if (screen !== exState.screen) return
  if (step === 'before') {
    const k = 1 - Math.min(1, (Date.now() - exState.since) / EX_SLIDE_MS)
    exState.slid = EX_SLIDE * k * k * k
    graphics.pose().pushPose()
    graphics.pose().translate(exState.slid, 0, 0)
    screen.width = 0
    EX_RENDER.setShaderFogColor(EX_MARK[0], EX_MARK[1], EX_MARK[2])
  } else if (step === 'panel') {
    screen.width = exState.wide
    EX_RENDER.enableBlend()
    EX_RENDER.defaultBlendFunc()
  } else {
    screen.width = exState.wide
    exDrawMenu(screen, graphics)
    graphics.pose().popPose()
    EX_RENDER.setShaderFogColor(0, 0, 0)
  }
}

global.EG_SHOP_INIT = (screen, before) => exGuard('init', () => exInit(screen, before))
global.EG_SHOP_DRAW = (screen, graphics, step) => exGuard('draw', () => exDraw(screen, graphics, step))
global.EG_SHOP_CLOSE = screen => exGuard('close', () => { if (screen === exState.screen) exEnd() })
global.EG_SHOP_CLICK = (screen, x, y) => exGuard('click', () => exClick(screen, x, y)) === true
// Until the camera is back in the player's head.
global.EG_SHOP_HIDE = entity => {
  if (!bsMe.kind.still || (bsMe.now === 0 && bsMe.before === 0)) return false
  const player = EX_MINECRAFT.getInstance().player
  return !!player && entity.getId() === player.getId()
}
