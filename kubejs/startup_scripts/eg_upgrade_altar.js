// Expedition Guild: the upgrade altar (升級儀式台)
//
// The twin of the guild repair bench: one is hammered on, the other is magic
// (Project Maintainer, 2026-12-28). From Chapter 3 on, an old piece of
// guild gear is changed for a better one here: the list is in
// server_scripts/eg_forge_orders.js, the show in server_scripts/eg_upgrade_altar.js.
//
// Model and textures: scripts/art/build_guild_benches.py. The star, the ring,
// the panels and the sparks over the table are drawn by
// client_scripts/eg_upgrade_altar.js.
//
// Sources: 'cardinal' (front to the north, turned to the player): eg_guild_counter.js.
// model, box, notSolid, lightLevel: eg_guild_repair_items.js. RenderLevelStageEvent:
// eg_soul_lantern.js.

StartupEvents.registry('block', event => {
  event.create('egsf:guild_upgrade_altar', 'cardinal')
    .soundType('metal')
    .hardness(3.5)
    .resistance(6)
    .requiresTool(true)
    .tagBlock('minecraft:mineable/pickaxe')
    .model('egsf:block/guild_upgrade_altar_model')
    .renderType('solid')
    .box(0, 0, 0, 16, 12, 16)
    .notSolid()
    .lightLevel(0.7)
})

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => {
    if (global.EG_ALTAR_DRAW) global.EG_ALTAR_DRAW(event)
  })
}
