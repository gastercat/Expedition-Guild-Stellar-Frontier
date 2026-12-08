// Expedition Guild: Celestisynth only supplies the Vanguard's Ch5 guild
// legendary (celestisynth:solaris)
//
// Why (Project Maintainer, 2026-12-08): Celestisynth is installed for one
// weapon, Solaris, which the forge quest trades for the Ch5 Vanguard weapon
// (function egsf:forge/ch5_solaris). Its other seven weapons, two armor sets
// and spell book are kept for later chapters or postgame, so nothing of it may
// be crafted:
// - every recipe of the mod is removed, including the Starlit Factory and the
//   Celestial Workbench, so JEI shows no Celestisynth recipe.
// The rest is switched off with datapack overrides, because the mod's own
// config (CSCommonConfig) only has the Keres griefing toggle:
// - kubejs/data/celestisynth/forge/biome_modifier/*.json: the four crater and
//   spike features (forge:none).
// - kubejs/data/celestisynth/forge/structure_modifier/nether_fortress_spawns.json:
//   the Star Monolith spawns in Nether fortresses, which summon Traversers
//   (forge:none).
// - kubejs/data/celestisynth/loot_tables/chests/*.json: empty tables, so the
//   two global loot modifiers that merge them into dungeon and Nether chests
//   add nothing.
//
// Sources:
// - Recipe ids: data/celestisynth/recipes/*.json in
//   celestisynth-1.20.1-1.3.4-all.jar (30 recipes, types minecraft:crafting_*,
//   smelting, blasting, smithing and celestisynth:starlit_factory).
// - event.remove({ mod }) as in eg_gateways.js (kubejs-forge-2001.6.5,
//   RecipesEventJS; VERIFIED_FORMATS.md).
// - forge:none is registered for both biome and structure modifiers
//   (ForgeMod, NoneBiomeModifier / NoneStructureModifier in
//   forge-1.20.1-47.4.10-universal.jar). First use in this repo.

ServerEvents.recipes(event => {
  event.remove({ mod: 'celestisynth' })
})
