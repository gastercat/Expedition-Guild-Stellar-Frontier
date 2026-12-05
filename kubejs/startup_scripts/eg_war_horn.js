// Expedition Guild: Vanguard war horn rarity
//
// The goat horn is the Vanguard's war horn (eg_vanguard_war_cry.js). It gets
// the enchanted golden apple's rarity, EPIC, so its name shows in light purple
// like the other guild-issued gear that matters. This changes every goat horn,
// which is fine: any goat horn is a war horn in a Vanguard's hands.
// The name is in kubejs/assets/minecraft/lang, the tooltip in
// kubejs/client_scripts/eg_war_horn_tooltip.js.
//
// Sources (kubejs-forge-2001.6.5-build.26, javap):
// - ItemEvents.modification -> item/ItemModificationEventJS#modify(Ingredient,
//   Consumer<Item>), run once at startup. Changes need a game restart.
// - core/ItemKJS#kjs$setRarity(net.minecraft.world.item.Rarity), so
//   item.rarity = ... from JS. Vanilla Rarity is COMMON / UNCOMMON / RARE / EPIC;
//   the enchanted golden apple uses EPIC (Items.ENCHANTED_GOLDEN_APPLE).
// First use of ItemEvents.modification in this repo: confirm in game that the
// horn's name is light purple.

ItemEvents.modification(event => {
  event.modify('minecraft:goat_horn', item => {
    item.rarity = 'epic'
  })
})
