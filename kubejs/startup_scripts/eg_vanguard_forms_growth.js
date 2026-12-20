// Expedition Guild: how the transforming weapon grows
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 變形神兵的解鎖與成長 (Project
// Maintainer, 2026-12-20).
// Players cannot get the weapon yet: its quests come later.
// A Vanguard has
// one weapon from start to end. The chapters make it stronger: its step is the
// number EgStage on the weapon, which sets damage and colours. Bosses teach the
// player new forms: GameStages eg.form.<form>, which stay when the weapon is
// lost. Both are handled in server_scripts/eg_vanguard_forms_growth.js.
//
// dps: panel DPS of every form at that step. The damage numbers in EG_FORM_SETS
// are those of EG_FORM_BASE_DPS. A weapon without EgStage has these too.
// chapter: what the guild gear rules count the weapon as (eg_weapon_penalty.js).
// tier is the look and follows the player's guild tier at that moment, so it can
// be lower than the 裝備等級 of the chapter.
// forms: what the main story has taught by then.

global.EG_FORM_BASE_DPS = 22
global.EG_FORM_STEPS = [
  null,
  { name: 'Ch1 登記前鋒', chapter: 1, dps: 10, tier: 'F', forms: ['sword', 'greatsword'] },
  { name: 'Ch2 公會配給', chapter: 2, dps: 10, tier: 'E', forms: ['sword', 'greatsword', 'spear'] },
  { name: 'Ch3 前鋒演習', chapter: 3, dps: 11.2, tier: 'E', forms: ['sword', 'greatsword', 'spear'] },
  { name: 'Ch3 打完 Naga', chapter: 3, dps: 15, tier: 'D', forms: ['sword', 'greatsword', 'spear'] },
  { name: 'Ch4 打完死者之王', chapter: 4, dps: 22, tier: 'D', forms: ['sword', 'greatsword', 'spear'] },
  { name: 'Ch5 屠龍備戰', chapter: 5, dps: 30, tier: 'D', forms: ['sword', 'greatsword', 'spear'] },
  { name: 'Ch5 打完火龍', chapter: 5, dps: 36, tier: 'C', forms: ['sword', 'greatsword', 'spear', 'chain'] },
  { name: 'Ch6 火龍鋼', chapter: 6, dps: 43.5, tier: 'C', forms: ['sword', 'greatsword', 'spear', 'chain', 'banner'] }
]

// How much stronger than the base numbers a weapon is, from its NBT.
global.EG_FORM_SCALE = nbt => {
  const step = nbt && nbt.contains('EgStage') ? global.EG_FORM_STEPS[nbt.getInt('EgStage')] : null
  return step ? step.dps / global.EG_FORM_BASE_DPS : 1
}
