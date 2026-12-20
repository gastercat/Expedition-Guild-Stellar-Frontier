// Expedition Guild: Simply Swords progression gates
//
// The unique weapons of Simply Swords come only from the stolen arms crates
// (scripts/build_stolen_arms.py); until 2026-12-20 some were the Vanguard's
// quest weapons. They do not drop from loot (config/simplyswords_main/
// loot.json5), but some can still be crafted upward: Righteous Relic -> Sunfire,
// and Slumbering -> Waking -> Awakened Lichblade. Those upgrades are removed.
//
// Sources: recipe ids are the file paths in simplyswords-forge-1.56.0-1.20.1.jar,
// data/simplyswords/recipes/<id>.json (minecraft:crafting_shaped). None of them
// are duplicated under data/simplyswords/safeload_recipes. Removal by id is
// verified in docs/collaboration/VERIFIED_FORMATS.md. Expect 6 removals
// from this script in latest.log.

const LOCKED_RELIC_RECIPES = [
  'simplyswords:righteous_relic',
  'simplyswords:tainted_relic',
  'simplyswords:sunfire',
  'simplyswords:harbinger',
  'simplyswords:waking_lichblade',
  'simplyswords:awakened_lichblade'
]

ServerEvents.recipes(event => {
  LOCKED_RELIC_RECIPES.forEach(id => event.remove({ id: id }))
})
