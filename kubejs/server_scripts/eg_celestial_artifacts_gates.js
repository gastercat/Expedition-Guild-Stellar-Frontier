// Expedition Guild: Celestial Artifacts only come from the relic appraisal desk
//
// Why (Project Maintainer, 2026-12-02 and 2026-12-12): Celestial Artifacts is
// the accessory tier after chapter 6. Players get them from the appraisal
// desk's astral pool, paid with the violet boss medal (eg_boss_medals.js), and
// one draw from the chapter 6 finale. Nothing else may hand them out:
// - every recipe of Celestial Artifacts and Celestial Core is removed, so
//   JEI shows none of their recipes (119 recipes in both jars; the mod's
//   own [itemToggle] switches only cover part of them).
// - kubejs/data/celestial_artifacts/loot_modifiers/** and
//   kubejs/data/celestial_core/loot_modifiers/**: all 47 global loot modifiers
//   (chests, fishing, mob drops of artifacts and crafting materials) keep their
//   type and loot table but never pass their condition (random_chance 0.0).
// - config/celestial_configs/celestial_artifacts-common.toml: giveItemsOnStart
//   = false, so new players do not get the Heirloom Necklace and the
//   Catastrophe Scroll.
//
// Sources:
// - Recipe and loot modifier ids: data/celestial_*/recipes and
//   data/celestial_*/loot_modifiers in celestial_artifacts-1.6.5.jar and
//   celestial_core-1.6.1.jar.
// - event.remove({ mod }) as in eg_celestisynth_gates.js; disabling a loot
//   modifier with a never-true condition as in VERIFIED_FORMATS.md
//   ("停用其他 mod 的 global loot modifier").

ServerEvents.recipes(event => {
  event.remove({ mod: 'celestial_artifacts' })
  event.remove({ mod: 'celestial_core' })
})
