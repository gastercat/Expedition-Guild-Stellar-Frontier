// Expedition Guild: 建築兌換券 (egsf:building_voucher)
//
// Earned by donating a few building materials, spent on a whole building in
// the 建築兌換 chapter (config/ftbquests/quests/chapters/exchange.snbt, built by
// scripts/build_exchange.py). Decided with the Project Maintainer on 2026-12-22.
// Plain item with no NBT, so FTB Quests item tasks can take it.
//
// Names from kubejs/assets/egsf/lang; texture drawn by
// scripts/art/build_building_voucher.py.
//
// Source: StartupEvents.registry('item') and event.create, as in eg_star_coin.js.

StartupEvents.registry('item', event => {
  event.create('egsf:building_voucher')
    .rarity('uncommon')
    .tooltip(Text.of({ text: '工程部蓋過章的。去任務書的「建築兌換」換一棟房子，建材公會出。', color: 'gray', italic: true }))
})
