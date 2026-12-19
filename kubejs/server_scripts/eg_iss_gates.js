// Expedition Guild: Iron's Spells progression gates
//
// Iron's Spells inscribes spells onto scrolls and spell books with ink. Ink
// rarity caps spell rarity: common and uncommon ink are fine for the early
// chapters, but rare, epic and legendary ink unlock spells that would skip the
// Boss Gate progression.
//
// For now the Alchemist Cauldron cannot brew rare ink. Epic ink is brewed from
// rare ink and legendary ink from epic ink, so removing all three brew recipes
// stops the chain. Since 2026-12-19 the guild supplies them by chapter instead:
// Create mixing with a chapter material (eg_create_supply.js) and the 軍需處
// (scripts/build_contracts.py), with scroll levels capped by chapter in
// eg_scroll_training.js. Chest loot is capped separately with data files (common and
// uncommon ink only, scroll quality <= 0.5), see kubejs/data/irons_spellbooks/README.md.
//
// Sources: recipe ids are the file paths in irons_spellbooks-1.20.1-3.16.4.jar,
// data/irons_spellbooks/recipes/alchemist_cauldron/brew_<rarity>_ink.json
// (type irons_spellbooks:alchemist_cauldron_brew). Removal by id is verified in
// docs/collaboration/VERIFIED_FORMATS.md. First use on this recipe type:
// confirm in latest.log that KubeJS reports "removed 3 recipes" or more.
//
// Staves (Arcanist staff ladder, decided 2026-12-08 with the Project
// Maintainer): the guild hands them out one chapter at a time, each quest
// taking the previous staff back, like the Vanguard evolution weapons.
// - Ch2 Graybeard Staff, Ch3 Artificer's Cane, Ch4 one element staff to match
//   the robe (Pyrium Staff, Ice Staff, Lightning Rod), Ch5
//   egsf:corona_judgment, Ch6 egsf:ice_dragonsteel_staff.
// - The four staff recipes are removed so a staff cannot be crafted ahead of
//   its chapter. The Lightning Rod has no recipe in the jar.
// - egsf:ch4_staves lets the Ch5 quest take any one of the three Ch4 staves
//   back (functions/forge/ch5_corona_judgment.mcfunction).
// Sources: data/irons_spellbooks/recipes/{graybeard_staff,artificer_cane,
// ice_staff,pyrium_staff}.json (minecraft:crafting_shaped/shapeless) in the
// same jar. ServerEvents.tags and event.add as in eg_invasion_compat.js.
// Expect 7 removals from this script in latest.log.

const LOCKED_INK_RECIPES = [
  'irons_spellbooks:alchemist_cauldron/brew_rare_ink',
  'irons_spellbooks:alchemist_cauldron/brew_epic_ink',
  'irons_spellbooks:alchemist_cauldron/brew_legendary_ink'
]

const LOCKED_STAFF_RECIPES = [
  'irons_spellbooks:graybeard_staff',
  'irons_spellbooks:artificer_cane',
  'irons_spellbooks:ice_staff',
  'irons_spellbooks:pyrium_staff'
]

const CH4_STAVES = [
  'irons_spellbooks:pyrium_staff',
  'irons_spellbooks:ice_staff',
  'irons_spellbooks:lightning_rod'
]

ServerEvents.recipes(event => {
  LOCKED_INK_RECIPES.forEach(id => event.remove({ id: id }))
  LOCKED_STAFF_RECIPES.forEach(id => event.remove({ id: id }))
})

ServerEvents.tags('item', event => {
  event.add('egsf:ch4_staves', CH4_STAVES)
})
