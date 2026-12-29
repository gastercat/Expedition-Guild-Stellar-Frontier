// Expedition Guild: what is found in the outpost on the moon
//
// docs/design/12_EGSF_Chapter_Content.md §3 "燃料". The rules: server_scripts/eg_moon_outpost.js.
// egsf:aerozine burns on contact with its other half, so a launch on it needs no liquid
// oxygen (RF_NEEDS_LOX in eg_rocket_fuel.js). It has neither bucket nor block: it is only ever
// in the tank of a rocket. The crate cannot be broken, or somebody would be left up there.
//
// Sources: fluid as in eg_rocket_fuel.js, noBucket and unbreakable: kubejs-forge-2001.6.5
// (javap), first use. The pack's texture is drawn by rena.

StartupEvents.registry('fluid', event => {
  event.create('egsf:aerozine').thinTexture(0xE8E2B0).noBucket().noBlock()
})

StartupEvents.registry('item', event => {
  event.create('egsf:return_fuel_pack').unstackable()
    .tooltip(Text.of({ text: '拿著對月球上的火箭按右鍵，一次加滿。不用液氧。', color: 'gray' }))
    .tooltip(Text.of({ text: '封條是完整的。沒有人用過。', color: 'dark_gray', italic: true }))
})

StartupEvents.registry('block', event => {
  event.create('egsf:return_fuel_crate', 'cardinal')
    .soundType('metal')
    .unbreakable()
    .noDrops()
    .model('egsf:block/return_fuel_crate_model')
    .renderType('solid')
    .box(1, 0, 1, 15, 12, 15)
    .notSolid()
})
