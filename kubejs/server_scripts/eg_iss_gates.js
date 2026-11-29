// Expedition Guild: Iron's Spells progression gates
//
// Iron's Spells inscribes spells onto scrolls and spell books with ink. Ink
// rarity caps spell rarity: common and uncommon ink are fine for the early
// chapters, but rare, epic and legendary ink unlock spells that would skip the
// Boss Gate progression.
//
// For now the Alchemist Cauldron cannot brew rare ink. Epic ink is brewed from
// rare ink and legendary ink from epic ink, so removing all three brew recipes
// stops the chain. Later chapters will hand the higher inks out as quest
// rewards. Scrolls found in vanilla chests are left at the mod's defaults.
//
// Sources: recipe ids are the file paths in irons_spellbooks-1.20.1-3.16.4.jar,
// data/irons_spellbooks/recipes/alchemist_cauldron/brew_<rarity>_ink.json
// (type irons_spellbooks:alchemist_cauldron_brew). Removal by id is verified in
// docs/collaboration/VERIFIED_FORMATS.md. First use on this recipe type:
// confirm in latest.log that KubeJS reports "removed 3 recipes" or more.

const LOCKED_INK_RECIPES = [
  'irons_spellbooks:alchemist_cauldron/brew_rare_ink',
  'irons_spellbooks:alchemist_cauldron/brew_epic_ink',
  'irons_spellbooks:alchemist_cauldron/brew_legendary_ink'
]

ServerEvents.recipes(event => {
  LOCKED_INK_RECIPES.forEach(id => event.remove({ id: id }))
})
