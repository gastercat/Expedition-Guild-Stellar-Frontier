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
// Name from kubejs/assets/egsf/lang; texture egsf:item/star_coin, drawn by
// scripts/art/build_star_coin.py from a GPT concept (variant 1). Rarity
// uncommon is part of the denomination scheme: the planned x10 coin is rare
// and the x100 coin epic, matching their rim colours (see that script).
//
// Source: StartupEvents.registry('item') and event.create, as in
// eg_dragonsteel_items.js.

StartupEvents.registry('item', event => {
  event.create('egsf:star_coin')
    .rarity('uncommon')
    .tooltip(Text.of({ text: '公會發的薪水。只有合約板發得出來，軍需處和討伐令認得它。', color: 'gray', italic: true }))
})
