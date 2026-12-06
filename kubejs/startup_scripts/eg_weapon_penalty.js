// Expedition Guild: weaker damage with another class's weapon or a weapon
// from a later chapter
//
// Why (Project Maintainer, 2026-12-06): FTB Teams share quest progress, so in
// a team every member can claim every class reward of Ch3-5 (a Vanguard can
// take the Gunner's rifle). Instead of locking rewards, the weapon itself is
// weak in the wrong hands:
// - wrong class: damage x WP_PENALTY (0.25)
// - too early: the weapon comes from chapter N, but the player has not
//   finished chapter N-1 yet (for example a Ch3 weapon before Ch2 is done):
//   damage x WP_PENALTY
// How the two combine is wpMultiplier.
//
// Class weapons:
// - Gunner: every TaCZ gun (damage from EntityHurtByGunEvent$Pre).
// - Vanguard: the nine Simply Swords evolution weapons of Ch3-5 (attack
//   damage modifier while held in the main hand). The iron Simply Swords
//   weapons of Ch1 can be crafted by anyone and stay free.
// - Arcanist: every Iron's Spells spell, damage only (SpellDamageEvent).
//   Healing, buffs and movement spells are not touched (decided 2026-12-06).
// Weapons that no quest hands out have no chapter, so only the class rule
// applies to them.
//
// Why a startup script: all three hooks are Forge events (ForgeEvents.onEvent),
// so rules and tables live in one place. Changes need a game restart. Every
// handler is wrapped in try/catch: an uncaught error in a Forge event handler
// crashes the server. Only KubeJS (kjs$) and mod API methods are used, never
// vanilla ones: vanilla names may not resolve in startup scripts
// (eg_gunner_arrows.js, VERIFIED_FORMATS.md).
//
// Sources:
// - com.tacz.guns.api.event.common.EntityHurtByGunEvent$Pre
//   (tacz-forge-1.20.1-1.2.0-hotfix.jar, javap): getAttacker, getGunId,
//   getBaseAmount, setBaseAmount, getLogicalSide.
// - io.redspace.ironsspellbooks.api.events.SpellDamageEvent
//   (irons_spellbooks-1.20.1-3.16.4.jar, javap): getAmount, setAmount,
//   getSpellDamageSource; SpellDamageSource#spell, AbstractSpell#getSpellId.
// - The caster: DamageSourceMixin adds kjs$getPlayer to every DamageSource
//   (kubejs-forge-2001.6.5-build.26), so getPlayer() works without vanilla
//   names.
// - net.minecraftforge.event.entity.living.LivingEquipmentChangeEvent
//   (forge 1.20.1-47.4.10, javap): getEntity, getSlot, getTo. Vanilla only
//   checks equipment changes on the server (LivingEntity#detectEquipmentUpdates).
// - PlayerKJS getStages / setStatusMessage, EntityKJS isPlayer / getName,
//   LivingEntityKJS modifyAttribute / removeAttribute, ItemStackKJS getId
//   (kubejs-forge-2001.6.5).
// - Chapter tables: the quest rewards in config/ftbquests/quests/chapters
//   (GunId, createScroll and simplyswords ids), checked 2026-12-06.
// First use of all three events in this repo: confirm in game.

const WP_PENALTY = 0.25

const WP_CHAPTER_STAGES = [
  'eg.chapter.0.handbook',
  'eg.chapter.1.class_training',
  'eg.chapter.2.boss_prep',
  'eg.chapter.3.first_hunt',
  'eg.chapter.4.first_defense',
  'eg.chapter.5.calamity_foreshadowing',
  'eg.chapter.6.mid_gear',
  'eg.chapter.7.astral_prep',
  'eg.chapter.8.outpost_rating',
  'eg.chapter.9.hybridization',
  'eg.chapter.10.endgame_calamity',
  'eg.chapter.11.postgame'
]

// The chapter whose quest hands the weapon out.
const WP_GUN_CHAPTER = {
  'tacz:glock_17': 1,
  'tacz:hk_mp5a5': 2,
  'tacz:m1911': 3, 'tacz:m870': 3,
  'tacz:m16a4': 4,
  'tacz:svd': 5, 'tacz:sks_tactical': 5, 'tacz:scar_mk20': 5
}
const WP_SWORD_CHAPTER = {
  'simplyswords:righteous_relic': 3, 'simplyswords:soulkeeper': 3, 'simplyswords:soulpyre': 3,
  'simplyswords:sunfire': 4, 'simplyswords:hiveheart': 4, 'simplyswords:icewhisper': 4,
  'simplyswords:awakened_lichblade': 5, 'simplyswords:hearthflame': 5, 'simplyswords:thunderbrand': 5
}
const WP_SPELL_CHAPTER = {
  'irons_spellbooks:magic_missile': 1, 'irons_spellbooks:slow': 1, 'irons_spellbooks:heal': 1,
  'irons_spellbooks:wall_of_fire': 3, 'irons_spellbooks:summon_vex': 3, 'irons_spellbooks:healing_circle': 3,
  'irons_spellbooks:lightning_lance': 4, 'irons_spellbooks:cone_of_cold': 4, 'irons_spellbooks:fortify': 4,
  'irons_spellbooks:thunderstorm': 5
}

const WP_MELEE_ID = 'eg_weapon_penalty'
const WP_NOTICE_MS = 3000 // at most one action bar notice per player every 3 s
const wpLastNotice = {}
let wpErrorLogged = false

// Highest finished chapter, or -1.
function wpFinishedChapter(player) {
  let finished = -1
  WP_CHAPTER_STAGES.forEach((stage, i) => {
    if (player.stages.has(stage)) finished = i
  })
  return finished
}

// wrongClass: the weapon belongs to another class.
// tooEarly: the weapon is from a chapter the player has not reached.
// Returns the damage multiplier (1 = full damage).
// The penalties do not stack (Project Maintainer, 2026-12-06): both at once is
// still WP_PENALTY, so a teammate's borrowed weapon helps a little in an
// emergency instead of doing almost nothing (0.25 x 0.25 = 6%).
function wpMultiplier(wrongClass, tooEarly) {
  return (wrongClass || tooEarly) ? WP_PENALTY : 1
}

// weapon: { cls: '<class stage>', chapter: <number or undefined> }
// Returns { multiplier, wrongClass, tooEarly }.
function wpCheck(player, weapon) {
  const wrongClass = !player.stages.has(weapon.cls)
  const tooEarly = weapon.chapter !== undefined && wpFinishedChapter(player) < weapon.chapter - 1
  return { multiplier: wpMultiplier(wrongClass, tooEarly), wrongClass: wrongClass, tooEarly: tooEarly }
}

// Tell the player why the hit was weak, on the action bar.
function wpNotice(player, result) {
  if (result.multiplier >= 1) return
  // kjs$getName (EntityKJS); vanilla getStringUUID may not resolve here
  const key = String(player.getName())
  const now = Date.now()
  if (wpLastNotice[key] && now - wpLastNotice[key] < WP_NOTICE_MS) return
  wpLastNotice[key] = now
  const reason = result.wrongClass ? '這不是你職業的武器' : '公會還沒核准你用這把武器'
  player.setStatusMessage(Text.red(`${reason}：傷害只剩 ${Math.round(result.multiplier * 100)}%`))
}

function wpOnGunHurt(event) {
  if (String(event.getLogicalSide()) !== 'SERVER') return
  const player = event.getAttacker()
  if (!player || !player.isPlayer()) return
  const gunId = String(event.getGunId())
  const result = wpCheck(player, { cls: 'eg.class.gunner', chapter: WP_GUN_CHAPTER[gunId] })
  if (result.multiplier >= 1) return
  event.setBaseAmount(event.getBaseAmount() * result.multiplier)
  wpNotice(player, result)
}

function wpOnSpellDamage(event) {
  const source = event.getSpellDamageSource()
  const player = source.getPlayer()
  if (!player) return
  // Iron's projectiles (magic missile, lightning lance) call
  // DamageSources.applyDamage from onHitEntity on both sides, so this event
  // also fires on the client. There the client's stage data is used and the
  // notice came up for the right class (RC, 2026-12-06), while the damage that
  // counts is the server's. kjs$getServer is null on the client.
  if (!player.getServer()) return
  const spellId = String(source.spell().getSpellId())
  const result = wpCheck(player, { cls: 'eg.class.arcanist', chapter: WP_SPELL_CHAPTER[spellId] })
  if (result.multiplier >= 1) return
  event.setAmount(event.getAmount() * result.multiplier)
  wpNotice(player, result)
}

// Main hand changed: a penalty modifier while an evolution weapon is held.
// multiply_total by (multiplier - 1), so 0.25 means -75% attack damage.
// KubeJS modifiers are transient; the event fires again after login.
function wpOnEquipmentChange(event) {
  if (String(event.getSlot()) !== 'MAINHAND') return
  const player = event.getEntity()
  if (!player.isPlayer()) return
  const chapter = WP_SWORD_CHAPTER[String(event.getTo().getId())]
  player.removeAttribute('minecraft:generic.attack_damage', WP_MELEE_ID)
  if (chapter === undefined) return
  const result = wpCheck(player, { cls: 'eg.class.vanguard', chapter: chapter })
  if (result.multiplier >= 1) return
  player.modifyAttribute('minecraft:generic.attack_damage', WP_MELEE_ID, result.multiplier - 1, 'multiply_total')
  wpNotice(player, result)
}

function wpLogError(e) {
  if (wpErrorLogged) return
  wpErrorLogged = true
  console.error(`[eg_weapon_penalty] ${e}`)
}

ForgeEvents.onEvent('com.tacz.guns.api.event.common.EntityHurtByGunEvent$Pre', event => {
  try {
    wpOnGunHurt(event)
  } catch (e) {
    wpLogError(e)
  }
})

ForgeEvents.onEvent('io.redspace.ironsspellbooks.api.events.SpellDamageEvent', event => {
  try {
    wpOnSpellDamage(event)
  } catch (e) {
    wpLogError(e)
  }
})

ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingEquipmentChangeEvent', event => {
  try {
    wpOnEquipmentChange(event)
  } catch (e) {
    wpLogError(e)
  }
})
