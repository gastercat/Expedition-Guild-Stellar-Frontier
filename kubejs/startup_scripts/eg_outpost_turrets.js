// Expedition Guild: the turrets of the outpost on the moon: blocks and item
//
// docs/design/12_EGSF_Chapter_Content.md §3 "守備戰" (Project Maintainer, 2026-12-30 and 2027-01-02). What they do:
// server_scripts/eg_outpost_turrets.js; what turns and shines: client_scripts/eg_outpost_turrets.js; models:
// scripts/art/build_turret.py. The turret in the hand is an item of its own: nobody may place blocks in the outpost, the
// script does it, and only on a socket.
//
// Sources: block builder as in eg_moon_outpost.js; noItem: BlockBuilder (kubejs-forge-2001.6.5, javap), first use.

const TU_POWERED = Java.loadClass('net.minecraft.world.level.block.state.properties.BlockStateProperties').POWERED

function tuLooks(name) { return { variants: { 'powered=false': { model: `egsf:block/${name}_off` }, 'powered=true': { model: `egsf:block/${name}_on` } } } }

// With a rightClick of its own a block says on both sides that the click is used (BasicBlockJS#use, KubeJS 2001.6.5).
// Without it the client also uses what is in the hand: a capacitor switched itself on. The work is in server_scripts.
const TU_TAKEN = click => {}

StartupEvents.registry('block', event => {
  const socket = event.create('egsf:turret_socket').soundType('metal').unbreakable().noDrops().model('egsf:block/turret_socket_on').renderType('solid').notSolid().noItem().rightClick(TU_TAKEN).property(TU_POWERED).defaultState(state => state.set(TU_POWERED, false))
  socket.blockstateJson = tuLooks('turret_socket')
  const base = event.create('egsf:outpost_turret_base').soundType('metal').unbreakable().noDrops().model('egsf:block/turret_base_on').renderType('solid').box(1, 0, 1, 15, 20, 15).notSolid().lightLevel(0.3).noItem().rightClick(TU_TAKEN).property(TU_POWERED).defaultState(state => state.set(TU_POWERED, false))
  base.blockstateJson = tuLooks('turret_base')
  event.create('egsf:power_coupler', 'cardinal').soundType('metal').unbreakable().noDrops().model('egsf:block/power_coupler_model').renderType('solid').box(4, 0, 4, 12, 14, 12).notSolid().lightLevel(0.3).noItem().rightClick(TU_TAKEN)
})

StartupEvents.registry('item', event => {
  event.create('egsf:outpost_turret').maxStackSize(8).modelJson({ parent: 'egsf:item/outpost_turret_whole' }).tooltip(Text.gray('拿著它點前哨站地板上的砲座。吃前哨站的電，不吃子彈。'))
})
