// Expedition Guild: the launch console and the rocket that is put together on the pad
//
// docs/design/12_EGSF_Chapter_Content.md §3 "火箭組裝台" (steps agreed with the Project
// Maintainer, 2026-12-29). The rules: server_scripts/eg_rocket_stand.js. What is seen:
// client_scripts/eg_rocket_stand.js, called through global because ForgeEvents exist in
// startup scripts only.
//
// Models: scripts/art/build_lifting_body.py --ship. egsf:rocket_part is never given to
// anybody, it only carries the models. RK_MODELS is the order of its CustomModelData.
// The rocket itself stays Ad Astra's entity: its texture is clear and ours is drawn there.
//
// Sources: property, defaultState and the field blockstateJson of BlockBuilder (javap,
// kubejs-forge-2001.6.5), first use. Block as in eg_upgrade_altar.js, part item as in eg_broken_staff_item.js,
// the client events as in eg_repair_bench_scene.js.

const RK_MODELS = ['legs', 'engine', 'hull_1', 'bay_rp1', 'bay_lox', 'hull_2', 'hull_3', 'hull_4', 'circuit', 'tiles', 'nose',
  'wing_right', 'fin_right', 'wing_left', 'fin_left', 'whole']
global.EG_ROCKET_MODELS = RK_MODELS
// What is put in, in this order: the model it becomes and the item it takes. Both sides read it.
global.EG_ROCKET_STEPS = [
  { model: 'engine', item: 'egsf:rocket_engine' },
  { model: 'hull_1', item: 'egsf:rocket_hull' },
  { model: 'bay_rp1', item: 'egsf:propellant_bay' },
  { model: 'bay_lox', item: 'egsf:propellant_bay' },
  { model: 'hull_2', item: 'egsf:rocket_hull' },
  { model: 'hull_3', item: 'egsf:rocket_hull' },
  { model: 'hull_4', item: 'egsf:rocket_hull' },
  { model: 'circuit', item: 'egsf:rune_circuit' },
  { model: 'tiles', item: 'egsf:heat_tile' },
  { model: 'nose', item: 'egsf:nav_gyro' },
  { model: 'wing_right', item: 'ad_astra:rocket_fin' },
  { model: 'wing_left', item: 'ad_astra:rocket_fin' },
  { model: 'fin_right', item: 'ad_astra:rocket_fin' },
  { model: 'fin_left', item: 'ad_astra:rocket_fin' }
]

// The lid over the ignition switch: shut until every part is in. A state of the block, so
// everybody sees the same. blockstateJson takes the place of what 'cardinal' would write.
const RK_LID = Java.loadClass('net.minecraft.world.level.block.state.properties.BlockStateProperties').OPEN
const RK_TURNS = { north: 0, east: 90, south: 180, west: 270 }

function rkConsoleStates() {
  const variants = {}
  Object.keys(RK_TURNS).forEach(side => {
    variants[`facing=${side},open=false`] = { model: 'egsf:block/rocket_console_model', y: RK_TURNS[side] }
    variants[`facing=${side},open=true`] = { model: 'egsf:block/rocket_console_open', y: RK_TURNS[side] }
  })
  return { variants: variants }
}

StartupEvents.registry('block', event => {
  const console_ = event.create('egsf:rocket_console', 'cardinal')
    .soundType('metal')
    .hardness(3.5)
    .resistance(6)
    .requiresTool(true)
    .tagBlock('minecraft:mineable/pickaxe')
    .model('egsf:block/rocket_console_model')
    .renderType('solid')
    .box(1, 0, 1, 15, 13, 15)
    .property(RK_LID)
    .defaultState(state => state.set(RK_LID, false))
    .notSolid()
    .lightLevel(0.4)
  console_.blockstateJson = rkConsoleStates()
})

StartupEvents.registry('item', event => {
  event.create('egsf:rocket_part').unstackable().modelJson({
    parent: 'minecraft:item/generated',
    textures: { layer0: 'egsf:item/tier_1_rocket' },
    overrides: RK_MODELS.map((part, i) => ({ predicate: { custom_model_data: i + 1 }, model: 'egsf:item/rocket/' + part }))
  })
})

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => {
    if (global.EG_ROCKET_DRAW) global.EG_ROCKET_DRAW(event)
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.ViewportEvent$ComputeCameraAngles', event => {
    if (global.EG_ROCKET_CAMERA) global.EG_ROCKET_CAMERA(event)
  })
  // the pilot sits inside the hull; Ad Astra seats them down at the engine
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderPlayerEvent$Pre', event => {
    if (global.EG_ROCKET_ABOARD && global.EG_ROCKET_ABOARD(event.getEntity())) event.setCanceled(true)
  })
}
