// Expedition Guild: Create supply-line recipes
//
// The guild's Create workshop feeds the three classes. Chapter 2 builds the
// first supply line out of andesite-tier machines (no brass, so nothing here
// needs the Nether or a Blaze Burner). Chapter 4 will add the ammo line.
//
// Arcanist ink: Iron's Spells has no way to make ink from scratch. Ink only
// comes from loot or from dissolving scrolls in the Alchemist Cauldron
// (AlchemistCauldronTile#getInkFromScroll), and uncommon ink is brewed from
// common ink plus copper (alchemist_cauldron/brew_uncommon_ink). This mixer
// recipe gives Arcanists a renewable source of common ink. Rare and higher
// stay locked by eg_iss_gates.js.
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

ServerEvents.recipes(event => {
  addCommonInkMixing(event)
})

function addCommonInkMixing(event) {
  event.custom({
    type: 'create:mixing',
    // Cheap on purpose: ink is not the Arcanist bottleneck. Scrolls also need
    // a school focus, and rare+ ink stays locked by eg_iss_gates.js.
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
