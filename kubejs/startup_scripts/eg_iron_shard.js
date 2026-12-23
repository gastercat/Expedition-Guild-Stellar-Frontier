// Expedition Guild: the piece of iron nobody can read (egsf:iron_shard)
//
// Ch3 hands it out after Naga (config/ftbquests/quests/chapters/3.snbt). It has
// no use yet: later chapters come back to it (docs/design/13_EGSF_Story.md §3,
// spoilers). An item of its own, not a renamed vanilla one, so it cannot be
// crafted away by accident and a quest can ask for it.
//
// Names from kubejs/assets/egsf/lang; texture drawn by hand (32x32), picked by
// the Project Maintainer from three versions on 2026-12-23.
//
// Source: StartupEvents.registry('item') and event.create, as in
// eg_building_voucher.js; unstackable as in eg_corona_staff.js.

StartupEvents.registry('item', event => {
  event.create('egsf:iron_shard')
    .unstackable()
    .rarity('uncommon')
    .tooltip(Text.of({ text: '刻著三個字，沒有人看得懂。', color: 'gray', italic: true }))
})
