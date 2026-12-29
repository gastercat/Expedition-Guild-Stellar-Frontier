// Expedition Guild: RP-1 and liquid oxygen, what a rocket flies on
//
// Diesel cokes up in an engine's cooling channels, so the guild refines it once more
// (Project Maintainer, 2026-12-29). RP-1 (egsf:rp1) goes in the tank; the liquid
// oxygen travels apart from it, as in a real rocket: one egsf:lox_canister per
// launch, taken from the pilot's inventory. Recipes and the launch check:
// server_scripts/eg_rocket_fuel.js. Which fuels a rocket takes:
// kubejs/data/ad_astra/tags/fluids/.
//
// Sources: kubejs-forge-2001.6.5 fluid/FluidBuilder (javap): thinTexture, bucketColor,
// noBlock. First fluid in this repo. Item: eg_building_voucher.js. Names in
// kubejs/assets/egsf/lang; the canister's texture is drawn by rena,
// .claude/art-briefs/rocket_fuel/.

StartupEvents.registry('fluid', event => {
  // No block: a bucket cannot be poured out, so there are no lakes of it.
  event.create('egsf:rp1')
    .thinTexture(0xE9C98F)
    .bucketColor(0xE9C98F)
    .noBlock()
})

StartupEvents.registry('item', event => {
  event.create('egsf:lox_canister')
    .maxStackSize(16)
    .tooltip(Text.of({ text: '放在身上，發射時消耗一瓶。', color: 'gray' }))
    .tooltip(Text.of({ text: '工程部：跟煤油分開放。我說真的，分開放。', color: 'dark_gray', italic: true }))
})
