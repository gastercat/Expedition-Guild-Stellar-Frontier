// Expedition Guild: 軍需處折扣券 (egsf:shop_coupon)
//
// Project Maintainer, 2026-12-26: only the guild's own people give coupons, and
// only so many. The last step of each of the ten errands gives one
// (scripts/build_errands.py), so nobody ever gets more than ten. Lightman's
// Currency has a coupon too, but it only works where a shop's owner has set the
// same code; this one is for the quartermaster, and the guild bears the cost.
//
// What it does: server_scripts/eg_shop_coupon.js. CP_MOST there is the 5 below.
// Source: StartupEvents.registry('item') as in eg_star_coin.js. Texture by rena.

StartupEvents.registry('item', event => {
  event.create('egsf:shop_coupon').maxStackSize(16).rarity('uncommon')
    .tooltip(Text.of({ text: '跟軍需官買一件東西半價，最多折 5 枚星輝幣。', color: 'gold' }))
    .tooltip(Text.of({ text: '在貨架最上面拿出來才算，用過就收走。', color: 'gray' }))
    .tooltip(Text.of({ text: '背面有人用鉛筆寫著：「真的可以用。」', color: 'gray', italic: true }))
})
