// Expedition Guild: the counters guild staff stand behind
//
// Put a counter down and the head of that department takes the place behind it
// (server_scripts/eg_guild_npc.js). Engineering came first, then the reception of
// the guild hall, the kitchen and the forge (Project Maintainer, 2026-12-23), then
// the arcane college, the hunting section, the appraiser, the warehouse, the
// armory, the quartermaster and the exploration section, and for Ch7 the astral
// bureau (2026-12-29).
//
// Models: kubejs/assets/egsf/models/block/guild_counter_<name>_model.json, vanilla
// textures only. Their front is north: 'cardinal' turns it to the player.
//
// Sources: event.create(id, 'cardinal') = HorizontalDirectionalBlockBuilder
// (kubejs-forge-2001.6.5-build.26, BuiltinKubeJSPlugin and javap); the rest as
// in eg_guild_repair_items.js. First 'cardinal' block in this repo: confirm in
// game that it turns.

StartupEvents.registry('block', event => {
  const counter = (name, light) => event.create('egsf:guild_counter_' + name, 'cardinal')
    .soundType('wood')
    .hardness(2.5)
    .resistance(6)
    .tagBlock('minecraft:mineable/axe')
    // Not called guild_counter_<name>: KubeJS generates that one.
    .model('egsf:block/guild_counter_' + name + '_model')
    .renderType('cutout')
    .box(0, 0, 0, 16, 15, 16)
    .notSolid()
    .lightLevel(light)
  counter('engineering', 0)
  counter('reception', 0.7)
  counter('kitchen', 0)
  counter('forge', 0.3)
  counter('arcane', 0)
  counter('hunt', 0)
  counter('appraisal', 0.7)
  counter('warehouse', 0)
  counter('armory', 0)
  counter('quartermaster', 0)
  counter('exploration', 0.4)
  counter('astral', 0.4)
  counter('astral_moon', 0.4)          // the same one, set up in the outpost (server_scripts/eg_orrery.js)
})
