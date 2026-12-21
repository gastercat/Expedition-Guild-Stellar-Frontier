// Expedition Guild: guild armor durability by chapter
//
// Project Maintainer, 2026-12-21, after the multiplayer test: armor wore out
// far too fast in long boss fights (Ch3 at least as sturdy as diamond), the
// Ch4-5 Vanguard sets were weaker than the Ch3 one, and the Arcanist's sets
// had 2.5 times the others'. Now every class's set of one chapter has the
// same durability, vanilla style: the slot's base times the chapter's
// multiplier (diamond is 33, netherite 37).
//
// Two halves, because the mods keep the number in different places:
// - Immersive Armors and Iron's Spells: here, the item's maxDamage.
// - LesRaisins (the Gunner sets) and 曜星龍魂 read it from armor_data JSON
//   every time, and ignore maxDamage (probe, 2026-12-21): the same numbers are
//   in kubejs/data/lrarmor/armor_data/*.json and
//   kubejs/data/egsf/armor_data/dragon_soul.json. Change both together.
//
// Sources: ItemEvents.modification / event.modify as in
// eg_class_item_rarity.js; item.maxDamage is ItemKJS#setMaxDamage in
// kubejs-forge-2001.6.5. Probe on the test server, 2026-12-21: Immersive
// Armors, Iron's and vanilla armor took it, LesRaisins did not.

const GAD_SLOT_BASE = { helmet: 11, chestplate: 16, leggings: 15, boots: 13 }
const GAD_CHAPTER_MULTIPLIER = { 2: 25, 3: 33, 4: 45, 5: 60, 6: 80 }
// Same sets as WP_ARMOR_SETS in eg_weapon_penalty.js, without LesRaisins and
// the dragon soul set (see above).
const GAD_SETS = {
  'immersive_armors:warrior': 2, 'immersive_armors:heavy': 3,
  'immersive_armors:prismarine': 4, 'immersive_armors:divine': 5,
  'irons_spellbooks:wandering_magician': 2, 'irons_spellbooks:priest': 3,
  'irons_spellbooks:pyromancer': 4, 'irons_spellbooks:cryomancer': 4, 'irons_spellbooks:electromancer': 4
}

ItemEvents.modification(event => {
  Object.keys(GAD_SETS).forEach(set => {
    const multiplier = GAD_CHAPTER_MULTIPLIER[GAD_SETS[set]]
    Object.keys(GAD_SLOT_BASE).forEach(slot => {
      event.modify(set + '_' + slot, item => { item.maxDamage = GAD_SLOT_BASE[slot] * multiplier })
    })
  })
})
