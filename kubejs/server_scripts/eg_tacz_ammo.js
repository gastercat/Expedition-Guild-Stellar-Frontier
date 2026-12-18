// Expedition Guild: where Gunner ammo comes from
//
// Decided with the Project Maintainer on 2026-12-17/18 (docs/design/
// 11_EGSF_Guild_Arsenal.md §11, 子彈):
// - The Ammo Workbench is gone. Its recipe is removed, and so is every ammo
//   recipe it used to show, so a workbench already placed in an old world is
//   only decoration now.
// - The Chapter 1-3 calibers (9mm, .45 ACP, 12 gauge) are hand-loaded at a
//   crafting table. On purpose they cost more per round than the Create line,
//   so the Chapter 4 ammo line is worth building.
// - From the M16A4 (5.56, Chapter 4) on, rounds come from the Create line
//   (Create: TaCZ Automation, casings + tiny gunpowder piles; see
//   eg_create_supply.js). The 軍需處 sells a small, pricey fallback.
// - Two calibers have no casing in Create: TaCZ Automation: the 叛焰 twins'
//   daffas_arsenal:acp45 and the AK-12's tacz:545x39. The guild "conversion"
//   recipes below put them on the ammo line, one extra ingredient each so they
//   don't clash with the plain .45 / 5.56 recipes.
//
// Every gun a player can get (quests, the 失竊軍械 boxes, the guild's own
// guns) uses one of: 9mm, .45 ACP, 12g, 5.56, 5.7x28, 5.45x39, 7.62x39, .308,
// .30-06, 7.62x54, .338, .50 BMG, daffas_arsenal:acp45. Checked against
// createtaczauto-1.4.8's bullet_*_recipe list on 2026-12-18.
//
// Sources:
// - Recipe IDs: a local-server probe on 2026-12-18 listed every
//   tacz:gun_smith_table_crafting recipe with forEachRecipe. The gun packs'
//   ammo recipes are <namespace>:ammo/<caliber> (tacz:ammo/9mm,
//   daffas_arsenal:ammo/acp45, ...), and event.remove({ id }) removes them.
//   tacz:ammo_workbench is data/tacz/recipes/ammo_workbench.json in
//   tacz-forge-1.20.1-1.2.0-hotfix.jar.
// - The shapeless JSON with an NBT result is copied from
//   data/createtaczauto/recipes/bullet_9mm_recipe.json in
//   createtaczauto-1.4.8-forge-1.20.1.jar; event.custom(...).id(...) as in
//   eg_create_supply.js. An ingredient written as a JSON array means "any of
//   these" (vanilla Ingredient.fromJson).
// - Ammo stack sizes (a result must not go over them): 9mm and .45 ACP 60,
//   12g 36 (assets/tacz/custom/tacz_default_gun/data/tacz/index/ammo/*.json).

const TINY_GUNPOWDER = { item: 'createtaczauto:tiny_gunpowder_pile' }

// Hand-loaded rounds for the Chapter 1-3 guns.
// [recipe name, AmmoId, rounds out, ingredients]
// The Project Maintainer chose the old Ammo Workbench ratios (2026-12-18),
// scaled down to fit a crafting grid:
// - 9mm: 10 copper + 2 gunpowder -> 50, so 5 + 1 -> 25.
// - .45 ACP: 10 copper + 2 gunpowder -> 30, so 5 + 1 -> 15, plus 1 iron
//   nugget for the heavier bullet: without it the .45 recipe has exactly the
//   9mm ingredients and shadows it (Project Maintainer smoke test, 2026-12-19).
// - 12g: 15 copper + 6 gunpowder + 18 iron nuggets -> 18 is 13 items even at
//   a third, so the nuggets become 1 iron ingot (9 nuggets instead of 6):
//   5 + 2 + 1 ingot -> 6. A touch more iron than before, never cheaper.
// For comparison, per copper ingot: 5 rounds of 9mm here, about 18 on the
// Create line (1 copper + 1 zinc -> 2 brass -> 18 casings; 1 gunpowder covers
// 54 rounds).
const COPPER = { tag: 'forge:ingots/copper' }
const GUNPOWDER = { tag: 'forge:gunpowder' }
const HAND_LOADED = [
  ['9mm', 'tacz:9mm', 25, [COPPER, COPPER, COPPER, COPPER, COPPER, GUNPOWDER]],
  ['45acp', 'tacz:45acp', 15, [COPPER, COPPER, COPPER, COPPER, COPPER, GUNPOWDER, { tag: 'forge:nuggets/iron' }]],
  ['12g', 'tacz:12g', 6, [COPPER, COPPER, COPPER, COPPER, COPPER, GUNPOWDER, GUNPOWDER, { tag: 'forge:ingots/iron' }]]
]

ServerEvents.recipes(event => {
  removeAmmoWorkbench(event)
  HAND_LOADED.forEach(entry => addRounds(event, 'hand_loaded/' + entry[0], entry[1], entry[2], entry[3]))
  addConversionRounds(event)
})

function removeAmmoWorkbench(event) {
  const ammoRecipes = []
  event.forEachRecipe({ type: 'tacz:gun_smith_table_crafting' }, recipe => {
    const id = String(recipe.getId())
    if (id.indexOf(':ammo/') >= 0) ammoRecipes.push(id)
  })
  ammoRecipes.forEach(id => event.remove({ id: id }))
  event.remove({ id: 'tacz:ammo_workbench' })
  console.info('[EGSF] Removed the Ammo Workbench and its ' + ammoRecipes.length + ' ammo recipes')
}

function addRounds(event, name, ammoId, count, ingredients) {
  event.custom({
    type: 'minecraft:crafting_shapeless',
    ingredients: ingredients,
    result: { item: 'tacz:ammo', count: count, nbt: '{AmmoId:"' + ammoId + '"}' }
  }).id('egsf:ammo/' + name)
}

function addConversionRounds(event) {
  const sixOf = item => [item, item, item, item, item, item]
  // 叛焰's .45: the plain .45 ACP casing, primed with soul sand (or soul soil).
  addRounds(event, 'conversion/daffas_acp45', 'daffas_arsenal:acp45', 6,
    sixOf({ item: 'createtaczauto:casing_45acp' }).concat([TINY_GUNPOWDER, [{ item: 'minecraft:soul_sand' }, { item: 'minecraft:soul_soil' }]]))
  // 5.45x39: a 5.56 casing necked down around a steel core (an iron nugget).
  addRounds(event, 'conversion/545x39', 'tacz:545x39', 6,
    sixOf({ item: 'createtaczauto:casing_556x_45mm' }).concat([TINY_GUNPOWDER, { tag: 'forge:nuggets/iron' }]))
}
