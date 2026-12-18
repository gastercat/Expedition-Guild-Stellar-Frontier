// Expedition Guild: guild repair bench and repair kits
//
// docs/design/11_EGSF_Guild_Arsenal.md §10, decided with the Project
// Maintainer on 2026-12-17/18. Guild gear and guns are repaired at the guild
// repair bench with repair kits instead of XP and the anvil. The bench logic
// is in server_scripts/eg_guild_repair.js, the kit recipes too.
// - egsf:guild_repair_bench: right-click it holding damaged guild gear or a
//   gun. No Create power needed (Project Maintainer, 2026-12-18).
// - egsf:repair_kit_iron / _rift / _dragon: one kit per click, three tiers by
//   the chapter of the gear (Ch1-3 / Ch4 / Ch5-6). A higher kit also fixes
//   lower gear.
// Names come from kubejs/assets/egsf/lang. Kit textures are drawn by
// scripts/art/build_repair_kits.py; the bench reuses Create's andesite casing
// and the vanilla smithing table top, so it needs no texture of its own.
//
// Sources: StartupEvents.registry('item') as in eg_dragonsteel_items.js.
// StartupEvents.registry('block') with textureAll / texture / hardness /
// resistance / soundType / requiresTool / tagBlock is dev.latvian.mods.kubejs.
// block.BlockBuilder in kubejs-forge-2001.6.5-build.26 (javap). First custom
// block in this repo: confirm the model and the pickaxe drop in game.

StartupEvents.registry('item', event => {
  const kit = (id, rarity, text) => event.create(id)
    .rarity(rarity)
    .tooltip(Text.of({ text: text, color: 'gray', italic: true }))
  kit('egsf:repair_kit_iron', 'common', '拿著受損的公會裝備或槍點公會維修台，修好 1/4 耐久。修得了第 1–3 章的裝備。')
  kit('egsf:repair_kit_rift', 'uncommon', '拿著受損的公會裝備或槍點公會維修台，修好 1/4 耐久。修得了第 1–4 章的裝備。')
  kit('egsf:repair_kit_dragon', 'rare', '拿著受損的公會裝備或槍點公會維修台，修好 1/4 耐久。修得了第 1–6 章的裝備。')
})

StartupEvents.registry('block', event => {
  event.create('egsf:guild_repair_bench')
    .soundType('metal')
    .hardness(3.5)
    .resistance(6)
    .requiresTool(true)
    .tagBlock('minecraft:mineable/pickaxe')
    .textureAll('create:block/andesite_casing')
    .texture('up', 'minecraft:block/smithing_table_top')
})
