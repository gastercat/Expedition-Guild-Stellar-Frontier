// Expedition Guild: Glint & Glamour only paints the guild's own legendaries
//
// Why (Project Maintainer, 2026-12-09): the mod is installed so a guild
// legendary that shares its item id with an earlier one (the Vanguard's Ch5
// and Ch6 Solaris) can look different. The glint is written into the item's
// NBT by the forge function (customglint:{layers:[...]}), so players never
// need the mod's own tools. Painting any item would make the guild glint
// common, so nothing of it may be crafted or looted:
// - every recipe of the mod is removed: the Glint Table, Glint Bag, glint and
//   glow trims, trim powder, tears and their smithing and dye recipes.
// - kubejs/data/customglint/loot_modifiers/glint_trim_loot_modifier.json:
//   the modifier that adds glint trims to every chests/ loot table gets a
//   condition that never passes (random_chance 0.0). The other modifier,
//   glint_loot_modifier, only applies glints registered for a loot table
//   (CustomGlint.LOOT_GLINTS), which stays empty unless an op runs
//   /glint rule (the /glint command needs permission level 2).
//
// Sources (Glint-and-Glamour-1.9.0-1.20.1.jar, javap):
// - Recipe ids: data/customglint/recipes/*.json (20 recipes).
// - GlintTrimLootModifier#doApply only acts on loot tables whose path starts
//   with "chests/"; LootModifier checks the JSON "conditions" before doApply
//   (forge-1.20.1-47.4.10). First use of a condition to switch a global loot
//   modifier off in this repo.
// - GlintCommand#register: requires hasPermission(2).
// - event.remove({ mod }) as in eg_celestisynth_gates.js.

ServerEvents.recipes(event => {
  event.remove({ mod: 'customglint' })
})
