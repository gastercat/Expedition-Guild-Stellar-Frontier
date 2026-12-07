// Expedition Guild: Gateways to Eternity, guild warrant gates only
//
// Gates are handed out by the guild (Ch4 warrant quests), never crafted.
// Gateways to Eternity 4.2.6 ships seven example gates with crafting recipes
// (data/gateways/recipes/**, type gateways:gate_recipe, all under the
// gateways namespace). Players could craft those to farm loot, so every recipe
// from the mod is removed. The example gates themselves stay registered; only
// their recipes go.
//
// Sources: recipe files listed from GatewaysToEternity-1.20.1-4.2.6.jar;
// ServerEvents.recipes and event.remove({ mod }) from kubejs-forge-2001.6.5
// (RecipesEventJS, ID filters by namespace). event.remove({ id }) is used the
// same way in eg_armor_gates.js.

ServerEvents.recipes(event => {
  event.remove({ mod: 'gateways' })
})
