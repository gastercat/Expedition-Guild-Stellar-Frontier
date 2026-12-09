// Expedition Guild: armor progression gates
//
// Rule (Project Maintainer, 2026-12-04): cheap armor stays craftable, strong
// armor only comes from guild quests, the same way Simply Swords unique weapons
// and TaCZ guns do. "Strong" means a set bonus or more total armor than iron
// (15).
//
// LesRaisins Armor (lrarmor-1.20.1-0.1.4.4.jar):
// - Locked: attacker (15 armor / 7 toughness, set: +15 toughness, +0.25
//   knockback resistance), defender (24 / 10, set: damage x0.85), scout (11,
//   set: +0.025 movement speed), medical (12, set: Regeneration IV for 5 s
//   when hit below 30% health, 30 s cooldown).
// - Craftable: sniper (10, no set bonus), chemical_protective (8),
//   armored_chemical (11).
// - Removed, not locked (Project Maintainer, 2026-12-09, before the public
//   v1.0.0 release): the cosmetic sets named after real agencies or a
//   trademarked character, atf / atf_vest / dea / dea_armed / fbi /
//   fbi_armed / irs / joker / joker_armed (7-13, no set bonus). No quest,
//   loot table or other recipe in the jar makes them, so removing the 34
//   crafting recipes takes them out of survival play. The items still exist
//   and still show in JEI and creative.
//
// Immersive Armors (immersive_armors-1.7.3+1.20.1-forge.jar):
// - Locked: warrior (15 armor, berserk up to +20% damage when hurt, +5% axe
//   damage), heavy (18 / 4 toughness, 50% knockback reduction), divine (18,
//   blocks one hit every 60 s), prismarine (20, spikes) and steampunk (14, but
//   double jump and no fall damage are too strong for early exploration).
//   Steampunk pieces drop from the relic appraisal advanced pool instead
//   (reward table 6F000000000000A2, weight 0.5 each, 2026-12-08).
// - Craftable: wooden (7), bone (7), robe (8), wither (11, needs wither
//   skeleton skulls anyway) and slime (14, bounce back).
// - config/immersive_armors.json sets lootChance (default 0.025) and
//   mobEntityUseImmersiveArmorChance (default 0.5) to 0, so locked sets cannot
//   come from chests or mob drops either.
//
// Sources: recipe ids are the file paths under data/lrarmor/recipes/ and
// data/immersive_armors/recipes/ in the jars (minecraft:crafting_shaped).
// LesRaisins values come from data/lrarmor/armor_data/<suit>.json and set
// bonuses from javap of init/ModEffects and handler/SuitHandler. Immersive
// Armors values come from immersive_armors/Items.java (1.20.1 branch). Removal
// by id is verified in docs/collaboration/VERIFIED_FORMATS.md.
// Expect 70 removals from this script in latest.log (36 locked, 34 removed).

const ARMOR_SLOTS = ['helmet', 'chestplate', 'leggings', 'boots']

const QUEST_ONLY_ARMOR_SETS = [
  'lrarmor:attacker',
  'lrarmor:defender',
  'lrarmor:scout',
  'lrarmor:medical',
  'immersive_armors:warrior',
  'immersive_armors:heavy',
  'immersive_armors:divine',
  'immersive_armors:prismarine',
  'immersive_armors:steampunk'
]

// Recipe ids from data/lrarmor/recipes/ in lrarmor-1.20.1-0.1.4.4.jar.
// joker_armed only has a helmet and a chestplate.
const REMOVED_ARMOR_SETS = [
  'lrarmor:atf',
  'lrarmor:atf_vest',
  'lrarmor:dea',
  'lrarmor:dea_armed',
  'lrarmor:fbi',
  'lrarmor:fbi_armed',
  'lrarmor:irs',
  'lrarmor:joker'
]
const REMOVED_ARMOR_EXTRA_IDS = ['lrarmor:joker_armed_helmet', 'lrarmor:joker_armed_chestplate']

function lockedArmorRecipeIds() {
  const ids = []
  QUEST_ONLY_ARMOR_SETS.concat(REMOVED_ARMOR_SETS).forEach(set => {
    ARMOR_SLOTS.forEach(slot => ids.push(set + '_' + slot))
  })
  return ids.concat(REMOVED_ARMOR_EXTRA_IDS)
}

ServerEvents.recipes(event => {
  lockedArmorRecipeIds().forEach(id => event.remove({ id: id }))
})
