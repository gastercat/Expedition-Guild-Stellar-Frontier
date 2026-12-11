// Expedition Guild: 公會書架印記 (guild shelf seals)
//
// Decided with the Project Maintainer on 2026-12-11. Apotheosis' enchanting
// table strength comes from its bookshelves: every shelf has a maxEterna, and
// the table can't go past the highest maxEterna around it
// (data/apotheosis/enchanting_stats/*.json in Apotheosis-1.20.1-7.4.8.jar).
// The shelf materials themselves (Nether bricks, prismarine, echo shards,
// dragon breath) are open from Chapter 1, so each tier of shelf recipe takes
// one of these seals instead (kubejs/server_scripts/eg_shelf_seal_recipes.js).
// The seals are sold for 星輝幣 at the 軍需處 and open by chapter
// (scripts/build_contracts.py). Players may trade seals and shelves; that is
// intended (shelf materials are a tradeable good for the later player shops).
//
//   shelf_seal_tidefire     熔潮印記  Hellshelf, Seashelf           uncommon  Ch3
//   shelf_seal_blazecrystal 熾晶印記  Blazing/Glowing, Crystal/Heart rare      Ch4
//   shelf_seal_abyss        深淵印記  Deepshelf, Sculkshelf series   epic      Ch5
//   shelf_seal_end          終界印記  Endshelf series                epic      postgame
//
// Plain items with no NBT so FTB Quests item tasks can take them. Names from
// kubejs/assets/egsf/lang; textures egsf:item/<id>, drawn by
// scripts/art/build_shelf_seals.py from a GPT concept.
//
// Source: StartupEvents.registry('item') and event.create, as in
// eg_star_coin.js.

StartupEvents.registry('item', event => {
  event.create('egsf:shelf_seal_tidefire')
    .rarity('uncommon')
    .tooltip(Text.of({ text: '公會核發的書架印記。地獄書架和海洋書架的配方要用一枚。', color: 'gray', italic: true }))
  event.create('egsf:shelf_seal_blazecrystal')
    .rarity('rare')
    .tooltip(Text.of({ text: '熾焰、輝光地獄書架，還有水晶、海心海洋書架的配方要用一枚。', color: 'gray', italic: true }))
  event.create('egsf:shelf_seal_abyss')
    .rarity('epic')
    .tooltip(Text.of({ text: '深淵書架和幽匿書架的配方要用一枚。', color: 'gray', italic: true }))
  event.create('egsf:shelf_seal_end')
    .rarity('epic')
    .tooltip(Text.of({ text: '終界書架的配方要用一枚。公會只發給打完龍的人。', color: 'gray', italic: true }))
})
