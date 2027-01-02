// Expedition Guild: weaker damage with another class's weapon or a weapon
// from a later chapter, and weaker armor with another class's armor set or a
// set from a later chapter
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
// - Vanguard: the transforming weapon, whose chapter follows its step
//   (WP_FORM_ITEMS), and the swords of the stolen arms (attack damage modifier
//   while held in the main hand). The iron Simply Swords weapons can be crafted
//   by anyone and stay free.
// - Guild gear that shares its item id with something else is told apart by an
//   EgGear NBT tag (WP_NBT_GEAR), like the Gunner's Ch6 bow. The tag is read
//   from String(nbt) (SNBT) with a regex instead of CompoundTag methods, which
//   are vanilla names.
// - Arcanist: every Iron's Spells spell, damage only (SpellDamageEvent).
//   Healing, buffs and movement spells are not touched (decided 2026-12-06).
// - Arcanist staves (staff ladder, 2026-12-08): spell power modifier while
//   held in the main hand, the same way as the Vanguard weapons.
// Weapons that no quest hands out have no chapter, so only the class rule
// applies to them.
//
// Armor (Project Maintainer, 2026-12-08): the class armor sets of Ch2-5 that
// quests hand out (WP_ARMOR_SETS). Every piece that breaks a rule takes a
// quarter of the penalty off the player's whole armor, armor toughness and
// spell power, so four such pieces leave WP_PENALTY of each. Set bonuses run
// in the armor mods' own code and are not touched. Steampunk (relic pool) has
// no class and is left alone.
//
// The tables are shared with kubejs/client_scripts/eg_gear_tier_tooltip.js
// through global.EG_GEAR, so the tooltip shows the same rules.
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
  // the guild's issue guns (Project Maintainer, 2026-12-27)
  'egsf:setting_out': 1, 'egsf:gale': 2, 'egsf:resound': 3, 'egsf:vigil': 4, 'egsf:equipoise': 5,
  // what it handed out before them: still in the bags of old saves
  'tacz:glock_17': 1,
  'tacz:hk_mp5a5': 2,
  'tacz:m1911': 3, 'tacz:m870': 3,
  'tacz:m16a4': 4,
  'tacz:svd': 5, 'tacz:sks_tactical': 5, 'tacz:scar_mk20': 5,
  'egsf:corona_decree': 5,
  'egsf:corona_decree_tempered': 5,  // the 5% easter egg of the same forge trade
  // Ch6 lines (Project Maintainer, 2026-12-10): assault and marksman
  'egsf:thunder_assault': 6, 'egsf:thunder_marksman': 6,
  'egsf:hushi': 7,
  'egsf:falling_star': 11,  // S (docs/design/11 §9): after the last battle of Ch10
  // Stolen arms crate (docs/design/04 13.13; Project Maintainer, 2026-12-14)
  'tacz:ump45': 5, 'tacz:p90': 5, 'tacz:vector45': 5, 'tacz:ak12': 5, 'tacz:g36k': 5,
  'tacz:hk416d': 5, 'tacz:spr15hb': 5, 'egsf:dual_mac10': 5,
  'daffas_arsenal:ak472nd': 6, 'daffas_arsenal:hk417': 6, 'tacz:hcar': 6, 'tacz:mk14': 6,
  'tacz:pkm': 6, 'tacz:rpk': 6, 'egsf:mg3': 6,
  // rare pool (docs/design/04 13.13)
  'tacz:ai_awp': 6, 'tacz:m107': 6, 'tacz:m95': 6
}
// Crate guns that would match or beat the guild's own gun of the same chapter:
// their bullet damage is scaled for everyone. Scaled here and not in a copied
// gun pack, because TaCZ's default pack is CC BY-NC-ND. TaCZ's own tooltip
// still shows the unscaled number, so eg_gear_tier_tooltip.js adds a line.
const WP_GUN_DAMAGE_SCALE = {
  'daffas_arsenal:ak472nd': 0.75,
  'tacz:vector45': 0.9,
  'tacz:ai_awp': 0.85, 'tacz:m107': 0.85, 'tacz:m95': 0.6  // 42-45 a shot
}
// The Vanguard's transforming weapon (docs/design/11 §2): one weapon for the
// whole campaign, so its chapter is not fixed but comes from its step, the
// EgStage tag (EG_FORM_STEPS in eg_vanguard_forms_growth.js). 落日 is a TaCZ
// gun and keeps the same tag. Without a step it has the Chapter 4 numbers.
const WP_BOW_CHAPTER = { 'egsf:lunar_bow': 7, 'celestisynth:rainfall_serenity': 7 }
const WP_FORM_ITEMS = [
  'egsf:triform_sword', 'egsf:triform_greatsword', 'egsf:triform_spear', 'egsf:triform_chain',
  'egsf:triform_banner', 'egsf:triform_scythe', 'egsf:triform_crossbow', 'egsf:triform_twin'
]
const WP_FORM_GUN = 'egsf:setting_sun'
const WP_FORM_BASE_CHAPTER = 4
const WP_FORM_STEP_TAG = /EgStage:(\d+)/
// Guns are the Gunner's unless listed here.
const WP_GUN_CLASS = { 'egsf:setting_sun': 'vanguard' }
const WP_SWORD_CHAPTER = {
  // Stolen arms crate (docs/design/04 13.13; Project Maintainer, 2026-12-14)
  'simplyswords:stormbringer': 5, 'simplyswords:whisperwind': 5, 'simplyswords:molten_edge': 5,
  'simplyswords:arcanethyst': 5, 'simplyswords:watcher_claymore': 5, 'cataclysm:gauntlet_of_guard': 5,
  'simplyswords:soulrender': 6, 'simplyswords:wickpiercer': 6, 'simplyswords:stars_edge': 6,
  // the Vanguard's quest weapons until the transforming weapon took their place (2026-12-20)
  'simplyswords:soulpyre': 5, 'simplyswords:sunfire': 5, 'simplyswords:icewhisper': 5,
  'simplyswords:awakened_lichblade': 6, 'simplyswords:thunderbrand': 6, 'simplyswords:hearthflame': 6,
  // the astral tachi (docs/design/11 §2), no quest hands them out yet
  'egsf:wangshu': 7, 'egsf:wangshu_forerunner': 7, 'egsf:yinghuo': 8, 'egsf:xinghan': 9,
  'cataclysm:gauntlet_of_maelstrom': 6, 'cataclysm:the_incinerator': 6, 'cataclysm:soul_render': 6,
  // rare pool
  'simplyswords:tempest': 6, 'simplyswords:caelestis': 6
}
const WP_STAFF_CHAPTER = {
  'egsf:first_light_staff': 1,
  'irons_spellbooks:graybeard_staff': 2,
  'egsf:daystar_staff': 2,
  'irons_spellbooks:artificer_cane': 3,
  'egsf:star_law_staff': 3,
  'egsf:fire_law_staff': 4, 'egsf:ice_law_staff': 4, 'egsf:thunder_law_staff': 4,
  'irons_spellbooks:pyrium_staff': 4, 'irons_spellbooks:ice_staff': 4, 'irons_spellbooks:lightning_rod': 4,
  'egsf:corona_judgment': 5, 'egsf:corona_ice_staff': 5, 'egsf:corona_thunder_staff': 5,
  'egsf:soul_lantern': 5,  // the Arcanist's boss weapon (docs/design/11 §6)
  'egsf:ice_dragonsteel_staff': 6, 'egsf:starfall_staff': 6, 'egsf:moonprayer_staff': 6,
  'egsf:yuheng_staff': 7,
  'egsf:prowler_turret': 6,  // the Arcanist's Ch6 boss weapon (docs/design/11 §6)
  'egsf:broken_staff': 11,  // S (docs/design/11 §13): after the last battle of Ch10
  'irons_spellbooks:blood_staff': 6  // stolen arms rare pool
}
// Armor set prefix -> chapter, per class. Items are <prefix>_<slot>.
const WP_ARMOR_SETS = {
  vanguard: {
    'immersive_armors:warrior': 2, 'immersive_armors:heavy': 3,
    'immersive_armors:prismarine': 4, 'immersive_armors:divine': 5
  },
  gunner: {
    'lrarmor:scout': 2, 'lrarmor:attacker': 3, 'lrarmor:medical': 4, 'lrarmor:defender': 5
  },
  arcanist: {
    'irons_spellbooks:wandering_magician': 2, 'irons_spellbooks:priest': 3,
    'irons_spellbooks:pyromancer': 4, 'irons_spellbooks:cryomancer': 4, 'irons_spellbooks:electromancer': 4
  },
  // one set for every class (eg_dragon_soul_armor.js): only the chapter rule
  all: { 'egsf:dragon_soul': 6 }
}
const WP_ARMOR_SLOTS = ['helmet', 'chestplate', 'leggings', 'boots']
// Craftable armor that beats the guild's sets long before their chapter: same
// chapter rule and penalty, for every class (Project Maintainer, 2026-12-23).
// Terramity's iridium is 24 armor / 16 toughness from overworld ore, so Ch0;
// the Ch4 set has 20 / 0. Full strength once Ch4 is finished.
// Not in WP_GEAR on purpose: everything there counts as guild gear (no
// mending, anvil and socket rules, guild repair), and these are not.
const WP_LIMITED_ARMOR_SETS = { 'terramity:iridium_armor': 5 }

// Item id -> { cls: 'vanguard' | 'gunner' | 'arcanist' | 'all', chapter }.
// Guns are one item (tacz:modern_kinetic_gun) told apart by the GunId tag,
// so they stay in WP_GUN_CHAPTER.
function wpBuildGear() {
  const items = {}
  Object.keys(WP_SWORD_CHAPTER).forEach(id => { items[id] = { cls: 'vanguard', chapter: WP_SWORD_CHAPTER[id] } })
  Object.keys(WP_STAFF_CHAPTER).forEach(id => { items[id] = { cls: 'arcanist', chapter: WP_STAFF_CHAPTER[id] } })
  Object.keys(WP_BOW_CHAPTER).forEach(id => { items[id] = { cls: 'gunner', chapter: WP_BOW_CHAPTER[id] } })
  Object.keys(WP_ARMOR_SETS).forEach(cls => {
    Object.keys(WP_ARMOR_SETS[cls]).forEach(set => {
      WP_ARMOR_SLOTS.forEach(slot => {
        items[set + '_' + slot] = { cls: cls, chapter: WP_ARMOR_SETS[cls][set], armor: true }
      })
    })
  })
  // the chapter here is only the fallback, see wpGearOf
  WP_FORM_ITEMS.forEach(id => { items[id] = { cls: 'vanguard', chapter: WP_FORM_BASE_CHAPTER, form: true } })
  return items
}
const WP_GEAR = wpBuildGear()

function wpBuildLimited() {
  const items = {}
  Object.keys(WP_LIMITED_ARMOR_SETS).forEach(set => {
    WP_ARMOR_SLOTS.forEach(slot => { items[set + '_' + slot] = { cls: 'all', chapter: WP_LIMITED_ARMOR_SETS[set], armor: true } })
  })
  return items
}
const WP_LIMITED = wpBuildLimited()

// EgGear NBT value -> { cls, chapter }. Checked before the item id.
const WP_NBT_GEAR = {
  // item: the item id the tag sits on, so the tooltip can register it
  thunder_bow: { cls: 'gunner', chapter: 6, item: 'iceandfire:dragonbone_bow' }   // the Gunner's Ch6 bow line
}
const WP_NBT_GEAR_TAG = /EgGear:"([^"]+)"/

// The chapter of a transforming weapon, from its NBT.
function wpFormChapter(nbt) {
  const match = WP_FORM_STEP_TAG.exec(String(nbt))
  const step = match && global.EG_FORM_STEPS ? global.EG_FORM_STEPS[Number(match[1])] : null
  return step ? step.chapter : WP_FORM_BASE_CHAPTER
}

// { id, cls, chapter } of a TaCZ gun, or undefined without a GunId. The chapter
// is undefined for a gun outside the gun ladder.
const WP_GUN_ID_TAG = /GunId:"([^"]+)"/
function wpGunOf(stack) {
  const nbt = stack.nbt
  const match = nbt ? WP_GUN_ID_TAG.exec(String(nbt)) : null
  if (!match) return undefined
  const id = match[1]
  return { id: id, cls: WP_GUN_CLASS[id] || 'gunner', chapter: id === WP_FORM_GUN ? wpFormChapter(nbt) : WP_GUN_CHAPTER[id] }
}

// The guild gear entry for an item stack, or undefined. Not for guns: wpGunOf.
function wpGearOf(stack) {
  const nbt = stack.nbt
  if (nbt) {
    const match = WP_NBT_GEAR_TAG.exec(String(nbt))
    if (match && WP_NBT_GEAR[match[1]]) return WP_NBT_GEAR[match[1]]
  }
  const gear = WP_GEAR[String(stack.getId())]
  return gear && gear.form ? { cls: gear.cls, chapter: wpFormChapter(nbt) } : gear
}

global.EG_GEAR = { items: WP_GEAR, limited: WP_LIMITED, nbtItems: WP_NBT_GEAR, gearOf: wpGearOf, gunOf: wpGunOf, guns: WP_GUN_CHAPTER, gunScale: WP_GUN_DAMAGE_SCALE, penalty: WP_PENALTY, finishedChapter: player => wpFinishedChapter(player) }

const WP_SPELL_CHAPTER = {
  'irons_spellbooks:magic_missile': 1, 'irons_spellbooks:slow': 1, 'irons_spellbooks:heal': 1,
  'irons_spellbooks:wall_of_fire': 3, 'irons_spellbooks:summon_vex': 3, 'irons_spellbooks:healing_circle': 3,
  'irons_spellbooks:lightning_lance': 4, 'irons_spellbooks:cone_of_cold': 4, 'irons_spellbooks:fortify': 4,
  'irons_spellbooks:thunderstorm': 5,
  'egsf:burning_city': 6, 'egsf:hell_quake': 6,
  'egsf:broken_staff': 11,
  'egsf:prowler_turret': 6  // no spell, but it deals its damage from a script in the same way
}

// Damage multiplier for the guild's own spells, which deal damage from a
// script and so never reach wpOnSpellDamage (eg_boss_spells.js).
global.egSpellChapter = (player, spellId) => {
  const result = wpCheck(player, { cls: 'eg.class.arcanist', chapter: WP_SPELL_CHAPTER[spellId] })
  wpNotice(player, result)
  return result.multiplier
}

const WP_MELEE_ID = 'eg_weapon_penalty'
const WP_ARMOR_ID = 'eg_armor_penalty'
const WP_ARMOR_ATTRIBUTES = [
  'minecraft:generic.armor',
  'minecraft:generic.armor_toughness',
  'irons_spellbooks:spell_power'
]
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
  const wrongClass = weapon.cls !== 'eg.class.all' && !player.stages.has(weapon.cls)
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
  const what = result.armor ? '防具' : '武器'
  const reason = result.wrongClass ? `這不是你職業的${what}` : `公會還沒核准你用這套${what}`
  const stat = result.armor ? '護甲' : '傷害'
  player.setStatusMessage(Text.red(`${reason}：${stat}只剩 ${Math.round(result.multiplier * 100)}%`))
}

// The bullet only knows its GunId; the step of 落日 is on the gun in hand.
function wpCheckGun(player, gunId) {
  const held = wpGunOf(player.getMainHandItem())
  const chapter = held && held.id === gunId ? held.chapter : WP_GUN_CHAPTER[gunId]
  return wpCheck(player, { cls: 'eg.class.' + (WP_GUN_CLASS[gunId] || 'gunner'), chapter: chapter })
}

// For damage a gun's script deals itself, which never reaches wpOnGunHurt
// (the blasts of 落日, eg_vanguard_forms_shoot.js).
global.EG_GEAR.gunMultiplier = (player, gunId) => wpCheckGun(player, gunId).multiplier

function wpOnGunHurt(event) {
  if (String(event.getLogicalSide()) !== 'SERVER') return
  const player = event.getAttacker()
  if (!player || !player.isPlayer()) return
  const gunId = String(event.getGunId())
  // the creative-only 墜星 keeps its full damage (eg_falling_star.js)
  if (global.EG_FALLING_STAR && global.EG_FALLING_STAR.trueForce(player, gunId)) return
  const result = wpCheckGun(player, gunId)
  const scale = result.multiplier * (WP_GUN_DAMAGE_SCALE[gunId] || 1)
  if (scale >= 1) return
  event.setBaseAmount(event.getBaseAmount() * scale)
  wpNotice(player, result)
}

function wpOnSpellDamage(event) {
  // A guild weapon casting a spell for its holder (eg_engravings.js)
  // sets this flag around the cast: the spell is the weapon's, not the
  // player's, so the Arcanist rule does not apply.
  if (global.EG_SPELL_EXEMPT) return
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
  // A 星紋 cast this spell for its holder; projectiles hit after the cast
  // (kubejs/startup_scripts/eg_engravings.js).
  if (global.EG_ENGRAVING && global.EG_ENGRAVING.spellAllowed(player, spellId)) return
  const result = wpCheck(player, { cls: 'eg.class.arcanist', chapter: WP_SPELL_CHAPTER[spellId] })
  if (result.multiplier >= 1) return
  event.setAmount(event.getAmount() * result.multiplier)
  wpNotice(player, result)
}

// Main hand changed: a penalty modifier while an evolution weapon or a staff
// is held. multiply_total by (multiplier - 1), so 0.25 means -75% attack
// damage (weapons) or spell power (staves).
// KubeJS modifiers are transient; the event fires again after login.
function wpOnMainHand(player, stack) {
  player.removeAttribute('minecraft:generic.attack_damage', WP_MELEE_ID)
  player.removeAttribute('irons_spellbooks:spell_power', WP_MELEE_ID)
  const gear = wpGearOf(stack)
  if (!gear || gear.armor) return
  const result = wpCheck(player, { cls: 'eg.class.' + gear.cls, chapter: gear.chapter })
  if (result.multiplier >= 1) return
  const attribute = gear.cls === 'arcanist' ? 'irons_spellbooks:spell_power' : 'minecraft:generic.attack_damage'
  player.modifyAttribute(attribute, WP_MELEE_ID, result.multiplier - 1, 'multiply_total')
  wpNotice(player, result)
}

// Armor changed: count the worn pieces that break a rule and take
// (1 - WP_PENALTY) / 4 per piece off armor, toughness and spell power.
// All four slots are read again (kjs$get<Slot>ArmorItem), so the order in
// which pieces come off does not matter.
function wpOnArmor(player) {
  const worn = [player.getHeadArmorItem(), player.getChestArmorItem(), player.getLegsArmorItem(), player.getFeetArmorItem()]
  let bad = 0
  let wrongClass = false
  worn.forEach(stack => {
    const gear = wpGearOf(stack) || WP_LIMITED[String(stack.getId())]
    if (!gear || !gear.armor) return
    const result = wpCheck(player, { cls: 'eg.class.' + gear.cls, chapter: gear.chapter })
    if (result.multiplier >= 1) return
    bad++
    if (result.wrongClass) wrongClass = true
  })
  WP_ARMOR_ATTRIBUTES.forEach(a => player.removeAttribute(a, WP_ARMOR_ID))
  if (bad === 0) return
  const cut = (1 - WP_PENALTY) * bad / WP_ARMOR_SLOTS.length
  WP_ARMOR_ATTRIBUTES.forEach(a => player.modifyAttribute(a, WP_ARMOR_ID, -cut, 'multiply_total'))
  wpNotice(player, { multiplier: 1 - cut, wrongClass: wrongClass, armor: true })
}

const WP_ARMOR_EVENT_SLOTS = ['HEAD', 'CHEST', 'LEGS', 'FEET']

function wpOnEquipmentChange(event) {
  const player = event.getEntity()
  if (!player.isPlayer()) return
  const slot = String(event.getSlot())
  if (slot === 'MAINHAND') wpOnMainHand(player, event.getTo())
  else if (WP_ARMOR_EVENT_SLOTS.indexOf(slot) >= 0) wpOnArmor(player)
}

// Called from kubejs/server_scripts/eg_gear_penalty_refresh.js when a class
// or chapter stage changes, so worn armor and the held item are checked again
// without taking them off.
global.EG_GEAR.refresh = player => {
  try {
    wpOnArmor(player)
    wpOnMainHand(player, player.getMainHandItem())
  } catch (e) {
    wpLogError(e)
  }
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
