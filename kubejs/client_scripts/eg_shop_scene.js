// Expedition Guild: Lightman's Currency screens that float beside their block, and
// the terminals of Tom's Simple Storage
//
// Project Maintainer, 2026-12-26: the shops should feel like talking to a
// department head (eg_guild_talk_scene.js). The camera leans in to the block and
// the screen floats on the right as a dark see-through plate, larger than other
// screens, without the dark sheet over the world. The tabs are a menu with
// words, so nobody has to guess what a picture means.
// It stays Lightman's own screen: every click, slot and coin goes its way, this
// file only moves and dresses it: the ATM, the shops and the auction house (one
// screen to buy, one to run them), the trading terminal and player trades.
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
//   their addons show them again every frame. EasyWidget#renderTickInternal
//   runs those addons, so a button off the screen still knows whether it may be
//   used. The nameless little buttons on the right edge go the same way.
// - The terminal measures itself by the window: two columns and six rows at most
//   (config/lightmanscurrency-client.txt), so it leaves room for its block.
//
// - Text and icon buttons are drawn from the game's own widgets.png, which every
//   screen shares. While a shop is open the three rows of its button are
//   overwritten on the graphics card, and put back when it closes.
//
// - Tom's terminals (Project Maintainer, 2026-12-28) stay in the middle: JEI needs the
//   right side, the recipe book the left, and the block is seen left of them. They are
//   up to 256 high, so the GUI scale goes down where they would not fit.
//   Their sheets come from scripts/art/build_toms_gui.py and are laid over those a
//   resource pack brings (exSheet), because the pack that dresses the blocks has its
//   own and lies above ours.
//   toms_storage 1.7.1: StorageTerminalScreen, CraftingTerminalScreen, blockstates.
//
// Without its block (the portable ATM) a screen floats and the camera stays.
// Client scripts share one scope: bs* is eg_repair_bench_scene.js, gt* and GT_*
// eg_guild_talk_scene.js, VW_* eg_vanguard_forms_wheel.js.

const EX_MINECRAFT = Java.loadClass('net.minecraft.client.Minecraft')
const EX_RENDER = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem')
const EX_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const EX_SCREENS = 'io.github.lightman314.lightmanscurrency.client.gui.screen.inventory.'
const EX_TAB_BUTTON = 'io.github.lightman314.lightmanscurrency.client.gui.widget.button.tab.TabButton'
const EX_SMALL_TAB = EX_TAB_BUTTON.replace('TabButton', 'SmallTabButton')   // the tabs inside a tab
const EX_ICON_BUTTON = 'io.github.lightman314.lightmanscurrency.client.gui.widget.button.icon.IconButton'
const EX_GUI = Java.loadClass('io.github.lightman314.lightmanscurrency.api.misc.client.rendering.EasyGuiGraphics')
const EX_AT = Java.loadClass('io.github.lightman314.lightmanscurrency.client.util.ScreenPosition')
const EX_ICONS = new EX_RL('egsf', 'textures/gui/shop_menu_icons.png')
const EX_ICON_COUNT = 47
const EX_RIGHT = 40         // free space right of the panel, in GUI pixels
const EX_SHARE = 0.7       // of the window's height, for the tallest panel
const EX_TALLEST = 243     // all shops use one size
const EX_SLIDE = 28         // how far the panel comes in from
const EX_SLIDE_MS = 220
const EX_MARK = [0.1234, 0.5678, 0.9012]
const EX_MENU = { wide: 76, high: 22, step: 25, gap: 4, icon: 3, text: 23 }

// The view is from the block's middle, [back, right, up] as in bsPoint. It looks
// past the block's right side, which puts the block left of the panel.
const exView = (eye, look) => ({ stand: 0, face: 0, first: { eye: eye, look: look }, third: { eye: eye, look: look }, bars: false, still: true, left: player => exLeft(), leaving: player => !exState.screen })
// By block. wide: the block is one half of a pair; its middle is half a block to
// the side, which side says `attached` (the left half as one looks at it).
const EX_LOW = exView([1.9, 0.1, 1.3], [0, 0.72, 0.62])
const EX_VIEWS = {
  'lightmanscurrency:atm': { view: exView([2.2, 0.15, 1.4], [0, 0.62, 1.05]) },
  'lightmanscurrency:vending_machine': { view: exView([2.35, 0.15, 1.45], [0, 0.85, 1.05]) },
  'lightmanscurrency:vending_machine_large': { view: exView([3.0, 0.2, 1.45], [0, 1.3, 1.0]), wide: true },
  'lightmanscurrency:display_case': { view: EX_LOW },
  'lightmanscurrency:auction_stand_oak': { view: exView([2.0, 0.1, 1.55], [0, 0.75, 0.8]) },
  'lightmanscurrency:terminal': { view: exView([1.9, 0.1, 1.3], [0, 0.95, 0.62]) }
}

// Tom's terminals are thin plates on a wall, the floor or the ceiling.
const EX_WALL = exView([2.3, 1.1, 0.8], [0, 1.95, 0.55])
const EX_FLOOR = exView([1.7, 1.0, 1.6], [0, 1.75, 0.3])
const EX_CEILING = exView([1.9, 1.0, 0.0], [0, 1.75, 0.7]);
['toms_storage:ts.storage_terminal', 'toms_storage:ts.crafting_terminal'].forEach(id => {
  EX_VIEWS[id] = { view: EX_WALL, down: EX_FLOOR, up: EX_CEILING, thin: true }
})

// By screen. tabs: the class of the tab -> its words and its picture in EX_ICONS;
// a tab that is not listed shows its own name and picture. actions: the words
// for the right edge's buttons, in the order the screen adds them;
// true: shown always, where Lightman's hides it to make room for a tab's own tabs.
const EX_KINDS = {}
EX_KINDS[EX_SCREENS + 'ATMScreen'] = {
  wide: 176,
  tabs: {
    ExchangeTab: ['換面額', 0], SelectionTab: ['選擇帳戶', 1], InteractionTab: ['存錢領錢', 2], NotificationTab: ['餘額通知', 3],
    LogTab: ['帳戶紀錄', 4], TransferTab: ['轉帳', 5], SalaryTab: ['發薪水', 6]
  }
}
EX_KINDS[EX_SCREENS + 'TraderScreen'] = {
  wide: 206, tabs: {},
  actions: [['上架管理', 17], ['領出收入', 9], ['回終端機', 16], ['折扣碼', 18]]
}
EX_KINDS[EX_SCREENS + 'TraderStorageScreen'] = {
  wide: 206,
  tabs: {
    BasicTradeEditClientTab: ['商品標價', 7], ItemStorageClientTab: ['庫存', 8], TraderMoneyStorageClientTab: ['店裡的錢', 9],
    UpgradesClientTab: ['升級', 10], TradeRulesClientTab: ['購買規則', 11], TraderInfoClientTab: ['紀錄統計', 4],
    TraderSettingsClientTab: ['商店設定', 12], SettingsClipboardClientTab: ['複製設定', 13],
    AuctionCreateClientTab: ['上架拍賣', 14], AuctionStorageClientTab: ['領取物品', 15]
  },
  auction: { BasicTradeEditClientTab: ['拍賣清單', 7] },
  actions: [['回到店面', 16, true], ['這格規則', 11]]
}
EX_KINDS[EX_SCREENS.replace('inventory.', '') + 'NetworkTerminalScreen'] = { wide: 322, tabs: {} }
EX_KINDS[EX_SCREENS + 'PlayerTradeScreen'] = { wide: 176, tabs: {}, actions: [['放入錢', 2], ['聊天', 19]] }

const EX_TOMS = 'com.tom.storagemod.gui.'
EX_KINDS[EX_TOMS + 'StorageTerminalScreen'] = { wide: 194, tabs: {}, middle: true, high: 262, sheet: 'storage_terminal' }
EX_KINDS[EX_TOMS + 'CraftingTerminalScreen'] = { wide: 194, tabs: {}, middle: true, high: 262, sheet: 'crafting_terminal' }

// Dark plates and light text only. The rest of the mod's screens keep parchment.
const EX_DARK = ['inventory.WalletScreen', 'inventory.WalletBankScreen', 'ATMCardScreen', 'NotificationScreen', 'TeamManagerScreen']
  .map(name => EX_SCREENS.replace('inventory.', '') + name)

// The tabs inside a tab keep the mod's names; these are their pictures.
const EX_SUB_ICONS = {
  NameTab: 20, AllyTab: 21, PermissionsTab: 22, ExternalAuthorizationTab: 22, MiscTab: 23, InputTab: 24, OwnershipTab: 25,
  TraderLogClientTab: 4, TraderStatsClientTab: 26,
  SalaryListTab: 6, SalaryInfoTab: 28, SalaryPaymentsTab: 29, SalarySettingsTab: 30, SalaryTargetTab: 31,
  RuleToggleTab: 11, TradeLimitTab: 11, DiscountCodesTab: 18, PlayerDiscountTab: 18, TimedSaleTab: 7, PriceFluctuationTab: 35,
  DemandPricingTab: 36, DailyTradesTab: 37, FreeSampleTab: 38, PlayerListingTab: 39, PlayerTradeLimitTab: 39
}

const EX_FRONT = { north: [0, 1], south: [0, -1], west: [1, 0], east: [-1, 0] }   // the way from the block to who placed it
const EX_FACE = { north: [0, -1], south: [0, 1], west: [-1, 0], east: [1, 0] }     // out of the side that is looked at
const exState = { screen: null, kind: null, wide: 0, since: 0, left: 0, slid: 0, buttons: false, menu: [], all: [], sub: [], subOf: null, later: null, children: -1, subWide: 0, broken: false }
global.EG_SHOP_OPEN = false

function exGuard(label, action) {
  if (exState.broken) return
  try {
    return action()
  } catch (e) {
    // the plain screen always works: give everything back and stay out of the way
    exState.broken = true
    if (exState.buttons && label !== 'buttons') {
      exState.broken = false
      exGuard('buttons', () => exButtons(false))
      exState.broken = true
    }
    console.error(`[eg_shop_scene] ${label}: ${e}`)
    if (exState.screen) exState.all.forEach(entry => exState.screen.addChild(entry.button))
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
  if (kind.sheet) exSheet(kind.sheet)
  exState.wide = screen.width
  const shift = kind.middle ? 0 : Math.max(0, Math.floor((screen.width - kind.wide) / 2) - EX_RIGHT)
  screen.width = screen.width + shift * 2
  if (exState.screen === screen) return     // only a new window size
  exState.screen = screen
  exState.kind = kind
  // from one shop screen to the next the panel is there already
  exState.since = Date.now() - exState.left < 400 ? 0 : Date.now()
  global.EG_SHOP_OPEN = true
  global.EG_TALK_HUD(false)
  exLook()
}

function exScale(mc) {
  return mc.getWindow().calculateScale(mc.options.guiScale().get(), mc.isEnforceUnicode())
}

// Whole steps only, so pixels stay square; never smaller than the player's own,
// unless the screen would not fit (high).
function exLarger(screen, kind) {
  const mc = EX_MINECRAFT.getInstance()
  const window = mc.getWindow()
  const own = exScale(mc)
  const scale = kind.high ? Math.max(1, Math.min(own, Math.floor(window.getHeight() / kind.high)))
    : Math.max(own, Math.floor(window.getHeight() * EX_SHARE / EX_TALLEST))
  window.setGuiScale(scale)
  screen.width = window.getGuiScaledWidth()
  screen.height = window.getGuiScaledHeight()
}

// Ours over the mod's or a resource pack's, on the graphics card, every time: a reload
// brings theirs back. Only these screens use the sheet, so nothing has to be undone.
function exSheet(name) {
  const mc = EX_MINECRAFT.getInstance()
  const place = new EX_RL('toms_storage', 'textures/gui/' + name + '.png')
  const theirs = EX_IMAGE.read(mc.getResourceManager().open(place))
  const fits = theirs.getWidth() === 256 && theirs.getHeight() === 256
  theirs.close()
  if (!fits) return
  const ours = EX_IMAGE.read(mc.getResourceManager().open(new EX_RL('egsf', 'textures/gui/' + name + '.png')))
  mc.getTextureManager().getTexture(place).bind()
  ours.upload(0, 0, 0, 0, 0, 256, 256, false, false)
  ours.close()
}

// Leans in to the block the player looks at, if it is one of ours.
function exLook() {
  const mc = EX_MINECRAFT.getInstance()
  const hit = mc.hitResult
  if (!mc.player || !hit || String(hit.getType()) !== 'BLOCK') return
  const block = mc.player.level.getBlock(hit.getBlockPos())
  const place = EX_VIEWS[String(block.id)]
  if (!place) return
  const front = (place.thin ? EX_FACE[String(hit.getDirection())] : EX_FRONT[String(block.properties.get('facing'))]) || exSide(mc.player, block)
  const aside = place.wide ? (String(block.properties.get('attached')) === 'true' ? 0.5 : -0.5) : 0
  // to the player's right is (dz, -dx), as in bsPoint
  const data = {
    x: block.x + front[1] * aside, z: block.z - front[0] * aside, dx: front[0], dz: front[1],
    y: block.y - (String(block.properties.get('bottom')) === 'false' ? 1 : 0)
  }
  bsEnter(mc.player, place[String(block.properties.get('pos'))] || place.view, { getInt: key => data[key] }, 1000000)
}

// Blocks without a front: the side the player stands on.
function exSide(player, block) {
  const x = player.getX() - block.x - 0.5
  const z = player.getZ() - block.z - 0.5
  return Math.abs(x) > Math.abs(z) ? [x > 0 ? 1 : -1, 0] : [0, z > 0 ? 1 : -1]
}

function exEnd() {
  if (!exState.screen) return
  const mc = EX_MINECRAFT.getInstance()
  exState.screen = null
  exState.menu = []
  exState.all = []
  exState.sub = []
  exState.left = Date.now()
  global.EG_SHOP_OPEN = false
  mc.getWindow().setGuiScale(exScale(mc))
  global.EG_TALK_HUD(true)
}

function exLeft() {}

ClientEvents.tick(event => exGuard('tick', () => {
  if (exState.screen && EX_MINECRAFT.getInstance().screen !== exState.screen) exEnd()
  const later = exState.later
  if (!later) return
  later.renderTickInternal()
  if (exState.screen && !later.isVisible()) return
  exState.later = null
  if (exState.screen) later.mouseClicked(later.getX() + 5, later.getY() + 5, 0)
}))

// ---- the menu
// Two columns left of the panel: the tabs and the little buttons, and further
// out the tabs inside an open tab, which Lightman's puts on the right edge.
function exChildren(screen, type) {
  const found = []       // a list of Java's has a filter of its own
  screen.children().forEach(child => { if (String(child.getClass().getName()) === type) found.push(child) })
  return found
}

function exFindTabs(screen, kind) {
  const names = Object.keys(kind.tabs)
  const tabs = exChildren(screen, EX_TAB_BUTTON)
  const auction = tabs.some(button => exTabName(button, names) === 'AuctionCreateClientTab')
  const words = auction && kind.auction ? Object.assign({}, kind.tabs, kind.auction) : kind.tabs
  // in the order of the list, what is not on it last
  const menu = tabs.filter(button => names.indexOf(exTabName(button, names)) >= 0).map(button => exTab(button, words[exTabName(button, names)]))
  menu.sort((a, b) => names.indexOf(a.name) - names.indexOf(b.name))
  const actions = kind.actions ? exChildren(screen, EX_ICON_BUTTON).slice(0, kind.actions.length) : []
  exState.all = menu.concat(actions.map((button, i) => ({ button: button, tab: null, text: kind.actions[i][0], icon: kind.actions[i][1], always: !!kind.actions[i][2] })))
  exState.all.forEach(entry => screen.removeChild(entry.button))
  exState.sub = []
  exState.children = -1
  exFindSubTabs(screen, kind)
  exUpdateMenu(screen)
}

// Some of the classes are inside another: TradeRulesClientTab$Trader.
function exTabName(button, names) {
  const name = String(button.tab.getClass().getName())
  return names.filter(key => name.indexOf(key) >= 0)[0] || name
}

function exTab(button, words) {
  const names = Object.keys(exState.kind.tabs)
  return { button: button, tab: button.tab, name: exTabName(button, names), text: words ? words[0] : String(button.tab.getTooltip().getString()), icon: words ? words[1] : -1 }
}

// The tabs inside a tab come and go with it.
function exFindSubTabs(screen, kind) {
  const open = screen.currentTab ? screen.currentTab() : null
  const count = screen.children().size()
  if (open === exState.subOf && count === exState.children) return
  if (open !== exState.subOf) exState.sub = []
  exState.subOf = open
  const found = exChildren(screen, EX_TAB_BUTTON).concat(exChildren(screen, EX_SMALL_TAB)).map(button => exTab(button, null))
  // taxes are off in this pack (startup_scripts/eg_lc_simplify.js)
  const shown = found.filter(entry => entry.name.indexOf('Tax') < 0)
  shown.forEach((entry, i) => exSubIcon(entry, i))
  if (found.length) exState.sub = shown
  found.forEach(entry => screen.removeChild(entry.button))
  exState.children = screen.children().size()
  exState.subWide = 0
}

function exSubIcon(entry, row) {
  const icon = EX_SUB_ICONS[entry.name.split('.').pop()]
  if (icon === undefined) return
  // the log is there twice: of the trades, and further down of the settings
  entry.icon = icon === 4 && row > 0 ? 27 : icon
}

// Which of them may be used right now.
function exUpdateMenu(screen) {
  const usable = entry => {
    entry.button.renderTickInternal()
    return entry.always || entry.button.isVisible()
  }
  exState.menu = exState.all.filter(usable).concat(exState.sub.filter(usable).map((entry, i) => Object.assign(entry, { row: i })))
}

function exIsOpen(screen, entry) {
  if (entry.row !== undefined) return !entry.button.active
  return !!entry.tab && entry.tab === screen.currentTab()
}

function exMenuAt(screen, index) {
  const row = exState.menu[index].row
  const x = screen.getGuiLeft() - EX_MENU.gap - EX_MENU.wide
  if (row === undefined) return { x: x, y: screen.getGuiTop() + index * EX_MENU.step, wide: EX_MENU.wide }
  return { x: x - EX_MENU.gap - exState.subWide, y: screen.getGuiTop() + row * EX_MENU.step, wide: exState.subWide }
}

function exMenuUnder(screen, x, y) {
  let found = -1
  exState.menu.forEach((entry, index) => {
    const at = exMenuAt(screen, index)
    if (x >= at.x && x < at.x + at.wide && y >= at.y && y < at.y + EX_MENU.high) found = index
  })
  return found
}

function exClick(screen, x, y) {
  if (screen !== exState.screen) return false
  const index = exMenuUnder(screen, x, y)
  if (index < 0) return false
  const entry = exState.menu[index]
  const button = entry.button
  if (exIsOpen(screen, entry)) return true
  if (entry.tab) button.setActive(true)
  if (entry.always && !button.isVisible()) {     // it answers on the first tab only
    exState.later = button
    screen.ChangeTab(0)
    return true
  }
  button.mouseClicked(button.getX() + 5, button.getY() + 5, 0)
  return true
}

function exDrawMenu(screen, graphics) {
  exFindSubTabs(screen, exState.kind)
  if (!exState.all.length && !exState.sub.length) return
  exUpdateMenu(screen)
  const mc = EX_MINECRAFT.getInstance()
  if (exState.sub.length && !exState.subWide) exState.subWide = EX_MENU.text + 6 + Math.max.apply(null, exState.sub.map(entry => gtWidth(graphics, mc, entry.text)))
  const window = mc.getWindow()
  const under = exMenuUnder(screen, mc.mouseHandler.xpos() * window.getGuiScaledWidth() / window.getScreenWidth(), mc.mouseHandler.ypos() * window.getGuiScaledHeight() / window.getScreenHeight())
  exState.menu.forEach((entry, index) => exDrawEntry(screen, graphics, mc, entry, exMenuAt(screen, index), index === under))
}

function exDrawEntry(screen, graphics, mc, entry, at, under) {
  const open = exIsOpen(screen, entry)
  const off = !entry.tab && !entry.button.active
  gtPlate(graphics, at.x, at.y, at.wide, EX_MENU.high, open ? GT_PLATE_HOVER : under ? GT_PLATE_SAY : GT_PLATE, open ? GT_EDGE_HOVER : off ? GT_EDGE_DIM : GT_EDGE)
  EX_RENDER.enableBlend()
  if (entry.icon < 0) entry.tab.getIcon().render(EX_GUI.create(graphics, 0, 0, 0), EX_AT.of(at.x + EX_MENU.icon, at.y + 3))
  else graphics.blit(EX_ICONS, at.x + EX_MENU.icon, at.y + 3, entry.icon * 16, 0, 16, 16, EX_ICON_COUNT * 16, 16)
  graphics[VW_DRAW_STRING](mc.font, entry.text, at.x + EX_MENU.text, at.y + 7, open ? GT_GOLD : off ? GT_GRAY : GT_WHITE, true)
}

// ---- the game's buttons
const EX_BUTTONS = { shared: new EX_RL('textures/gui/widgets.png'), ours: new EX_RL('egsf', 'textures/gui/shop_buttons.png'), row: 46, wide: 200, high: 60 }
const EX_IMAGE = Java.loadClass('com.mojang.blaze3d.platform.NativeImage')

function exButtons(on) {
  if (exState.buttons === on) return
  exState.buttons = on
  const mc = EX_MINECRAFT.getInstance()
  // read each time: the player may have changed resource packs
  const image = EX_IMAGE.read(mc.getResourceManager().open(on ? EX_BUTTONS.ours : EX_BUTTONS.shared))
  // a resource pack with larger buttons keeps them
  if (on || image.getWidth() === 256) {
    mc.getTextureManager().getTexture(EX_BUTTONS.shared).bind()
    image.upload(0, 0, EX_BUTTONS.row, 0, on ? 0 : EX_BUTTONS.row, EX_BUTTONS.wide, EX_BUTTONS.high, false, false)
  }
  image.close()
}

// ---- drawing
function exDraw(screen, graphics, step) {
  if (step === 'before' && (screen === exState.screen ? !exState.kind.middle : exIsDark(screen))) exButtons(true)
  if (screen !== exState.screen) return exDress(screen, step)
  if (step === 'before') {
    const k = 1 - Math.min(1, (Date.now() - exState.since) / EX_SLIDE_MS)
    exState.slid = EX_SLIDE * k * k * k
    graphics.pose().pushPose()
    graphics.pose().translate(exState.slid, 0, 0)
    screen.width = 0
    EX_RENDER.setShaderFogColor(EX_MARK[0], EX_MARK[1], EX_MARK[2])
  } else if (step === 'panel') {
    screen.width = exState.wide
    if (exState.kind.middle) exBehindItems(screen, graphics)
    EX_RENDER.enableBlend()
    EX_RENDER.defaultBlendFunc()
  } else {
    screen.width = exState.wide
    exDrawMenu(screen, graphics)
    graphics.pose().popPose()
    EX_RENDER.setShaderFogColor(0, 0, 0)
  }
}

// JEI's list right of a terminal: without the dark sheet its items would lie on the
// landscape. jei 15 (javap): Internal.getJeiRuntime, IIngredientListOverlay.isListDisplayed.
const EX_JEI = Java.loadClass('mezz.jei.common.Internal')
function exBehindItems(screen, graphics) {
  if (!EX_JEI.getJeiRuntime().getIngredientListOverlay().isListDisplayed()) return
  graphics.fill(screen.getGuiLeft() + exState.kind.wide + 5, 0, screen.width + EX_SLIDE, screen.height, 0x90101018 | 0)
}

function exIsDark(screen) {
  return EX_DARK.indexOf(String(screen.getClass().getName())) >= 0
}

// The mod's other screens stay where they are, but have the same dark plates.
function exDress(screen, step) {
  if (!exIsDark(screen)) return
  if (step === 'before') EX_RENDER.setShaderFogColor(EX_MARK[0], EX_MARK[1], EX_MARK[2])
  else if (step === 'after') EX_RENDER.setShaderFogColor(0, 0, 0)
  else {
    EX_RENDER.enableBlend()
    EX_RENDER.defaultBlendFunc()
  }
}

global.EG_SHOP_INIT = (screen, before) => exGuard('init', () => exInit(screen, before))
global.EG_SHOP_DRAW = (screen, graphics, step) => exGuard('draw', () => exDraw(screen, graphics, step))
global.EG_SHOP_CLOSE = screen => exGuard('close', () => {
  exButtons(false)
  if (screen === exState.screen) exEnd()
})
global.EG_SHOP_CLICK = (screen, x, y) => exGuard('click', () => exClick(screen, x, y)) === true
// Until the camera is back in the player's head.
global.EG_SHOP_HIDE = entity => {
  if (!bsMe.kind.still || (bsMe.now === 0 && bsMe.before === 0)) return false
  const player = EX_MINECRAFT.getInstance().player
  return !!player && entity.getId() === player.getId()
}
