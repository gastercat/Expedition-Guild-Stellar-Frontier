// Expedition Guild: PROBE, the transform bench and what a weapon carries
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵. Test branch only, not to
// be merged. A weapon carries four of its set's forms, in the order the player
// put them (Project Maintainer, 2026-12-19). The choice is made at this block
// (server_scripts/eg_vanguard_forms_bench.js) and not in the field, so it is a
// decision before the fight. It is text on the weapon, EgForms:"0,1,2,3", the
// forms' numbers in EG_FORM_SETS: the client gets it with the item, for the
// wheel.
//
// Model and textures: scripts/art/build_transform_bench.py. Block builder:
// eg_guild_repair_items.js.

const VL_SLOTS = 4

// The numbers in the text, or the first four forms if it is missing or wrong.
global.EG_FORM_LOADOUT = (text, count) => {
  const size = Math.min(VL_SLOTS, count)
  const list = String(text).split(',').map(part => parseInt(part, 10))
  const good = list.length === size && list.every((n, i) => n >= 0 && n < count && list.indexOf(n) === i)
  if (good) return list
  const first = []
  for (let i = 0; i < size; i++) first.push(i)
  return first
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
