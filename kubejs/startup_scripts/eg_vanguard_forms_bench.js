// Expedition Guild: the transform bench and what a weapon carries
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵.
// Players cannot get the weapon yet: its quests come later.
// A weapon carries four of its set's forms, in the order the player
// put them (Project Maintainer, 2026-12-19). The choice is made at this block
// (server_scripts/eg_vanguard_forms_bench.js) and not in the field, so it is a
// decision before the fight. It is text on the weapon, EgForms:"0,1,2,3", the
// forms' numbers in EG_FORM_SETS: the client gets it with the item, for the
// wheel.
//
// Model and textures: scripts/art/build_transform_bench.py. Block builder:
// eg_guild_repair_items.js.

const VL_SLOTS = 4

// The numbers in the text that the holder has learned, then the others they know
// until four places are full: up to the fourth form nobody needs the bench.
// known: their numbers, every form if it is left out. Who knows nothing can hold
// the greatsword (eg_vanguard_forms_growth.js).
global.EG_FORM_LOADOUT = (text, count, known) => {
  const all = []
  for (let i = 0; i < count; i++) all.push(i)
  const mine = known ? known : all
  if (mine.length === 0) return [1]
  const list = []
  String(text).split(',').map(part => parseInt(part, 10)).concat(mine).forEach(n => {
    if (list.length < VL_SLOTS && mine.indexOf(n) >= 0 && list.indexOf(n) < 0) list.push(n)
  })
  return list
}

StartupEvents.registry('block', event => {
  event.create('egsf:transform_bench')
    .soundType('metal')
    .hardness(3.5)
    .resistance(6)
    .requiresTool(true)
    .tagBlock('minecraft:mineable/pickaxe')
    .model('egsf:block/transform_bench_model')
    .textureAll('egsf:block/transform_bench')
    .renderType('cutout')
    .box(0, 0, 0, 16, 12, 16)
    .notSolid()
    .lightLevel(0.5)
})
