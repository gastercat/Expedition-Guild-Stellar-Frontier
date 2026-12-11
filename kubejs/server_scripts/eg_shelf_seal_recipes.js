// Expedition Guild: Apotheosis shelves past vanilla need a guild shelf seal
//
// Decided with the Project Maintainer on 2026-12-11. The enchanting table's
// ceiling is the highest maxEterna among its shelves
// (data/apotheosis/enchanting_stats/*.json in Apotheosis-1.20.1-7.4.8.jar):
// vanilla bookshelf 15, Hellshelf/Seashelf 22.5 (27 infused), Blazing/Glowing/
// Crystal/Heart 30, Deep/Sculk 35-40, End 45-50. Their materials are open from
// Chapter 1, so every crafted shelf of a tier takes one seal (eg_shelf_seals.js),
// sold at the 軍需處 by chapter. The infused shelves and the Deepshelf are made
// at the enchanting table from a sealed shelf, so they need no seal of their own.
// The other Apotheosis shelves (sight, treasure, filtering, library) need an
// infused or deep shelf, so they are gated through it.
//
// Each recipe keeps Apotheosis' own pattern and the same recipe ID; the seal
// takes an empty slot, or one plain block slot when the grid is full.
// Patterns: read on a local server on 2026-12-11. The JSON recipes by
// forEachRecipe + r.json; the code recipes from the RecipeManager
// (ShapedRecipe#getIngredients, IngredientKJS#getItemIds/toJson).
//
// Recipe IDs: Apotheosis registers half of these in code through Placebo's
// RecipeHelper, after KubeJS' recipe event, so event.remove can't see them.
// Placebo skips a code recipe when a JSON recipe with that ID already exists
// (RecipeHelper$RecipeFactory#lambda$registerAll$1, placebo 8.6.3: "Skipping
// registration for code recipe {} as a json recipe already exists with that
// ID."), so adding ours under the same ID replaces it. The JSON ones are
// removed first, then added again.
// Source: event.custom(...).id(...) as in eg_dragonsteel.js; the ingredient
// JSON (including forge:partial_nbt potions) is what Apotheosis itself uses.

const SEAL_TIDEFIRE = 'egsf:shelf_seal_tidefire'
const SEAL_BLAZECRYSTAL = 'egsf:shelf_seal_blazecrystal'
const SEAL_ABYSS = 'egsf:shelf_seal_abyss'
const SEAL_END = 'egsf:shelf_seal_end'

// [id, pattern, key, json recipe in the Apotheosis jar?]. 'S' is the seal.
const SEALED_SHELVES = [
  ['hellshelf', ['NNN', 'RBP', 'NSN'], {
    N: { item: 'minecraft:nether_bricks' }, R: { item: 'minecraft:blaze_rod' }, B: { tag: 'forge:bookshelves' },
    P: { type: 'forge:partial_nbt', item: 'minecraft:potion', nbt: '{Potion:"minecraft:regeneration"}' },
    S: { item: SEAL_TIDEFIRE } }, false],
  ['seashelf', ['NNN', 'PBF', 'NSN'], {
    N: { item: 'minecraft:prismarine_bricks' }, F: { item: 'minecraft:pufferfish' }, B: { tag: 'forge:bookshelves' },
    P: { type: 'forge:partial_nbt', item: 'minecraft:potion', nbt: '{Potion:"minecraft:water"}' },
    S: { item: SEAL_TIDEFIRE } }, false],
  ['blazing_hellshelf', ['SF ', 'FBF', 'PPP'], {
    F: { item: 'minecraft:fire_charge' }, B: { item: 'apotheosis:infused_hellshelf' }, P: { item: 'minecraft:blaze_powder' },
    S: { item: SEAL_BLAZECRYSTAL } }, false],
  ['glowing_hellshelf', [' G ', ' B ', 'GSG'], {
    G: { item: 'minecraft:glowstone' }, B: { item: 'apotheosis:infused_hellshelf' },
    S: { item: SEAL_BLAZECRYSTAL } }, false],
  ['crystal_seashelf', [' C ', ' B ', 'CSC'], {
    C: { item: 'minecraft:prismarine_crystals' }, B: { item: 'apotheosis:infused_seashelf' },
    S: { item: SEAL_BLAZECRYSTAL } }, false],
  ['heart_seashelf', ['SH ', 'PBP', 'PPP'], {
    H: { item: 'minecraft:heart_of_the_sea' }, B: { item: 'apotheosis:infused_seashelf' }, P: { item: 'minecraft:prismarine_shard' },
    S: { item: SEAL_BLAZECRYSTAL } }, false],
  ['dormant_deepshelf', ['EEE', 'BSB', 'EEE'], {
    E: { tag: 'apotheosis:deepslate' }, B: { item: 'minecraft:book' },
    S: { item: SEAL_ABYSS } }, true],
  ['echoing_deepshelf', ['SE ', ' B ', 'CCC'], {
    E: { item: 'minecraft:echo_shard' }, B: { item: 'apotheosis:deepshelf' }, C: { tag: 'minecraft:candles' },
    S: { item: SEAL_ABYSS } }, true],
  ['soul_touched_deepshelf', ['SE ', ' B ', 'CCC'], {
    E: { item: 'minecraft:soul_lantern' }, B: { item: 'apotheosis:deepshelf' }, C: { item: 'minecraft:sculk' },
    S: { item: SEAL_ABYSS } }, true],
  ['echoing_sculkshelf', ['ST ', 'KBK', 'KCK'], {
    T: { item: 'apotheosis:warden_tendril' }, B: { item: 'apotheosis:echoing_deepshelf' }, K: { item: 'minecraft:sculk' },
    C: { item: 'minecraft:sculk_catalyst' }, S: { item: SEAL_ABYSS } }, true],
  ['soul_touched_sculkshelf', ['ST ', 'KBK', 'KCK'], {
    T: { item: 'apotheosis:warden_tendril' }, B: { item: 'apotheosis:soul_touched_deepshelf' }, K: { item: 'minecraft:sculk' },
    C: { item: 'minecraft:sculk_catalyst' }, S: { item: SEAL_ABYSS } }, true],
  ['endshelf', ['EEE', 'IBP', 'ESE'], {
    E: { item: 'minecraft:end_stone_bricks' }, I: { item: 'apotheosis:infused_breath' }, B: { tag: 'forge:bookshelves' },
    P: { item: 'minecraft:ender_pearl' }, S: { item: SEAL_END } }, true],
  ['pearl_endshelf', ['RSR', 'PBP', 'R R'], {
    R: { item: 'minecraft:end_rod' }, P: { tag: 'forge:ender_pearls' }, B: { item: 'apotheosis:endshelf' },
    S: { item: SEAL_END } }, false],
  ['draconic_endshelf', ['SD ', 'PBP', 'PPP'], {
    D: { item: 'minecraft:dragon_head' }, P: { tag: 'forge:ender_pearls' }, B: { item: 'apotheosis:endshelf' },
    S: { item: SEAL_END } }, false],
]

ServerEvents.recipes(event => {
  SEALED_SHELVES.forEach(entry => addSealedShelf(event, entry))
  console.info('[eg_shelf_seal_recipes] sealed ' + SEALED_SHELVES.length + ' Apotheosis shelf recipes')
})

function addSealedShelf(event, entry) {
  const id = 'apotheosis:' + entry[0]
  if (entry[3]) event.remove({ id: id })
  event.custom({
    type: 'minecraft:crafting_shaped',
    category: 'building',
    pattern: entry[1],
    key: entry[2],
    result: { item: id, count: 1 }
  }).id(id)
}
