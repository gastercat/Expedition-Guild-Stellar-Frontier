// Expedition Guild: Simply Swords progression gates
//
// Vanguard evolution weapons come only from guild quests (Ch3 after Naga, Ch4
// after the Nexus defense, Ch5 before the dragon), with quest-set attack attributes. Unique weapons no
// longer drop from loot (config/simplyswords_main/loot.json5), but the relic
// line can still be crafted upward: the Ch3 Righteous Relic + Runic Tablet +
// enchanted golden apples + dragon's breath makes Sunfire, skipping the Ch4
// quest. Remove the relic upgrade recipes so the quest is the only way.
//
// The Lichblade line is gated the same way: Slumbering -> Waking -> Awakened
// Lichblade are crafting upgrades, and the Awakened Lichblade is the Ch5
// longsword evolution, so both upgrade recipes are removed too. (Slumbering
// Lichblade only came from loot, which is already off, so this is a safety net.)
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
