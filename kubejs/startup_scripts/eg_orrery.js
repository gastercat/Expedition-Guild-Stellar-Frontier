// Expedition Guild: the seat of the orrery in the outpost on the moon, and the core that was kept for it
//
// What they do: server_scripts/eg_orrery.js. Pictures: scripts/art/build_orrery_seat.py. The seat
// says itself that a click is used (rightClick, as in eg_outpost_turrets.js).

function oyStates() {
  const turns = { north: 0, east: 90, south: 180, west: 270 }
  const variants = {}
  Object.keys(turns).forEach(side => {
    variants[`facing=${side},lit=false`] = { model: 'egsf:block/orrery_seat_off', y: turns[side] }
    variants[`facing=${side},lit=true`] = { model: 'egsf:block/orrery_seat_on', y: turns[side] }
  })
  return { variants: variants }
}

StartupEvents.registry('block', event => {
  const seat = event.create('egsf:orrery_seat', 'cardinal').soundType('metal').unbreakable().noDrops().model('egsf:block/orrery_seat_off').renderType('cutout').box(2, 0, 2, 14, 14, 14).notSolid().lightLevel(0.6).noItem()
    .property(OT_STATES.LIT).defaultState(state => state.set(OT_STATES.LIT, false)).rightClick(click => {})
  seat.blockstateJson = oyStates()
})

StartupEvents.registry('item', event => {
  event.create('egsf:spare_core').unstackable().rarity('uncommon')
    .tooltip(Text.of({ text: '標籤上寫著：「不要用到最好。」', color: 'gray', italic: true }))
    .tooltip(Text.of({ text: '放進前哨站星象儀的底座。', color: 'dark_gray' }))
})
