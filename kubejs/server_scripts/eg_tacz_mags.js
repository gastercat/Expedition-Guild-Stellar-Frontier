// Expedition Guild: extended mags and special ammo
//
// Decided with the Project Maintainer on 2026-12-18 (docs/design/
// 11_EGSF_Guild_Arsenal.md §11, 擴容彈匣):
// - The Attachment Workbench no longer makes extended mags or special ammo.
//   Level-1 mags are sold by the 軍需處 from Chapter 4 (scripts/
//   build_contracts.py); levels 2 and 3 are upgrades at a crafting table:
//   the previous level plus materials, and 2 -> 3 takes a Create precision
//   mechanism.
// - Special ammo (hollow point, FMJ, incendiary, slug, HE) shares the mag
//   slot, and four of them carry extended_mag_level 3 in their TaCZ data, so
//   they came with level-3 capacity. They are made from a level-3 mag here,
//   so a Gunner first climbs the mag ladder, then picks a speciality.
//   HE (extended_mag_level 1) trades capacity for the blast and needs fire
//   dragon blood, which only the Chapter 5 fire dragon gateway gives (dragon
//   bones are not a gate: dragon skeletons spawn in the world).
// - Overpressure shells only fit the short double-barrel (db_short), which no
//   quest hands out, so the recipe is just removed. Add it back when a guild
//   shotgun can take it.
//
// Sources:
// - Recipe IDs: tacz:attachments/<attachment> (a local-server probe on
//   2026-12-18 listed every tacz:gun_smith_table_crafting recipe). Removal
//   copies removeAmmoWorkbench in eg_tacz_ammo.js and matches every namespace.
// - Attachment stacks are tacz:attachment with an AttachmentId tag
//   (com.tacz.guns.api.item.nbt.AttachmentItemDataAccessor.ATTACHMENT_ID_TAG
//   in tacz-forge-1.20.1-1.2.0-hotfix.jar).
// - Ingredient { type: 'forge:partial_nbt', item, nbt } is Forge's
//   PartialNBTIngredient (registered as "partial_nbt" in ForgeMod; JSON keys
//   item / items / nbt from PartialNBTIngredient$Serializer in
//   forge-1.20.1-47.4.10-universal.jar). Partial, so a mag that picked up
//   extra tags still matches. First use in this repo.
// - Which guns take which ammo: tacz_tags/attachments/allow_attachments/*.json
//   and ammo_mod*.json in the default gun pack. Glock / MP5 / M1911 / M16A4 /
//   SKS: FMJ, HP, incendiary. M870: plus slug and HE. SVD / SCAR: plus HE.

const MAG_FAMILIES = ['extended_mag', 'light_extended_mag', 'shotgun_extended_mag', 'sniper_extended_mag']

const mag = (family, level) => ({ type: 'forge:partial_nbt', item: 'tacz:attachment', nbt: '{AttachmentId:"tacz:' + family + '_' + level + '"}' })
const anyMag3 = MAG_FAMILIES.map(family => mag(family, 3))
const it = id => ({ item: id })
const tg = tag => ({ tag: tag })
const times = (ingredient, n) => {
  const out = []
  for (let i = 0; i < n; i++) out.push(ingredient)
  return out
}

const IRON = tg('forge:ingots/iron')
const GOLD = tg('forge:ingots/gold')
const IRON_BLOCK = tg('forge:storage_blocks/iron')
const LAPIS_BLOCK = tg('forge:storage_blocks/lapis')
const QUARTZ = tg('forge:gems/quartz')
const QUARTZ_BLOCK = it('minecraft:quartz_block')
const DIAMOND = tg('forge:gems/diamond')
const PRECISION = it('create:precision_mechanism')
const CRYING_OBSIDIAN = it('minecraft:crying_obsidian')

// [family, materials for 1 -> 2, materials for 2 -> 3]
// Roughly the old Attachment Workbench difference between the two levels,
// squeezed into a 3x3 grid with storage blocks. 2 -> 3 adds a precision
// mechanism on top, so it is never cheaper than before.
const MAG_UPGRADES = [
  ['extended_mag',
    times(IRON, 2).concat(times(GOLD, 4), [LAPIS_BLOCK]),
    [PRECISION, IRON_BLOCK].concat(times(GOLD, 2), times(DIAMOND, 3))],
  ['light_extended_mag',
    times(IRON, 4).concat([LAPIS_BLOCK]),
    [PRECISION].concat(times(IRON, 3), times(QUARTZ, 4))],
  ['shotgun_extended_mag',
    times(IRON, 6).concat(times(GOLD, 2)),
    [PRECISION, IRON_BLOCK, LAPIS_BLOCK].concat(times(GOLD, 3))],
  ['sniper_extended_mag',
    [IRON_BLOCK, LAPIS_BLOCK].concat(times(GOLD, 6)),
    [PRECISION, IRON_BLOCK].concat(times(GOLD, 2), times(QUARTZ_BLOCK, 2), times(DIAMOND, 2))]
]

// [ammo mod, mags it is made from, materials]
const AMMO_MODS = [
  ['ammo_mod_hp', anyMag3, times(CRYING_OBSIDIAN, 2).concat(times(GOLD, 4))],
  ['ammo_mod_fmj', anyMag3, times(CRYING_OBSIDIAN, 2).concat(times(DIAMOND, 2))],
  ['ammo_mod_i', anyMag3, times(CRYING_OBSIDIAN, 2).concat([it('minecraft:fire_charge')], times(tg('forge:rods/blaze'), 2))],
  ['ammo_mod_slug', [mag('shotgun_extended_mag', 3)], times(CRYING_OBSIDIAN, 2).concat([it('minecraft:copper_block')])],
  ['ammo_mod_he', anyMag3, times(CRYING_OBSIDIAN, 2).concat([it('iceandfire:fire_dragon_blood')])]
]

ServerEvents.recipes(event => {
  removeWorkbenchMags(event)
  MAG_UPGRADES.forEach(entry => {
    addAttachment(event, entry[0] + '_2', [mag(entry[0], 1)].concat(entry[1]))
    addAttachment(event, entry[0] + '_3', [mag(entry[0], 2)].concat(entry[2]))
  })
  AMMO_MODS.forEach(entry => addAttachment(event, entry[0], [entry[1]].concat(entry[2])))
})

function removeWorkbenchMags(event) {
  const ids = []
  event.forEachRecipe({ type: 'tacz:gun_smith_table_crafting' }, recipe => {
    const id = String(recipe.getId())
    if (id.indexOf('extended_mag_') >= 0 || id.indexOf('ammo_mod_') >= 0) ids.push(id)
  })
  ids.forEach(id => event.remove({ id: id }))
  console.info('[EGSF] Removed ' + ids.length + ' extended mag and special ammo recipes from the Attachment Workbench: ' + ids.join(', '))
}

// A single ingredient written as a JSON array means "any of these", so the
// ammo mods take a level-3 mag of any family.
function addAttachment(event, attachment, ingredients) {
  event.custom({
    type: 'minecraft:crafting_shapeless',
    ingredients: ingredients,
    result: { item: 'tacz:attachment', count: 1, nbt: '{AttachmentId:"tacz:' + attachment + '"}' }
  }).id('egsf:attachments/' + attachment)
}
