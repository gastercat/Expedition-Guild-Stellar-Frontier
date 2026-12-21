// Expedition Guild: extended mags and special ammo
//
// Decided with the Project Maintainer on 2026-12-18 (docs/design/
// 11_EGSF_Guild_Arsenal.md §11, 擴容彈匣):
// - The Attachment Workbench no longer makes extended mags or special ammo.
//   Since 2026-12-19 the workbench and all its recipes are removed in
//   eg_tacz_attachments.js.
//   Level-1 mags are sold by the 軍需處 from Chapter 4 (scripts/
//   build_contracts.py); levels 2 and 3 are Create Sequenced Assembly
//   upgrades: the previous level goes on the belt, deployers add materials,
//   a press finishes it, and 2 -> 3 takes a precision mechanism.
// - Special ammo (hollow point, FMJ, incendiary, slug, HE) shares the mag
//   slot, and four of them carry extended_mag_level 3 in their TaCZ data, so
//   they came with level-3 capacity. They are assembled on a level-3 mag the
//   same way, so a Gunner first climbs the mag ladder, then picks a speciality.
//   HE (extended_mag_level 1) trades capacity for the blast and needs fire
//   dragon blood, which only the Chapter 5 fire dragon gateway gives (dragon
//   bones are not a gate: dragon skeletons spawn in the world).
// - Overpressure shells only fit the short double-barrel (db_short), which no
//   quest hands out, so the recipe is just removed. Add it back when a guild
//   shotgun can take it.
//
// Sources:
// - The workbench recipes these replace are removed in eg_tacz_attachments.js.
// - Attachment stacks are tacz:attachment with an AttachmentId tag
//   (com.tacz.guns.api.item.nbt.AttachmentItemDataAccessor.ATTACHMENT_ID_TAG
//   in tacz-forge-1.20.1-1.2.0-hotfix.jar).
// - Ingredient { type: 'forge:partial_nbt', item, nbt } is Forge's
//   PartialNBTIngredient (registered as "partial_nbt" in ForgeMod; JSON keys
//   item / items / nbt from PartialNBTIngredient$Serializer in
//   forge-1.20.1-47.4.10-universal.jar). Partial, so a mag that picked up
//   extra tags still matches. First use in this repo; a local probe on
//   2026-12-18 confirmed Create's sequenced assembly keeps it (a level-1 mag
//   matches the 1 -> 2 recipe, a level-2 mag does not).
// - create:sequenced_assembly / deploying / pressing keys: as in
//   eg_dragonsteel.js (sequenced_assembly/precision_mechanism.json in
//   create-1.20.1-6.0.8.jar). The transitional item egsf:incomplete_extended_mag
//   is registered in startup_scripts/eg_tacz_mag_items.js; it is its own item
//   so a half-built mag taken off the belt is not a free attachment.
// - Which guns take which ammo: tacz_tags/attachments/allow_attachments/*.json
//   and ammo_mod*.json in the default gun pack. Glock / MP5 / M1911 / M16A4 /
//   SKS: FMJ, HP, incendiary. M870: plus slug and HE. SVD / SCAR: plus HE.

const MAG_FAMILIES = ['extended_mag', 'light_extended_mag', 'shotgun_extended_mag', 'sniper_extended_mag']

const mag = (family, level) => ({ type: 'forge:partial_nbt', item: 'tacz:attachment', nbt: '{AttachmentId:"tacz:' + family + '_' + level + '"}' })
const anyMag3 = MAG_FAMILIES.map(family => mag(family, 3))
const it = id => ({ item: id })
const tg = tag => ({ tag: tag })
const MAG_PART = it('egsf:incomplete_extended_mag')

const IRON = tg('forge:ingots/iron')
const GOLD = tg('forge:ingots/gold')
const LAPIS = tg('forge:gems/lapis')
const IRON_BLOCK = tg('forge:storage_blocks/iron')
const LAPIS_BLOCK = tg('forge:storage_blocks/lapis')
const QUARTZ_BLOCK = it('minecraft:quartz_block')
const DIAMOND = tg('forge:gems/diamond')
const PRECISION = it('create:precision_mechanism')
const CRYING_OBSIDIAN = it('minecraft:crying_obsidian')

// Each upgrade: [attachment made, what goes on the belt, loops, deployed in order].
// A press step ends every loop. Amounts are roughly the old Attachment
// Workbench difference between the two levels; 2 -> 3 runs once and adds a
// precision mechanism, so it is never cheaper than before.
const MAG_UPGRADES = [
  // 1 -> 2
  ['extended_mag_2', mag('extended_mag', 1), 4, [IRON, GOLD, LAPIS]],
  ['light_extended_mag_2', mag('light_extended_mag', 1), 4, [IRON, LAPIS]],
  ['shotgun_extended_mag_2', mag('shotgun_extended_mag', 1), 2, [IRON, IRON, IRON, GOLD]],
  ['sniper_extended_mag_2', mag('sniper_extended_mag', 1), 6, [IRON, GOLD, LAPIS]],
  // 2 -> 3
  ['extended_mag_3', mag('extended_mag', 2), 1, [PRECISION, IRON_BLOCK, GOLD, DIAMOND, DIAMOND, DIAMOND]],
  ['light_extended_mag_3', mag('light_extended_mag', 2), 1, [PRECISION, IRON, IRON, IRON, IRON, QUARTZ_BLOCK]],
  ['shotgun_extended_mag_3', mag('shotgun_extended_mag', 2), 1, [PRECISION, IRON_BLOCK, GOLD, GOLD, GOLD, LAPIS_BLOCK]],
  ['sniper_extended_mag_3', mag('sniper_extended_mag', 2), 1, [PRECISION, IRON_BLOCK, QUARTZ_BLOCK, QUARTZ_BLOCK, DIAMOND, DIAMOND, DIAMOND]],
  // Special ammo, on a level-3 mag. A JSON array means "any of these".
  // The first deployed item must differ between recipes on the same belt input:
  // Create picks the recipe by the input and that first step only, so when they
  // all began with crying obsidian every mag came out as the first recipe
  // (Project Maintainer, multiplayer test, 2026-12-21). The rest follows the
  // recipe the half-built mag already belongs to.
  ['ammo_mod_hp', anyMag3, 2, [GOLD, CRYING_OBSIDIAN, GOLD]],
  ['ammo_mod_fmj', anyMag3, 2, [DIAMOND, CRYING_OBSIDIAN]],
  ['ammo_mod_i', anyMag3, 2, [tg('forge:rods/blaze'), CRYING_OBSIDIAN, it('minecraft:fire_charge')]],
  ['ammo_mod_slug', mag('shotgun_extended_mag', 3), 1, [it('minecraft:copper_block'), CRYING_OBSIDIAN, CRYING_OBSIDIAN]],
  ['ammo_mod_he', anyMag3, 1, [it('iceandfire:fire_dragon_blood'), CRYING_OBSIDIAN, CRYING_OBSIDIAN, tg('forge:gunpowder')]]
]

// The bolt cases of 變形神兵 · 落日 (docs/design/11 §2, 2026-12-20): the case the
// 軍需處 sells goes on the belt. 3 -> 5 pinning bolts, 8 -> 12 bursting ones.
// The lava power cells come from the Chapter 6 Netherite Monstrosity.
const LAVA_CELL = it('cataclysm:lava_power_cell')
const CASE_UPGRADES = ['pin_bolt_case', 'large_bolt_case']

ServerEvents.recipes(event => {
  MAG_UPGRADES.forEach(entry => addMagAssembly(event, 'tacz:' + entry[0], entry[1], entry[2], entry[3]))
  CASE_UPGRADES.forEach(name => {
    addMagAssembly(event, 'egsf:' + name + '_2', { type: 'forge:partial_nbt', item: 'tacz:attachment', nbt: '{AttachmentId:"egsf:' + name + '"}' }, 1, [PRECISION, LAVA_CELL, LAVA_CELL])
  })
})

function addMagAssembly(event, attachment, input, loops, deployed) {
  const sequence = deployed.map(material => ({ type: 'create:deploying', ingredients: [MAG_PART, material], results: [MAG_PART] }))
  sequence.push({ type: 'create:pressing', ingredients: [MAG_PART], results: [MAG_PART] })
  event.custom({
    type: 'create:sequenced_assembly',
    ingredient: input,
    loops: loops,
    results: [{ item: 'tacz:attachment', nbt: '{AttachmentId:"' + attachment + '"}' }],
    sequence: sequence,
    transitionalItem: MAG_PART
  }).id('egsf:attachments/' + attachment.split(':')[1])
}
