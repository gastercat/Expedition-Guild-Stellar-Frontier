// Expedition Guild: the screen of the star printer
//
// It is Create's own SchematicannonScreen, so every slot, button and message works as it does
// there. Only the look is ours: once Create has drawn its background, the guild's is laid over
// it and the bars and words are written again. Slots and buttons are drawn after that.
// Picture: rena's, .claude/art-briefs/star_printer/gui (BRIEF.md says where each piece is).
//
// - A button takes any ScreenElement as its icon and draws it last, so ours draws the
//   guild's button and then the icon.
// - The gunpowder slot is still there under the emblem. What it says is about power.
//
// Sources: SchematicannonScreen, IconButton#setIcon, Indicator#state (create-1.20.1-6.0.8,
// javap), ContainerScreenEvent$Render$Background, RenderTooltipEvent$GatherComponents (forge
// 47.4.10, javap), first use. Hooks: startup_scripts/eg_star_printer.js. SP_*, BM_*
// and VW_DRAW_STRING (eg_vanguard_forms_wheel.js): client scripts share one scope.

const SG_SCREEN = Java.loadClass('com.simibubi.create.content.schematics.cannon.SchematicannonScreen')
const SG_BUTTON = Java.loadClass('com.simibubi.create.foundation.gui.widget.IconButton')
const SG_LAMP = Java.loadClass('com.simibubi.create.foundation.gui.widget.Indicator')
const SG_ICONS = Java.loadClass('com.simibubi.create.foundation.gui.AllIcons')
const SG_GL = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem')
const SG_MATRIX = Java.loadClass('org.joml.Matrix4f')
const SG_EITHER = Java.loadClass('com.mojang.datafixers.util.Either')
const SG_PICTURE = new (Java.loadClass('net.minecraft.resources.ResourceLocation'))('egsf', 'textures/gui/star_printer.png')
const SG_WORDS = 0xF2F6FF
const SG_SOFT = 0x9FE9F2
const SG_FIXED = { '75,85': SG_ICONS.I_PLAY, '93,85': SG_ICONS.I_PAUSE, '111,85': SG_ICONS.I_STOP, '180,111': SG_ICONS.I_CONFIRM, '8,111': SG_ICONS.I_PLACEMENT_SETTINGS }
const SG_OPTIONS = [SG_ICONS.I_DONT_REPLACE, SG_ICONS.I_REPLACE_SOLID, SG_ICONS.I_REPLACE_ANY, SG_ICONS.I_REPLACE_EMPTY, SG_ICONS.I_SKIP_MISSING, SG_ICONS.I_SKIP_BLOCK_ENTITIES]
let sgScreen = null
let sgDressed = []
let sgMouse = [0, 0]

function sgOurs(screen) {
  if (!(screen instanceof SG_SCREEN)) return null
  const entity = screen.getMenu().contentHolder
  return entity && sgIsPrinter(entity) ? entity : null
}

function sgIsPrinter(entity) {
  return String(entity.getLevel().getBlockState(entity.getBlockPos()).getBlock().getDescriptionId()) === 'block.egsf.star_printer'
}

function sgBlit(g, x, y, u, v, w, h) { if (w > 0) g.blit(SG_PICTURE, x, y, u, v, w, h, 512, 256) }

// Measured as vwText does: Font#width is ambiguous to Rhino, drawString returns where it ended.
const sgWidths = {}

function sgCentred(g, text, x, y, colour) {
  const font = SP_MC.getInstance().font
  const words = text.getString()
  if (sgWidths[words] === undefined) sgWidths[words] = g[VW_DRAW_STRING](font, words, -5000, -5000, colour, false) + 5000
  g[VW_DRAW_STRING](font, words, Math.round(x - sgWidths[words] / 2), y, colour, false)
}

// ---- buttons
function sgIcon(button, icon) {
  return (g, x, y) => spTry(() => {
    sgBlit(g, button.getX(), button.getY(), !button.active || button.green ? 340 : button.isHovered() ? 320 : 300, 0, 18, 18)
    icon.render(g, x, y)
  })
}

function sgDress(screen, left, top) {
  if (sgScreen !== screen) {
    sgScreen = screen
    sgDressed = []
  }
  const options = []
  screen.children().forEach(one => {
    if (!(one instanceof SG_BUTTON) || sgDressed.some(old => old === one)) return
    const fixed = SG_FIXED[`${one.getX() - left},${one.getY() - top}`]
    if (fixed) {
      one.setIcon(sgIcon(one, fixed))
      sgDressed.push(one)
    } else options.push(one)
  })
  options.sort((a, b) => a.getX() - b.getX()).forEach((one, i) => {
    if (SG_OPTIONS[i]) one.setIcon(sgIcon(one, SG_OPTIONS[i]))
    sgDressed.push(one)
  })
}

// ---- the background
function sgStatus(g, entity, left, top) {
  const missing = entity.missingItem && !entity.missingItem.isEmpty()
  const text = Text.translate('create.schematicannon.status.' + entity.statusMsg)
  sgCentred(g, text, left + 103 - (missing ? 8 : 0), top + 53, SG_WORDS)
  if (String(entity.statusMsg) === 'schematicErrored') sgCentred(g, Text.translate('create.schematicannon.status.schematicErroredCheckLogs'), left + 103, top + 65, SG_WORDS)
}

// The machine itself, turning in the window at the side.
function sgModel(g, left, top) {
  const pose = g.pose()
  const mc = SP_MC.getInstance()
  pose.pushPose()
  pose.translate(left + 42, top + 72, 60)                        // the middle of the ring of light in the picture
  pose.mulPoseMatrix(new SG_MATRIX().scaling(1, -1, 1))          // as the game does for items: the light stays the right way up
  pose.scale(26, 26, 26)
  pose.mulPose(BM_AXIS.XP.rotationDegrees(18))
  pose.mulPose(BM_AXIS.YP.rotationDegrees(180 + Date.now() / 45 % 360))
  pose.translate(0, 0.5, 0)                                      // an item hangs by its middle: put its foot there
  mc.getItemRenderer().renderStatic(Item.of('egsf:star_printer'), BM_CONTEXT.NONE, 15728880, BM_OVERLAY, pose, g.bufferSource(), mc.level, 0)
  g.flush()
  pose.popPose()
}

function sgBackground(event) {
  const screen = event.getContainerScreen()
  const entity = sgOurs(screen)
  if (!entity) return
  const g = event.getGuiGraphics()
  const left = screen.getGuiLeft()
  const top = screen.getGuiTop()
  sgMouse = [event.getMouseX(), event.getMouseY()]
  sgDress(screen, left, top)
  sgBlit(g, left + 29, top + 143, 0, 144, 176, 108)
  sgBlit(g, left, top, 0, 0, 213, 141)
  sgBlit(g, left, top - 2, 0, 0, 213, 8)          // Create's title bar stands out by two
  sgBlit(g, left + 36, top + 19, 214, 114, Math.round(47 * sgPower(entity)), 16)
  sgBlit(g, left + 154, top + 20, 214, 132, Math.round(16 * entity.bookPrintingProgress), 14)
  sgBlit(g, left + 44, top + 64, 214, 96, Math.round(114 * Math.min(1, entity.schematicProgress)), 16)
  if (entity.inventory.getStackInSlot(0).isEmpty()) sgBlit(g, left + 10, top + 60, 234, 132, 26, 26)
  sgCentred(g, screen.getTitle(), left + 104, top + 5, SG_WORDS)
  g[VW_DRAW_STRING](SP_MC.getInstance().font, Text.translate('container.inventory').getString(), left + 47, top + 149, SG_SOFT, false)
  sgStatus(g, entity, left, top)
  // Create has drawn a large cannon there, close to the eye. Forget how near it was, in that
  // window only, and what comes now covers it.
  g.flush()
  g.enableScissor(left + 213, top + 79, left + 297, top + 171)
  SG_GL.clear(256, false)
  g.disableScissor()
  sgBlit(g, left + 213, top + 79, 214, 0, 84, 92)
  sgModel(g, left + 213, top + 79)
}

function sgPower(entity) {
  if (entity.hasCreativeCrate) return 1
  return Math.max(0, Math.min(1, entity.remainingFuel / Math.max(1, entity.getShotsPerGunpowder())))
}

function sgLamps(event) {
  const entity = sgOurs(event.getScreen())
  if (!entity) return
  event.getScreen().children().forEach(one => {
    if (!(one instanceof SG_LAMP) || !one.visible) return
    const state = String(one.state)
    sgBlit(event.getGuiGraphics(), one.getX(), one.getY(), state === 'OFF' ? 300 : state === 'RED' || state === 'YELLOW' ? 340 : 320, 20, 18, 6)
  })
}

// ---- what is said about gunpowder
function sgTooltip(event) {
  const mc = SP_MC.getInstance()
  const entity = sgOurs(mc.screen)
  if (!entity || !event.getItemStack().isEmpty()) return
  const x = sgMouse[0] - mc.screen.getGuiLeft()
  const y = sgMouse[1] - mc.screen.getGuiTop()
  if (y < 19 || y > 35 || x < 15 || x > 83) return
  const lines = event.getTooltipElements()
  lines.clear()
  lines.add(SG_EITHER.left(Text.aqua(entity.hasCreativeCrate ? '電力 無限' : `電力 ${Math.round(sgPower(entity) * 100)}%`)))
  lines.add(SG_EITHER.left(Text.gray('每個方塊 200 FE。不用火藥，接上電就好。')))
}

global.EG_PRINTER_SCREEN = event => spTry(() => sgBackground(event))
global.EG_PRINTER_LAMPS = event => spTry(() => sgLamps(event))
global.EG_PRINTER_TOOLTIP = event => spTry(() => sgTooltip(event))
