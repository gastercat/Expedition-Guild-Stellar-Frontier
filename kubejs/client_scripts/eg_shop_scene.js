// Expedition Guild: Lightman's Currency screens that float beside their block
//
// Project Maintainer, 2026-12-26: the shops should feel like talking to a
// department head (eg_guild_talk_scene.js). The camera leans in to the block and
// the screen floats on the right, without the dark sheet over the world.
// It stays Lightman's own screen: every click, slot and coin goes its way, this
// file only moves and dresses it. The ATM is the first one.
//
// How (lightmanscurrency 2.3.0.6 and forge 47.4.10, javap):
// - EasyMenuScreen#recalculateCorner puts the panel at (width - its width) / 2.
//   It runs in Screen#init, between ScreenEvent.Init.Pre and .Post, so a wider
//   `width` in between moves the panel and all its widgets, and the mouse still
//   fits. JEI sees the real width and uses what is left of the right side.
// - Screen#renderBackground fills width by height with the dark sheet and then
//   posts BackgroundRendered: with width 0 until then nothing is filled.
// - The panel is drawn right after that without touching the blend state, so
//   blending is turned on there for the see-through parchment
//   (scripts/art/build_lc_gui.py, FLOATING).
//
// Without its block (the portable ATM) a screen floats and the camera stays.
// Client scripts share one scope: bs* is eg_repair_bench_scene.js.

const EX_MINECRAFT = Java.loadClass('net.minecraft.client.Minecraft')
const EX_RENDER = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem')
const EX_SCREENS = 'io.github.lightman314.lightmanscurrency.client.gui.screen.inventory.'
const EX_RIGHT = 44         // free space right of the panel, in GUI pixels
const EX_SLIDE = 28         // how far the panel comes in from
const EX_SLIDE_MS = 220

// The view is from the block's middle, [back, right, up] as in bsPoint. It looks
// past the block's right side, which puts the block left of the panel.
const exView = (eye, look) => ({ stand: 0, face: 0, first: { eye: eye, look: look }, third: { eye: eye, look: look }, bars: false, still: true, left: player => exLeft(), leaving: player => !exState.screen })
const EX_KINDS = {}
EX_KINDS[EX_SCREENS + 'ATMScreen'] = { wide: 176, block: 'lightmanscurrency:atm', view: exView([2.2, 0.15, 1.4], [0, 0.5, 1.05]) }

const EX_FRONT = { north: [0, 1], south: [0, -1], west: [1, 0], east: [-1, 0] }   // the way from the block to who placed it
const exState = { screen: null, kind: null, wide: 0, since: 0, slid: 0, scene: false, broken: false }
global.EG_SHOP_OPEN = false

function exGuard(label, action) {
  if (exState.broken) return
  try {
    action()
  } catch (e) {
    // the plain screen always works: give everything back and stay out of the way
    exState.broken = true
    console.error(`[eg_shop_scene] ${label}: ${e}`)
    if (exState.screen && exState.wide) exState.screen.width = exState.wide
    exEnd()
  }
}

// ---- opening and leaving
function exInit(screen, before) {
  const kind = EX_KINDS[String(screen.getClass().getName())]
  if (!kind) return
  if (!before) {
    if (exState.wide) screen.width = exState.wide
    return
  }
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
  exState.scene = true
  bsEnter(mc.player, kind.view, { getInt: key => data[key] }, 1000000)
}

function exEnd() {
  if (!exState.screen) return
  exState.screen = null
  global.EG_SHOP_OPEN = false
  global.EG_TALK_HUD(true)
}

function exLeft() {
  exState.scene = false
}

ClientEvents.tick(event => exGuard('tick', () => {
  if (exState.screen && EX_MINECRAFT.getInstance().screen !== exState.screen) exEnd()
}))

// ---- drawing
function exDraw(screen, graphics, step) {
  if (screen !== exState.screen) return
  if (step === 'before') {
    const k = 1 - Math.min(1, (Date.now() - exState.since) / EX_SLIDE_MS)
    exState.slid = EX_SLIDE * k * k * k
    graphics.pose().pushPose()
    graphics.pose().translate(exState.slid, 0, 0)
    screen.width = 0
  } else if (step === 'panel') {
    screen.width = exState.wide
    EX_RENDER.enableBlend()
    EX_RENDER.defaultBlendFunc()
  } else {
    screen.width = exState.wide
    graphics.pose().popPose()
  }
}

global.EG_SHOP_INIT = (screen, before) => exGuard('init', () => exInit(screen, before))
global.EG_SHOP_DRAW = (screen, graphics, step) => exGuard('draw', () => exDraw(screen, graphics, step))
// Until the camera is back in the player's head.
global.EG_SHOP_HIDE = entity => {
  if (!bsMe.kind.still || (bsMe.now === 0 && bsMe.before === 0)) return false
  const player = EX_MINECRAFT.getInstance().player
  return !!player && entity.getId() === player.getId()
}
