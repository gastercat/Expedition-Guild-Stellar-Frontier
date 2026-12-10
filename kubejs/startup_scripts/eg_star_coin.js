// Expedition Guild: 星輝幣 (egsf:star_coin), the guild's own currency
//
// Decided with the Project Maintainer on 2026-12-10. Emeralds are a currency
// the pack can't control (villager trading halls turn crops into emeralds),
// so the guild pays in its own coin. The only sources are the quest book:
// the contract board (config/ftbquests/quests/chapters/contracts.snbt, built
// by scripts/build_contracts.py). Spending (warrant reapply fees, the guild
// quartermaster) comes in a later PR.
//
// Keep it a plain item with no NBT so FTB Quests item tasks can take it, and
// so Lightman's Currency's MasterCoinList (item-id based) could adopt it later
// without replacing the coin.
//
// Denominations (Project Maintainer, 2026-12-10): 星輝幣 = 1 (uncommon),
// 白金星輝幣 egsf:star_coin_platinum = 10 (rare), 星界星輝幣
// egsf:star_coin_astral = 100 (epic). The rarity colours the name and matches
// the rim colour of the texture. Quests only take the base coin; the
// exchange is on the contract board (scripts/build_contracts.py).
//
// Names from kubejs/assets/egsf/lang; textures egsf:item/<id>, drawn by
// scripts/art/build_star_coin.py from a GPT concept (variant 1).
//
// Source: StartupEvents.registry('item') and event.create, as in
// eg_dragonsteel_items.js.

StartupEvents.registry('item', event => {
  event.create('egsf:star_coin')
    .rarity('uncommon')
    .tooltip(Text.of({ text: '公會發的薪水。只有合約板發得出來，軍需處和討伐令認得它。', color: 'gray', italic: true }))
  event.create('egsf:star_coin_platinum')
    .rarity('rare')
    .tooltip(Text.of({ text: '一枚等於 10 枚星輝幣。合約板的兌換櫃檯可以換開或換回來。', color: 'gray', italic: true }))
  event.create('egsf:star_coin_astral')
    .rarity('epic')
    .tooltip(Text.of({ text: '一枚等於 10 枚白金星輝幣，也就是 100 枚星輝幣。', color: 'gray', italic: true }))
})
