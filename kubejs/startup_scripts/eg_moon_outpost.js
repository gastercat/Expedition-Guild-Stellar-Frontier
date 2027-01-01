// Expedition Guild: what is found in the outpost on the moon
//
// docs/design/12_EGSF_Chapter_Content.md §3 "燃料". The rules: server_scripts/eg_moon_outpost.js.
// egsf:aerozine burns on contact with its other half, so a launch on it needs no liquid
// oxygen (RF_NEEDS_LOX in eg_rocket_fuel.js). It has neither bucket nor block: it is only ever
// in the tank of a rocket. The crate cannot be broken, or somebody would be left up there.
//
// Sources: fluid as in eg_rocket_fuel.js, noBucket and unbreakable: kubejs-forge-2001.6.5
// (javap), first use. The pack's texture is drawn by rena.

StartupEvents.registry('fluid', event => {
  event.create('egsf:aerozine').thinTexture(0xE8E2B0).noBucket().noBlock()
})

StartupEvents.registry('item', event => {
  event.create('egsf:return_fuel_pack').unstackable()
    .tooltip(Text.of({ text: '拿著對月球上的火箭按右鍵，一次加滿。不用液氧。', color: 'gray' }))
    .tooltip(Text.of({ text: '封條是完整的。沒有人用過。', color: 'dark_gray', italic: true }))
})

StartupEvents.registry('block', event => {
  event.create('egsf:return_fuel_crate', 'cardinal')
    .soundType('metal')
    .unbreakable()
    .noDrops()
    .model('egsf:block/return_fuel_crate_model')
    .renderType('solid')
    .box(1, 0, 1, 15, 12, 15)
    .notSolid()
})

// ---- the repairs: server_scripts/eg_moon_outpost_terminal.js, client_scripts/eg_moon_outpost_terminal.js
// What each of them takes, by the grade it ends in. Both sides read it. E and D were agreed with the
// Project Maintainer on 2026-12-30, p (the power, between D and C) is proposed 2027-01-02.
global.EG_OUTPOST_WORKS = {}
global.EG_OUTPOST_WORKS.e = { title: '修復前哨站　E 級', power: 100000, needs: [
  { item: 'ad_astra:steel_plate', name: '鋼板', count: 64 },
  { item: 'minecraft:glass', name: '玻璃', count: 128 },
  { item: 'minecraft:quartz_block', name: '石英塊', count: 64 },
  { item: 'create:precision_mechanism', name: '精密構件', count: 4 },
  { item: 'egsf:lox_canister', name: '液氧瓶', count: 4 },
  { item: 'minecraft:wheat_seeds', name: '小麥種子', count: 16 },
  { item: 'minecraft:carrot', name: '胡蘿蔔', count: 16 },
  { item: 'minecraft:potato', name: '馬鈴薯', count: 16 }
] }
global.EG_OUTPOST_WORKS.d = { title: '修復警報塔　D 級', power: 50000, needs: [
  { item: 'ad_astra:desh_ingot', name: 'Desh 錠', count: 32 },
  { item: 'minecraft:redstone_block', name: '紅石磚', count: 16 },
  { item: 'create:precision_mechanism', name: '精密構件', count: 2 },
  { item: 'minecraft:bell', name: '鐘', count: 1 }
] }
global.EG_OUTPOST_WORKS.p = { title: '接回電力', power: 100000, needs: [
  { item: 'ad_astra:desh_ingot', name: 'Desh 錠', count: 48 },
  { item: 'ad_astra:steel_plate', name: '鋼板', count: 64 },
  { item: 'minecraft:redstone_block', name: '紅石磚', count: 32 },
  { item: 'create:precision_mechanism', name: '精密構件', count: 4 }
] }

// Agreed 2027-01-02. It ends in a sphere that is whole but dark (server_scripts/eg_orrery.js).
global.EG_OUTPOST_WORKS.c = { title: '扶正星象儀　C 級', power: 150000, needs: [
  { item: 'create:brass_ingot', name: '黃銅錠', count: 64 },
  { item: 'ad_astra:desh_ingot', name: 'Desh 錠', count: 32 },
  { item: 'minecraft:amethyst_shard', name: '紫水晶碎片', count: 32 },
  { item: 'create:precision_mechanism', name: '精密構件', count: 4 }
] }

// The terminal has three looks (scripts/art/build_outpost_things.py): off, waiting (lit) and
// ready to start (lit and powered). States of the block, as for the lid of eg_rocket_stand.js.
const OT_STATES = Java.loadClass('net.minecraft.world.level.block.state.properties.BlockStateProperties')

function otTerminalStates() {
  const variants = {}
  const turns = { north: 0, east: 90, south: 180, west: 270 }
  Object.keys(turns).forEach(side => {
    [['false', 'false', 'off'], ['false', 'true', 'off'], ['true', 'false', 'wait'], ['true', 'true', 'ready']].forEach(look => {
      variants[`facing=${side},lit=${look[0]},powered=${look[1]}`] = { model: `egsf:block/repair_terminal_${look[2]}_model`, y: turns[side] }
    })
  })
  return { variants: variants }
}

// The alarm tower (scripts/art/build_alarm.py): cyan, and red while the outpost is attacked. These
// are only what stands still, the rest is drawn by client_scripts/eg_moon_alarm.js.
function otBellStates() {
  const variants = {}
  ;['north', 'east', 'south', 'west'].forEach((side, i) => {
    variants[`facing=${side},powered=false`] = { model: 'egsf:block/alarm_bell_calm', y: 90 * i }
    variants[`facing=${side},powered=true`] = { model: 'egsf:block/alarm_bell_red', y: 90 * i }
  })
  return { variants: variants }
}

StartupEvents.registry('block', event => {
  const terminal = event.create('egsf:repair_terminal', 'cardinal').soundType('metal').unbreakable().noDrops().model('egsf:block/repair_terminal_off_model').renderType('solid').box(0.5, 0, 0.5, 15.5, 20, 15.5).notSolid().lightLevel(0.4)
    .property(OT_STATES.LIT).property(OT_STATES.POWERED).defaultState(state => state.set(OT_STATES.LIT, false).set(OT_STATES.POWERED, false))
  terminal.blockstateJson = otTerminalStates()
  const bell = event.create('egsf:alarm_bell', 'cardinal').soundType('metal').unbreakable().noDrops().model('egsf:item/alarm_bell').renderType('solid').box(0.5, 0, 0.5, 15.5, 22, 15.5).notSolid().lightLevel(0.4).property(OT_STATES.POWERED).defaultState(state => state.set(OT_STATES.POWERED, false))
  bell.blockstateJson = otBellStates()
  const lamp = event.create('egsf:alarm_beacon').soundType('metal').unbreakable().noDrops().model('egsf:item/alarm_beacon').renderType('solid').box(1, 0, 1, 15, 20, 15).notSolid().lightLevel(0.8).property(OT_STATES.POWERED).defaultState(state => state.set(OT_STATES.POWERED, false))
  lamp.blockstateJson = { variants: { 'powered=false': { model: 'egsf:block/alarm_beacon_calm' }, 'powered=true': { model: 'egsf:block/alarm_beacon_red' } } }
  event.create('egsf:harvest_basket', 'cardinal').soundType('metal').unbreakable().noDrops().model('egsf:block/harvest_basket_model').renderType('solid').box(1, 0, 1, 15, 12, 15).notSolid()
})

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => { if (global.EG_OUTPOST_DRAW) global.EG_OUTPOST_DRAW(event); if (global.EG_LASERS_DRAW) global.EG_LASERS_DRAW(event) })
}
