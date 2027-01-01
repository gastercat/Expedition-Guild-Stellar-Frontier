// Expedition Guild: guild repair bench and repair kits
//
// docs/design/11_EGSF_Guild_Arsenal.md §10, decided with the Project
// Maintainer on 2026-12-17/18. Guild gear is repaired at the guild
// repair bench with repair kits instead of XP and the anvil. The bench logic
// is in server_scripts/eg_guild_repair.js, the kit recipes too.
// - egsf:guild_repair_bench: right-click it holding damaged guild gear. No Create power needed (Project Maintainer, 2026-12-18).
// - egsf:repair_kit_iron / _rift / _dragon / _astral: one kit per click fixes the whole piece, four tiers by
//   the chapter of the gear (Ch1-3 / Ch4 / Ch5-6 / Ch7-9). A higher kit also fixes
//   lower gear.
// Names come from kubejs/assets/egsf/lang. The kit textures are cut from a GPT
// sheet by scripts/art/build_repair_art.py. The bench is an OBJ model made by
// scripts/art/build_guild_benches.py (Project Maintainer, 2026-12-28: it should
// look like something you hammer on; the magic went to its twin,
// eg_upgrade_altar.js). 'cardinal' since then: a bench placed before that has no
// facing saved and gets the default one, north.
//
// Sources: StartupEvents.registry('item') as in eg_dragonsteel_items.js.
// StartupEvents.registry('block') with textureAll / texture / hardness /
// resistance / soundType / requiresTool / tagBlock is dev.latvian.mods.kubejs.
// block.BlockBuilder in kubejs-forge-2001.6.5-build.26 (javap); so are model /
// box (in sixteenths) / notSolid / renderType / lightLevel (0-1, times 15).
// First 3D block in this repo: confirm the look in game.

StartupEvents.registry('item', event => {
  const kit = (id, rarity, text) => event.create(id)
    .rarity(rarity)
    .tooltip(Text.of({ text: text, color: 'gray', italic: true }))
  kit('egsf:repair_kit_iron', 'common', '拿著受損的公會裝備點公會維修台，一包修好一件。修得了第 1–3 章的裝備。')
  kit('egsf:repair_kit_rift', 'uncommon', '拿著受損的公會裝備點公會維修台，一包修好一件。修得了第 1–4 章的裝備。')
  kit('egsf:repair_kit_dragon', 'rare', '拿著受損的公會裝備點公會維修台，一包修好一件。修得了第 1–6 章的裝備。')
  kit('egsf:repair_kit_astral', 'epic', '拿著受損的公會裝備點公會維修台，一包修好一件。修得了第 1–9 章的裝備。')
})

StartupEvents.registry('block', event => {
  event.create('egsf:guild_repair_bench', 'cardinal')
    .soundType('metal')
    .hardness(3.5)
    .resistance(6)
    .requiresTool(true)
    .tagBlock('minecraft:mineable/pickaxe')
    // The file is not called guild_repair_bench: KubeJS generates that one.
    .model('egsf:block/guild_repair_bench_model')
    .renderType('solid')
    // 11.5 high: an enchanting table is 12. notSolid, or the ground under the
    // open legs would not be drawn.
    .box(0, 0, 0, 16, 11.5, 16)
    .notSolid()
    .lightLevel(0.5)
})
