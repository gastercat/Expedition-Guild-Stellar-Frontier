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
//   armored_chemical (11) and the cosmetic atf / dea / fbi / irs / joker sets
//   (7-13, no set bonus).
//
// Sources: recipe ids are the file paths under data/lrarmor/recipes/ in the jar
// (minecraft:crafting_shaped). Armor values come from data/lrarmor/armor_data/
// <suit>.json; set bonuses from javap of init/ModEffects and handler/SuitHandler.
// Removal by id is verified in docs/collaboration/VERIFIED_FORMATS.md.
// Expect 16 removals from this script in latest.log.

const ARMOR_SLOTS = ['helmet', 'chestplate', 'leggings', 'boots']

const QUEST_ONLY_ARMOR_SETS = [
  'lrarmor:attacker',
  'lrarmor:defender',
  'lrarmor:scout',
  'lrarmor:medical'
]

function lockedArmorRecipeIds() {
  const ids = []
  QUEST_ONLY_ARMOR_SETS.forEach(set => {
    ARMOR_SLOTS.forEach(slot => ids.push(set + '_' + slot))
  })
  return ids
}

ServerEvents.recipes(event => {
  lockedArmorRecipeIds().forEach(id => event.remove({ id: id }))
})
