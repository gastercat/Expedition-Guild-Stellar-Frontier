// Expedition Guild: the lunch box for the dragon hunt
//
// docs/design/12_EGSF_Chapter_Content.md §1 (Ch5 炊事部：決戰糧食) and
// 04 §9: food may give endurance, resistance, speed or healing for some
// minutes, never maximum health or damage. No fire resistance, or the fire
// dragon is no threat (Project Maintainer, 2026-12-14).
//
// Eating a second one only starts the time again: the same effects do not add
// up. Recipe: server_scripts/eg_dragon_hunt_bento.js. Texture:
// scripts/art/build_bento.py.
//
// Source: ItemBuilder#food and FoodBuilder#effect(id, ticks, amplifier, chance)
// in kubejs-forge-2001.6.5-build.26 (javap). First use: confirm in game.

StartupEvents.registry('item', event => {
  event.create('egsf:dragon_hunt_bento')
    .rarity('uncommon')
    .maxStackSize(16)
    .food(food => food
      .hunger(12)
      .saturation(0.8)
      .alwaysEdible()
      .effect('minecraft:resistance', 3 * 60 * 20, 0, 1)
      .effect('minecraft:regeneration', 60 * 20, 0, 1))
    .tooltip(Text.of({ text: '抗性 I 3 分鐘、回復 I 1 分鐘。不防火，看到龍吸氣還是要跑。', color: 'gray', italic: true }))
})
