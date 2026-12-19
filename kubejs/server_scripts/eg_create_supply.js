// Expedition Guild: Create supply-line recipes
//
// The guild's Create workshop feeds the three classes. Chapter 2 builds the
// first supply line out of andesite-tier machines (no brass, so nothing here
// needs the Nether or a Blaze Burner). Chapter 4 adds the ammo line and the
// heated gunpowder mix below.
//
// Arcanist ink: Iron's Spells has no way to make ink from scratch. Ink only
// comes from loot or from dissolving scrolls in the Alchemist Cauldron
// (AlchemistCauldronTile#getInkFromScroll), and uncommon ink is brewed from
// common ink plus copper (alchemist_cauldron/brew_uncommon_ink). This mixer
// recipe gives Arcanists a renewable source of common ink. Rare and epic ink
// are mixed here too, each with a chapter material (HIGHER_INKS below).
//
// The recipe outputs the bottled item directly, so the supply line only needs
// a Mechanical Mixer and a Basin, not a Spout.
//
// Sources:
// - RecipesEventJS#custom(JsonObject) and RecipeJS#id(ResourceLocation):
//   kubejs-forge-2001.6.5-build.26.jar.
// - create:mixing JSON keys (ingredients with item / tag / fluid + amount,
//   results with item + count, optional heatRequirement):
//   data/create/recipes/mixing/dough_by_mixing.json and tea.json in
//   create-1.20.1-6.0.8.jar.
// First use of event.custom in this repo: confirm in latest.log that KubeJS
// reports "Added 1 recipes" with 0 failed, and that JEI shows the recipe under
// the Mechanical Mixer.

// Gunner ammo (Chapter 4): Create: TaCZ Automation presses brass nuggets into
// casings and turns 6 casings + 1 tiny gunpowder pile into 6 rounds. The
// emxarms recipes make ammo for a gun pack this pack does not have, and they
// have no load condition, so they would show up in JEI as tacz:ammo with an
// AmmoId nobody defines. They are removed here, ammo and casings.
//
// Not removed, because they carry a forge:mod_loaded condition and never load
// without their mod: fibers (ray_gun_ammo) and lradd (arrow, flintlock_bullet,
// fusion_cell, nails, two_mmec). The lradd ones switch on by themselves once
// LesRaisins Tactical Equipment is added with the CIBR gun pack.
// pile_to_pinch and pinch_to_pile_recipe use a Create Big Cannons item; until
// CBC is added they are parse warnings in the log, as is the mod's own broken
// large_gunpowder_recipe_2 (invalid JSON). All three are harmless.
//
// Source: recipe ids are the file paths under data/createtaczauto/recipes/ in
// createtaczauto-1.4.8-forge-1.20.1.jar. Removal by id is verified in
// docs/collaboration/VERIFIED_FORMATS.md.
const UNUSED_AMMO_RECIPES = [
  'createtaczauto:bullet_1045x_103_recipe',
  'createtaczauto:bullet_339x_57fmj_recipe',
  'createtaczauto:bullet_339x_57x_recipe',
  'createtaczauto:bullet_410x_57_ap_recipe',
  'createtaczauto:bulletx_16he_1_recipe',
  'createtaczauto:bulletx_16he_recipe',
  'createtaczauto:bulletx_16sg_recipe',
  'createtaczauto:casing_1045x_103_recipe',
  'createtaczauto:casing_339x_57fmj_recipe',
  'createtaczauto:casing_339x_57x_recipe',
  'createtaczauto:casing_410x_57_ap_recipe',
  'createtaczauto:casing_x_16he_1_recipe',
  'createtaczauto:casing_x_16sg_recipe',
  'createtaczauto:casingx_16he_recipe'
]

// Gunner gunpowder: TaCZ already has a crafting-table recipe (flint + 2 sugar
// + 3 charcoal -> 3 gunpowder, data/tacz/recipes/gunpowder.json), but it
// cannot feed the Chapter 4 ammo line without someone standing at a table.
// This mixer recipe is the automated version for the Create supply line.
// heatRequirement: omit for none, 'heated' (Blaze Burner) or 'superheated',
// as in data/create/recipes/mixing/brass_ingot.json (create-1.20.1-6.0.8.jar).

ServerEvents.recipes(event => {
  addCommonInkMixing(event)
  addHigherInkMixing(event)
  addGunpowderMixing(event)
  UNUSED_AMMO_RECIPES.forEach(id => event.remove({ id: id }))
})

function addGunpowderMixing(event) {
  event.custom({
    type: 'create:mixing',
    // Heated ties it to the Chapter 4 ammo line (Blaze Burner, Nether first).
    // Better than the table on purpose so the line is worth building:
    // 4 inputs instead of 6, 4 gunpowder instead of 3. minecraft:coals takes
    // coal or charcoal.
    heatRequirement: 'heated',
    ingredients: [
      { item: 'minecraft:flint' },
      { item: 'minecraft:sugar' },
      { tag: 'minecraft:coals' },
      { tag: 'minecraft:coals' }
    ],
    results: [{ item: 'minecraft:gunpowder', count: 4 }]
  }).id('egsf:mixing/gunpowder')
}

function addCommonInkMixing(event) {
  event.custom({
    type: 'create:mixing',
    // Cheap on purpose: ink is not the Arcanist bottleneck. Scrolls also need
    // a school focus, and rare+ ink needs a chapter material (HIGHER_INKS).
    ingredients: [
      { tag: 'forge:dyes/black' },
      { item: 'minecraft:glass_bottle' },
      { item: 'minecraft:lapis_lazuli' },
      { item: 'minecraft:redstone' },
      { item: 'minecraft:redstone' }
    ],
    results: [{ item: 'irons_spellbooks:common_ink', count: 1 }]
  }).id('egsf:mixing/common_ink')
}

// Higher inks, for scroll levels at the Arcane Anvil (Project Maintainer,
// 2026-12-19, docs/design/11_EGSF_Guild_Arsenal.md §1). 4 of the ink below
// plus one metal is the ratio and metal of Iron's own cauldron recipes
// (alchemist_cauldron/brew_rare_ink, brew_epic_ink: 1000 mB + iron / gold
// -> 250 mB), which eg_iss_gates.js removes. The extra material ties each ink
// to its chapter: rift flux (Chapter 4 warrant), dragon bone dust (Chapter
// 5-6). Dragon skeletons also drop bones, so the dust is not a hard gate; the
// level cap in eg_scroll_training.js is. Legendary ink is only sold by the
// 軍需處 for now, until a Chapter 6 material is picked.
// [ink made, ink used, metal tag, chapter material]
const HIGHER_INKS = [
  ['rare_ink', 'uncommon_ink', 'forge:ingots/iron', 'invmod:rift_flux'],
  ['epic_ink', 'rare_ink', 'forge:ingots/gold', 'egsf:dragonbone_dust']
]

function addHigherInkMixing(event) {
  HIGHER_INKS.forEach(entry => {
    const base = { item: 'irons_spellbooks:' + entry[1] }
    event.custom({
      type: 'create:mixing',
      ingredients: [base, base, base, base, { tag: entry[2] }, { item: entry[3] }],
      results: [{ item: 'irons_spellbooks:' + entry[0], count: 1 }]
    }).id('egsf:mixing/' + entry[0])
  })
}
