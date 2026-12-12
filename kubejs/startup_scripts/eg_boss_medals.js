// Expedition Guild: Boss 討伐獎章 (egsf:boss_medal_bronze / _silver / _gold)
//
// Decided with the Project Maintainer on 2026-12-12. The relic appraisal desk
// used to take Twilight Forest trophies and Terramity souls. Trophies drop
// once per kill, so in a party only one player could appraise, and the same
// trophy was also wanted for the loot hall. Souls were easy to farm (any
// spawner drops 3-5 Accursed Souls, more with Fortune). Now every player near
// a boss when it dies gets a medal (eg_boss_medals.js in
// server_scripts), and the desk takes medals only.
//
// One tier per appraisal pool, like the 星輝幣 denominations: bronze for the
// basic pool, silver for the advanced pool, gold for the hidden pool. The
// rarity colours the name. Plain items with no NBT, so FTB Quests item tasks
// can take them.
//
// Names from kubejs/assets/egsf/lang; textures egsf:item/<id>, drawn by
// scripts/art/build_boss_medals.py from a GPT concept (direction A, with an
// astral touch the Project Maintainer asked for).
//
// Source: StartupEvents.registry('item') and event.create, as in
// eg_star_coin.js.

StartupEvents.registry('item', event => {
  event.create('egsf:boss_medal_bronze')
    .rarity('uncommon')
    .tooltip(Text.of({ text: '打倒 Naga 或 Lich 時，在場的每位隊員都拿得到。遺物鑑定所拿它抽基本池。', color: 'gray', italic: true }))
  event.create('egsf:boss_medal_silver')
    .rarity('rare')
    .tooltip(Text.of({ text: '打倒暮色森林中段的 Boss，或 Terramity 的 Gob、Super Sniffer 時發的。遺物鑑定所拿它抽進階池。', color: 'gray', italic: true }))
  event.create('egsf:boss_medal_gold')
    .rarity('epic')
    .tooltip(Text.of({ text: '打倒 Alpha Yeti、Snow Queen、Warden，或 Terramity 的暗影巫師、Ultra Sniffer 時發的。遺物鑑定所拿它抽秘藏池。', color: 'gray', italic: true }))
  // Violet (2026-12-12): the astral pool (Celestial Artifacts). For now the
  // chapter 6 finale hands out one; which bosses drop it is decided later.
  event.create('egsf:boss_medal_astral')
    .rarity('epic')
    .tooltip(Text.of({ text: '第 6 章終章「龍族的回應」發的。之後更強的 Boss 也會發。遺物鑑定所拿它抽星界池。', color: 'gray', italic: true }))
})
