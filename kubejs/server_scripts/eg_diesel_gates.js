// Expedition Guild: what Create: Diesel Generators is here for
//
// Chapter 7 fuels the rocket with it (pumpjack or plant oil, then distilling or
// mixing; docs/design/12_EGSF_Chapter_Content.md §3 "燃料"). The rest of the mod
// overlaps things the campaign already decided, so those cannot be made:
// - Engines: Earth runs on steam and the moon on electric motors (12 §3 "電力").
// - Chemical sprayer and turret: weapons outside the three classes.
// - Hammer and wire cutters: sheets, rods and wire by hand, without the
//   Mechanical Press and the Rolling Mill the earlier chapters teach.
//
// Sources: data/createdieselgenerators/recipes in
// createdieselgenerators-1.20.1-1.3.12.jar; event.remove({ id }) as in
// eg_create_electric.js.

const DG_MOD = 'createdieselgenerators:'
const DG_REMOVED = [
  'crafting/diesel_engine', 'crafting/large_diesel_engine', 'crafting/huge_diesel_engine',
  'crafting/engine_piston', 'crafting/engine_piston_from_rods', 'crafting/engine_silencer', 'crafting/engine_turbocharger',
  'mechanical_crafting/chemcial_sprayer', 'deploying/chemical_sprayer_lighter',
  'crafting/chemical_turret', 'crafting/chemical_turret_lighter',
  'crafting/hammer', 'crafting/wire_cutters'
]

ServerEvents.recipes(event => {
  DG_REMOVED.forEach(name => event.remove({ id: DG_MOD + name }))
})
