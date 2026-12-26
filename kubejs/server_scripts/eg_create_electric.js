// Expedition Guild: electric motor and alternator at a crafting table
//
// Create Crafts & Additions makes both in 12 Mechanical Crafters laid out in a
// fixed shape. That is a lot to build for one machine, and in multiplayer
// everyone skipped them (Project Maintainer, 2026-12-26). Same parts here,
// without the iron rod and one of the plates, so nine slots are enough. The copper
// spools still need a Rolling Mill.
//
// How much they use and make (fe_at_max_rpm in createaddition-common.toml) is
// left alone on purpose: the motor and the alternator share that number, and
// Chapter 7 needs the alternator (docs/design/12_EGSF_Chapter_Content.md §3).
//
// Sources: data/createaddition/recipes/mechanical_crafting/electric_motor.json
// and alternator.json in createaddition-1.20.1-1.3.3.jar;
// minecraft:crafting_shaped through event.custom as in eg_guild_repair.js.
const CE_MACHINES = [
  ['electric_motor', 'forge:plates/brass'],
  ['alternator', 'forge:plates/iron']
]

ServerEvents.recipes(event => {
  CE_MACHINES.forEach(entry => ceTableRecipe(event, entry[0], entry[1]))
})

function ceTableRecipe(event, name, plates) {
  event.remove({ id: 'createaddition:mechanical_crafting/' + name })
  event.custom({
    type: 'minecraft:crafting_shaped',
    pattern: ['PAP', 'SCS', 'PPP'],
    key: {
      P: { tag: plates },
      A: { item: 'create:andesite_alloy' },
      S: { item: 'createaddition:copper_spool' },
      C: { item: 'createaddition:capacitor' }
    },
    result: { item: 'createaddition:' + name }
  }).id('egsf:electric/' + name)
}
