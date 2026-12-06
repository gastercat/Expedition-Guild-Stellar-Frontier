// Expedition Guild: class skill items get EPIC rarity
//
// - minecraft:goat_horn is the Vanguard's war horn (eg_vanguard_war_cry.js).
// - minecraft:spyglass is the Gunner's weak point scope
//   (eg_gunner_weak_point.js), renamed 弱點觀測鏡 (Project Maintainer,
//   2026-12-06).
// Both get the enchanted golden apple's rarity, EPIC: the name shows in light
// purple and Legendary Tooltips draws the epic tooltip frame. This changes
// every goat horn and spyglass, crafted ones included, which is intended: any
// of them works as the class skill item.
// Names are in kubejs/assets/minecraft/lang, tooltips in
// kubejs/client_scripts/eg_war_horn_tooltip.js and eg_spyglass_tooltip.js.
//
// Sources (kubejs-forge-2001.6.5-build.26, javap):
// - ItemEvents.modification -> item/ItemModificationEventJS#modify(Ingredient,
//   Consumer<Item>), run once at startup. Changes need a game restart.
// - core/ItemKJS#kjs$setRarity(net.minecraft.world.item.Rarity), so
//   item.rarity = ... from JS. Confirmed in game for the goat horn
//   (VERIFIED_FORMATS.md, 2026-12-06).

ItemEvents.modification(event => {
  event.modify('minecraft:goat_horn', item => {
    item.rarity = 'epic'
  })
  event.modify('minecraft:spyglass', item => {
    item.rarity = 'epic'
  })
})
