// Expedition Guild: the star printer, a schematicannon that runs on electricity, and the
// starlight panel that feeds it
//
// docs/design/12_EGSF_Chapter_Content.md §3 "星際列印機". A block of the guild with Create's
// own schematicannon inside: its screen, blueprints and list of materials stay Create's.
// What it eats: server_scripts/eg_star_printer.js. The beam: client_scripts/eg_star_printer.js.
//
// - The panel is made the same way round Ad Astra's solar panel: day, sky and handing power
//   to its neighbours are Ad Astra's, what it makes more is the server script's.
// - BlockEntityType#validBlocks says which blocks may hold that block entity. Apotheosis
//   7.4.8 opens the field (its accesstransformer.cfg), so without Apotheosis this stops here.
// - Every printer that is loaded, on either side, is in global.EG_PRINTERS; Create's own
//   cannons are in EG_CANNONS, for the moon, and the panels in EG_PANELS.
// - Create's cannon barrel and flying blocks are not drawn for this block, neither by
//   Flywheel (the visualizer gives no visual) nor without it, as with some shaders (the
//   client script). A renderer written in script fails: Rhino cannot hand it back to Java.
//
// Sources: SchematicannonBlock, SchematicannonBlockEntity (create-1.20.1-6.0.8, javap),
// SimpleBlockEntityVisualizer (flywheel-forge-1.20.1-1.0.5, javap), createCustom as in
// eg_dragon_soul_armor.js, ForgeEvents#onGenericEvent (kubejs-forge-2001.6.5, javap), first use.

const SP_ID = 'egsf:star_printer'
const SP_BLOCK = Java.loadClass('com.simibubi.create.content.schematics.cannon.SchematicannonBlock')
const SP_BE = Java.loadClass('com.simibubi.create.content.schematics.cannon.SchematicannonBlockEntity')
const SP_TYPES = Java.loadClass('com.simibubi.create.AllBlockEntityTypes')
const SP_PROPS = Java.loadClass('net.minecraft.world.level.block.state.BlockBehaviour$Properties')
const SP_ITEM = Java.loadClass('net.minecraft.world.item.BlockItem')
const SP_ITEM_PROPS = Java.loadClass('net.minecraft.world.item.Item$Properties')
const SP_SET = Java.loadClass('java.util.HashSet')
const SP_CELL = Java.loadClass('earth.terrarium.botarium.common.energy.impl.InsertOnlyEnergyContainer')
const SP_WRAP = Java.loadClass('earth.terrarium.botarium.common.energy.impl.WrappedBlockEnergyContainer')
const SP_FORGE = Java.loadClass('earth.terrarium.botarium.forge.energy.ForgeEnergyContainer')
const SP_LIST = Java.loadClass('java.util.concurrent.CopyOnWriteArrayList')
const SP_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const SP_SUN_ID = 'egsf:starlight_panel'
const SP_SUN = Java.loadClass('earth.terrarium.adastra.common.blocks.base.MachineBlock')
const SP_SUN_BE = Java.loadClass('earth.terrarium.adastra.common.blockentities.machines.SolarPanelBlockEntity')
const SP_SUN_TYPES = Java.loadClass('earth.terrarium.adastra.common.registry.ModBlockEntityTypes')
const SP_HOLDS = 100000
const SP_TAKES = 2000
let spBlock = null
let spSun = null
global.EG_PRINTERS = new SP_LIST()      // the server and the client of one game both read it
global.EG_CANNONS = new SP_LIST()
global.EG_PANELS = new SP_LIST()

StartupEvents.registry('block', event => {
  event.createCustom(SP_ID, () => { spBlock = new SP_BLOCK(SP_PROPS.of().strength(3).noOcclusion().lightLevel(state => 7)); return spBlock })
  event.createCustom(SP_SUN_ID, () => { spSun = new SP_SUN(SP_PROPS.of().strength(3).noOcclusion().lightLevel(state => 3)); return spSun })
})
// What moves on both machines, drawn by the client script. Models: scripts/art/build_star_printer.py.
// alarm_*: the alarm tower of the outpost (eg_moon_alarm.js, scripts/art/build_alarm.py). mana_*: eg_mana_beacon.js.
const MP_MODELS = ['screen', 'claws', 'crystal', 'core_day', 'wing_right_day', 'wing_left_day', 'core_night', 'wing_right_night', 'wing_left_night', 'heart', 'alarm_bell_calm', 'alarm_bell_red', 'alarm_head_calm', 'alarm_head_red', 'mana_crystal_on', 'mana_crystal_off', 'mana_heart_on', 'mana_heart_off']
// the book of the Stellar Rites, eg_rites_book.js
;['notes', 'woken'].forEach(look => {
  ['back', 'front'].forEach(side => { for (let i = 0; i < 9; i++) MP_MODELS.push(`book_${look}_${side}_${i}`) })
  MP_MODELS.push(`book_${look}_spine`)
})
// the turrets of the outpost, eg_outpost_turrets.js. New ones always come last: the number is what the items carry
;['on', 'off'].forEach(look => { ['yoke', 'barrel', 'heart', 'crystal'].forEach(part => MP_MODELS.push(`turret_${part}_${look}`)) })
// 星界法典, the same book with another cover (eg_rites_book.js)
;['back', 'front'].forEach(side => { for (let i = 0; i < 9; i++) MP_MODELS.push(`book_codex_${side}_${i}`) })
MP_MODELS.push('book_codex_spine')
global.EG_MACHINE_PARTS = MP_MODELS

StartupEvents.registry('item', event => {
  event.create('egsf:machine_part').unstackable().modelJson({
    parent: 'minecraft:item/generated',
    textures: { layer0: 'egsf:item/printer_kit' },
    overrides: MP_MODELS.map((part, i) => ({ predicate: { custom_model_data: i + 1 }, model: 'egsf:item/machine/' + part }))
  })
  event.createCustom(SP_ID, () => new SP_ITEM(spBlock, new SP_ITEM_PROPS()))
  event.createCustom(SP_SUN_ID, () => new SP_ITEM(spSun, new SP_ITEM_PROPS()))
  event.create('egsf:printer_kit').texture('egsf:item/printer_kit').maxStackSize(16).tooltip(Text.gray('對藍圖加農炮按右鍵，改裝成星際列印機。'))
})

// By what stands there, not by what the entity says: the client script has it say air for a
// moment in every frame, and Flywheel may ask just then. Before it has a level it says the truth.
function spOurs(entity) {
  const level = entity.getLevel()
  return (level ? level.getBlockState(entity.getBlockPos()) : entity.getBlockState()).getBlock() === spBlock
}

function spAllow(type, block) {
  const blocks = new SP_SET(type.validBlocks)
  blocks.add(block)
  type.validBlocks = blocks
}
StartupEvents.postInit(event => {
  spAllow(SP_TYPES.SCHEMATICANNON.get(), spBlock)
  spAllow(SP_SUN_TYPES.SOLAR_PANEL.get(), spSun)
})

// ---- the battery
// Botarium's own (2.3.4, javap), what Ad Astra's machines have. ModernFix does not take a
// provider written in script: it cannot reach the class (IllegalAccessError).
function spAttach(event) {
  const entity = event.getObject()
  if (entity instanceof SP_SUN_BE && entity.getBlockState().getBlock() === spSun) return global.EG_PANELS.add({ entity: entity, idle: 0 })
  if (!(entity instanceof SP_BE)) return
  if (!spOurs(entity)) return global.EG_CANNONS.add({ entity: entity, idle: 0 })
  const cell = new SP_CELL(SP_HOLDS, SP_TAKES)
  event.addCapability(new SP_RL('egsf', 'printer_power'), new SP_FORGE(new SP_WRAP(entity, cell), entity))
  global.EG_PRINTERS.add({ entity: entity, cell: cell, idle: 0 })
}
ForgeEvents.onGenericEvent('net.minecraftforge.event.AttachCapabilitiesEvent', 'net.minecraft.world.level.block.entity.BlockEntity', event => { spAttach(event) })

// ---- what is not drawn
// Whatever goes wrong here must not stop the game from loading: then the barrel is seen.
function spTry(label, action) {
  try { action() } catch (e) { console.error(`[eg_star_printer] ${label}: ${e}`) }
}

function spHideVisual(type) {
  const builder = Java.loadClass('dev.engine_room.flywheel.lib.visualization.SimpleBlockEntityVisualizer$Builder')
  const barrel = Java.loadClass('com.simibubi.create.content.schematics.cannon.SchematicannonVisual')
  new builder(type)
    .factory((context, entity, partial) => spOurs(entity) ? null : new barrel(context, entity, partial))
    .skipVanillaRender(entity => spOurs(entity))
    .apply()
}

if (Platform.isClientEnvironment()) {
  ForgeModEvents.onEvent('net.minecraftforge.fml.event.lifecycle.FMLLoadCompleteEvent', event => {
    spTry('visual', () => spHideVisual(SP_TYPES.SCHEMATICANNON.get()))
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => { if (global.EG_PRINTER_DRAW) global.EG_PRINTER_DRAW(event) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.ContainerScreenEvent$Render$Background', event => { if (global.EG_PRINTER_SCREEN) global.EG_PRINTER_SCREEN(event) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.ScreenEvent$Render$Post', event => { if (global.EG_PRINTER_LAMPS) global.EG_PRINTER_LAMPS(event) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderTooltipEvent$GatherComponents', event => { if (global.EG_PRINTER_TOOLTIP) global.EG_PRINTER_TOOLTIP(event) })
  ForgeEvents.onEvent('net.minecraftforge.client.event.sound.PlaySoundEvent', event => { if (global.EG_PRINTER_SOUND) global.EG_PRINTER_SOUND(event) })
}
