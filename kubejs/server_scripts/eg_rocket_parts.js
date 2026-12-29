// Expedition Guild: building the Chapter 7 rocket
//
// docs/design/12_EGSF_Chapter_Content.md §3 "發射場" (steps agreed with the Project
// Maintainer, 2026-12-29). Items: startup_scripts/eg_rocket_parts.js. Only machines from
// earlier chapters: Deployer and Mechanical Press on a belt. A rocket seats one, so
// everybody in the team needs a set; keep the amounts small. They are put together at the
// launch console (eg_rocket_stand.js), so Ad Astra's recipe for the rocket is only removed.
//
// Create picks a sequenced recipe by the item on the belt and the first step only
// (eg_tacz_mags.js). Iron sheets already start the dragonsteel blanks (a dragon scale
// first), so the first deployed item has to differ in every recipe that starts from one.
//
// Sources: sequenced_assembly as in eg_dragonsteel.js; create:pressing from
// recipes/pressing/iron_ingot.json in create-1.20.1-6.0.8.jar.

const RP_PRESS = 'press'
// part: [what goes on the belt, loops, steps]
const RP_LINES = {
  rocket_engine: [{ tag: 'forge:plates/iron' }, 1, [
    { item: 'create:empty_blaze_burner' }, { tag: 'forge:plates/copper' }, { item: 'cataclysm:lava_power_cell' }, RP_PRESS
  ]],
  rocket_hull: [{ tag: 'forge:plates/iron' }, 2, [
    { item: 'create:andesite_alloy' }, { tag: 'forge:plates/brass' }, RP_PRESS
  ]],
  propellant_bay: [{ item: 'create:fluid_tank' }, 1, [
    { item: 'create:fluid_pipe' }, { item: 'create:mechanical_pump' }, { tag: 'forge:plates/iron' }
  ]]
}

ServerEvents.recipes(event => {
  Object.keys(RP_LINES).forEach(id => rpLine(event, id, RP_LINES[id]))

  event.remove({ id: 'ad_astra:nasa_workbench/tier_1_rocket_from_nasa_workbench' })

  // Steel sheets without Ad Astra's Compressor. The steel itself still needs its
  // Etrionic Blast Furnace.
  event.custom({
    type: 'create:pressing',
    ingredients: [{ tag: 'forge:ingots/steel' }],
    results: [{ item: 'ad_astra:steel_plate' }]
  }).id('egsf:rocket_parts/steel_plate')
})

function rpLine(event, id, line) {
  const part = { item: 'egsf:incomplete_' + id }
  event.custom({
    type: 'create:sequenced_assembly',
    ingredient: line[0],
    loops: line[1],
    results: [{ item: 'egsf:' + id }],
    sequence: line[2].map(step => step === RP_PRESS
      ? { type: 'create:pressing', ingredients: [part], results: [part] }
      : { type: 'create:deploying', ingredients: [part, step], results: [part] }),
    transitionalItem: part
  }).id('egsf:rocket_parts/' + id)
}
