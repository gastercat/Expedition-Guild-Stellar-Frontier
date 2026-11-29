// Expedition Guild: Invasion-Mod (Fork) compatibility for 1.20.1 Forge
//
// invmod:solid_construction_materials and stone_construction_bonus_materials
// reference the common tags #c:stones and #c:cobblestones, which 1.20.1 Forge
// does not define (Forge uses forge:stone and forge:cobblestone). A tag with a
// missing reference fails to load as a whole, so stone, cobblestone and stone
// bricks were not treated as solid construction materials by the invaders.
// Defining the two c: tags lets the invmod tags load again.
//
// Sources: data/invmod/tags/blocks/*.json in invasion-4.6.0-1.20.1forge-neoforge.jar;
// ServerEvents.tags and event.add from kubejs-forge-2001.6.5 (TagEventJS).
// First use in this repo: confirm that latest.log no longer shows
// "Couldn't load tag invmod:solid_construction_materials".

ServerEvents.tags('block', event => {
  event.add('c:stones', '#forge:stone')
  event.add('c:cobblestones', '#forge:cobblestone')
})
