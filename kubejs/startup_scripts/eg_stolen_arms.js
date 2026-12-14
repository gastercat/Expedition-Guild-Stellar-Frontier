// Expedition Guild: 失竊軍械 (stolen arms), the reward items
//
// Decided with the Project Maintainer on 2026-12-14 (docs/design/04 13.13):
// - egsf:arms_crate_ch5 / _ch6: one random piece of gear, a third for each
//   class. Right-click opens it (server_scripts/eg_stolen_arms.js).
// - egsf:arms_voucher: ten buy one piece of the player's choice
//   (config/ftbquests/quests/chapters/stolen_arms.snbt).
// - egsf:rare_arms_shard: three, right-click, one draw from the rare pool of
//   all classes. No pity on purpose.
// What is inside and every number: scripts/build_stolen_arms.py.
//
// Plain items with no NBT, so shops, the auction house and FTB Quests item
// tasks can take them. Textures: scripts/art/build_stolen_arms_icons.py.
// Source: StartupEvents.registry('item') as in eg_boss_medals.js.

StartupEvents.registry('item', event => {
  const crates = [['egsf:arms_crate_ch5', 'rare', '5'], ['egsf:arms_crate_ch6', 'epic', '6']]
  crates.forEach(c => {
    event.create(c[0])
      .rarity(c[1])
      .maxStackSize(16)
      .tooltip(Text.of({ text: '封條上寫著「內容物以開箱為準」。', color: 'gray', italic: true }))
      .tooltip(Text.of({ text: '拿在手上按右鍵：隨機一件第 ' + c[2] + ' 章裝備，三個職業機會一樣。', color: 'yellow' }))
  })
  event.create('egsf:arms_voucher')
    .rarity('uncommon')
    .tooltip(Text.of({ text: '軍械部蓋過章的。收到 10 張，可以在「失竊軍械」照自己的職業挑一件。', color: 'gray', italic: true }))
  event.create('egsf:rare_arms_shard')
    .rarity('epic')
    .glow(true)
    .tooltip(Text.of({ text: '看得出來是好東西，看不出來是什麼東西。', color: 'gray', italic: true }))
    .tooltip(Text.of({ text: '湊滿 3 枚拿在手上按右鍵：隨機一件稀有軍械，三個職業混抽，沒有保底。', color: 'yellow' }))
})
