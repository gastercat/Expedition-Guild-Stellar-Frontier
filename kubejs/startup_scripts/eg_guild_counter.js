// Expedition Guild: the counters guild staff stand behind
//
// Put a counter down and the head of that department takes the place behind it
// (server_scripts/eg_guild_npc.js). One department so far, to try it out
// (Project Maintainer, 2026-12-23).
//
// Model: kubejs/assets/egsf/models/block/guild_counter_engineering_model.json,
// vanilla textures only. Its front is north: 'cardinal' turns it to the player.
//
// Sources: event.create(id, 'cardinal') = HorizontalDirectionalBlockBuilder
// (kubejs-forge-2001.6.5-build.26, BuiltinKubeJSPlugin and javap); the rest as
// in eg_guild_repair_items.js. First 'cardinal' block in this repo: confirm in
// game that it turns.

StartupEvents.registry('block', event => {
  event.create('egsf:guild_counter_engineering', 'cardinal')
    .soundType('wood')
    .hardness(2.5)
    .resistance(6)
    .tagBlock('minecraft:mineable/axe')
    // Not called guild_counter_engineering: KubeJS generates that one.
    .model('egsf:block/guild_counter_engineering_model')
    .renderType('cutout')
    .box(0, 0, 0, 16, 15, 16)
    .notSolid()
})
