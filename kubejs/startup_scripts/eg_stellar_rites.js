// Expedition Guild: the blocks and the book of the Stellar Rites (星界秘儀)
//
// docs/design/12_EGSF_Chapter_Content.md §3 "星界秘儀". The rules: server_scripts/eg_stellar_rites.js,
// what is seen: client_scripts/eg_stellar_rites.js, models: scripts/art/build_star_altar.py.
//
// `lit`: the altar works now, and light runs down the pillars and round the belt on its side. `age`
// of a pillar: 0 its middle, 1 the foot, 2 the head; the server sets it when the altar is whole.
//
// The book and the wand change their looks in the hand: egsf:open, egsf:woken and egsf:rite are
// asked from the client scripts eg_rites_book.js and eg_stellar_rites.js.
//
// Sources: property, defaultState, blockstateJson as in eg_lost_power.js; AGE_3 (Minecraft
// 1.20.1); modelProperties as in eg_lost_power.js; modifyAttribute: ItemBuilder (kubejs-forge-2001.6.5, javap), first use.

const RT_STATES = Java.loadClass('net.minecraft.world.level.block.state.properties.BlockStateProperties')
const RT_ART = 'egsf:block/star_altar/'

function rtBlock(event, id, model) {
  return event.create('egsf:' + id).soundType('stone').hardness(2).resistance(12).requiresTool(true).tagBlock('minecraft:mineable/pickaxe').model(RT_ART + model).renderType('cutout')
}

function rtLit(block) { return block.property(RT_STATES.LIT).defaultState(state => state.set(RT_STATES.LIT, false)) }

function rtTwo(name) { return { variants: { 'lit=false': { model: RT_ART + name + '_off' }, 'lit=true': { model: RT_ART + name + '_on' } } } }

function rtPillars() {
  const all = {}
  ;['shaft', 'foot', 'head', 'shaft'].forEach((part, age) => { ['on', 'off'].forEach(look => { all[`age=${age},lit=${look === 'on'}`] = { model: `${RT_ART}pillar_${part}_${look}` } }) })
  return { variants: all }
}

StartupEvents.registry('block', event => {
  rtBlock(event, 'astral_tile', 'tile')
  rtLit(rtBlock(event, 'astral_belt', 'belt_off')).blockstateJson = rtTwo('belt')
  rtLit(rtBlock(event, 'astral_seat', 'seat_off')).blockstateJson = rtTwo('seat')
  rtLit(rtBlock(event, 'astral_pillar', 'pillar_shaft_off').box(1, 0, 1, 15, 16, 15).notSolid().property(RT_STATES.AGE_3)).blockstateJson = rtPillars()
  rtLit(rtBlock(event, 'astral_lens', 'lens_off').renderType('solid').box(0, 0, 0, 16, 8, 16).notSolid().lightLevel(0.5)).blockstateJson = rtTwo('lens')
  rtLit(rtBlock(event, 'astral_table', 'table_off').renderType('solid').box(1, 0, 1, 15, 14, 15).notSolid().lightLevel(0.5)).blockstateJson = rtTwo('table')
})

// The book: read with a click (the server opens it). One can also hit somebody with it.
StartupEvents.registry('item', event => {
  event.create('egsf:stellar_rites').unstackable().rarity('uncommon')
    .modifyAttribute('minecraft:generic.attack_damage', 'egsf_book', 3, 'addition')
    .tooltip(Text.gray('星音的筆記。右鍵翻開。'))
  event.create('egsf:rite_wand').unstackable().rarity('uncommon').tooltip(Text.gray('對星盤台點一下，材料會升上去變成星星。')).tooltip(Text.gray('再指著星星，一顆一顆連起來。'))
})

ItemEvents.modelProperties(event => {
  event.register('egsf:stellar_rites', 'egsf:woken', (stack, level, entity, seed) => !stack.nbt || !stack.nbt.getBoolean('EgStar') ? 0 : stack.nbt.getBoolean('EgCodex') ? 1 : 0.5)
  event.register('egsf:stellar_rites', 'egsf:open', (stack, level, entity, seed) => entity && global.EG_BOOK_OPEN ? global.EG_BOOK_OPEN(entity, stack) : 0)
  event.register('egsf:rite_wand', 'egsf:rite', (stack, level, entity, seed) => entity && global.EG_WAND_LOOK ? global.EG_WAND_LOOK(entity) : 0)
})

// Drawing and clicks: client_scripts/eg_stellar_rites.js. Events as in eg_star_mark.js.
if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => { if (global.EG_RITES_DRAW) global.EG_RITES_DRAW(event) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.InputEvent$MouseButton$Pre', event => {
    if (global.EG_RITES_BUTTON && global.EG_RITES_BUTTON(event.getButton(), event.getAction())) event.setCanceled(true)
  })
  // the book in the hand, and the page over it: client_scripts/eg_rites_book.js. Events as in eg_shop_scene.js
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderHandEvent', event => { if (global.EG_BOOK_HAND && global.EG_BOOK_HAND(event)) event.setCanceled(true) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderGuiEvent$Pre', event => { if (global.EG_BOOK_READS && global.EG_BOOK_READS()) event.setCanceled(true) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.ScreenEvent$Render$Pre', event => { if (global.EG_BOOK_SCREEN) global.EG_BOOK_SCREEN(event.getScreen(), event.getGuiGraphics(), 'before') })
  ForgeEvents.onEvent('net.minecraftforge.client.event.ScreenEvent$BackgroundRendered', event => { if (global.EG_BOOK_SCREEN) global.EG_BOOK_SCREEN(event.getScreen(), event.getGuiGraphics(), 'behind') })
  ForgeEvents.onEvent('net.minecraftforge.client.event.ScreenEvent$Render$Post', event => { if (global.EG_BOOK_SCREEN) global.EG_BOOK_SCREEN(event.getScreen(), event.getGuiGraphics(), 'after') })
}
