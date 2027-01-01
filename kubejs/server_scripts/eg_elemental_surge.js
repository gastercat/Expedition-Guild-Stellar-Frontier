// Expedition Guild: Arcanist class spell "Elemental Surge" (effects)
//
// Registered in kubejs/startup_scripts/eg_elemental_surge.js, whose onCast
// calls global.egElementalSurge. Every cast uses the element announced by the
// previous cast (random on the first cast), then announces the next one (always a different element) on
// the action bar (decided 2026-12-06). All effects reach SURGE_RADIUS blocks
// around the caster. Spell level L (1-5) and the caster's power P for the
// element being cast make them stronger. Since 2026-12-08 (Project Maintainer:
// "feels like a self-defence spell", holy healed exactly like the Vanguard's
// war cry) every element does damage, and fire, ice and lightning are real
// Iron's Spells spells cast at level L + 1 (their own effects, visuals and
// robe scaling), topped up by this script where Iron's alone hits too softly:
// - fire: Heat Surge (burst of fire around the caster)
// - ice: Frostwave (freezes, almost no damage) + (2 + L) * P magic damage
// - lightning: Chain Lightning aimed at the nearest hostile mob (no aiming
//   needed) + (2 + L) * P magic damage to that mob
// - holy: (4 + 2L) * P magic damage to every hostile mob, doubled against
//   the undead (most Ch4-5 enemies), a Sunbeam on the nearest one for the
//   look, and allies (caster included) get SURGE_SHIELDS Twilight Forest
//   shields (the Lich's), each blocking one whole hit; no healing any more, so
//   the Vanguard heals and the Arcanist shields.
// P = spell_power * <element>_spell_power, the way Iron's Spells scales its
// own spells (both attributes are 1.0 by default). So each element grows with
// its own robe: pyromancer (fire), cryomancer (ice), electromancer
// (lightning), priest (holy) (Project Maintainer, 2026-12-06). The spell is
// registered in the holy school, which only changes how Iron's shows it: the
// damage here is dealt by this script, not by Iron's.
// "Hostile" is the war cry rule: mob category MONSTER, or an Ice and Fire
// dragon (eg_vanguard_war_cry.js).
//
// The next element is kept in the player's persistentData, so it survives
// relogs and /reload.
//
// Sources (kubejs-forge-2001.6.5): level.getEntitiesWithin(AABB) and
// isMonster (LevelKJS / EntityKJS, as in the war cry), isUndead
// (LivingEntityKJS), persistentData (PlayerKJS), entity.attack(source,
// amount) and damageSources().magic() (vanilla; Mojang names work in server
// scripts), getAttributeTotalValue (LivingEntityKJS; the attribute id string
// is wrapped like modifyAttribute in eg_gunner_weak_point.js), attribute ids
// irons_spellbooks:spell_power and irons_spellbooks:<school>_spell_power
// (Iron's 3.16.4 lang). Context methods from CustomSpell$CastContext
// (irons_spells_js, javap).
// Iron's Spells 3.16.4 (javap), all tried in game with a probe 2026-12-08:
// - SpellRegistry.getSpell(String), AbstractSpell.onCast(level, spellLevel,
//   entity, CastSource, MagicData), MagicData.getPlayerMagicData. Calling
//   onCast directly skips the cast time: Heat Surge and Frostwave are LONG
//   spells but go off at once, without rooting the caster.
// - getSpell is overloaded (String / ResourceLocation) and KubeJS turns a
//   string into either, so Rhino needs the signature:
//   SURGE_SPELLS['getSpell(java.lang.String)'](id).
// - Chain Lightning and Sunbeam read their target from
//   MagicData.getAdditionalCastData() as a TargetEntityCastData (normally set
//   by checkPreCastConditions from where the caster looks; without it Chain
//   Lightning does nothing). The script sets one for the nearest hostile mob
//   and clears it afterwards. onServerCastComplete is not called: it resets
//   the casting state the outer Elemental Surge cast still owns.
// Twilight Forest 4.3.2508: "twilightforest shield <entity> add <n> <temp>"
// (ShieldCommand, IShieldCapability.addShields); temp shields wear off on
// their own. One shield blocks one hit (tried in game 2026-12-08).

const SURGE_RADIUS = 12
const SURGE_SHIELDS = 1        // Lich shields per ally; SURGE_SHIELDS + 1 from level 3
const SURGE_SPELLS = Java.loadClass('io.redspace.ironsspellbooks.api.registry.SpellRegistry')
const SURGE_MAGIC = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
const SURGE_SOURCE = Java.loadClass('io.redspace.ironsspellbooks.api.spells.CastSource')
const SURGE_TARGET = Java.loadClass('io.redspace.ironsspellbooks.capabilities.magic.TargetEntityCastData')
const SURGE_EXTRA_HOSTILE = ['iceandfire:fire_dragon', 'iceandfire:ice_dragon', 'iceandfire:lightning_dragon']
const SURGE_NEXT_KEY = 'egSurgeNext'

const SURGE_ELEMENTS = {
  fire: { name: '火', color: 'red' },
  ice: { name: '冰', color: 'aqua' },
  lightning: { name: '雷', color: 'yellow' },
  holy: { name: '聖', color: 'gold' }
}
const SURGE_ORDER = ['fire', 'ice', 'lightning', 'holy']
const SURGE_POWER_GENERAL = 'irons_spellbooks:spell_power'
let surgeLogged = false

function surgeRandomElement() {
  return SURGE_ORDER[Math.floor(Math.random() * SURGE_ORDER.length)]
}

// The element announced for the cast after this one: never the element being
// cast now (Project Maintainer, 2026-12-06), so every announcement changes.
function surgeNextElement(current) {
  const others = SURGE_ORDER.filter(e => e !== current)
  return others[Math.floor(Math.random() * others.length)]
}

// Iron's-style spell power for one element: general power times school power.
function surgePower(player, element) {
  const general = player.getAttributeTotalValue(SURGE_POWER_GENERAL)
  const school = player.getAttributeTotalValue(`irons_spellbooks:${element}_spell_power`)
  return general * school
}

function surgeIsHostile(mob) {
  if (mob.isPlayer() || !mob.isLiving() || !mob.isAlive()) return false
  if (mob.isMonster()) return true
  return SURGE_EXTRA_HOSTILE.includes(String(mob.getType()))
}

function surgeNearby(player) {
  return player.level.getEntitiesWithin(player.getBoundingBox().inflate(SURGE_RADIUS))
}

// Hostile mobs in range, nearest first.
function surgeHostiles(player) {
  const hostile = []
  surgeNearby(player).forEach(mob => {
    if (surgeIsHostile(mob)) hostile.push(mob)
  })
  hostile.sort((a, b) => a.distanceToSqr(player) - b.distanceToSqr(player))
  return hostile
}

// Casts an Iron's spell's effect as the player, without cast time or mana
// (the Elemental Surge cast already paid). target (or null) becomes the
// spell's TargetEntityCastData, as if the player had aimed at it.
function surgeIronCast(player, id, spellLevel, target) {
  const spell = SURGE_SPELLS['getSpell(java.lang.String)'](id)
  const magic = SURGE_MAGIC.getPlayerMagicData(player)
  if (target) magic.setAdditionalCastData(new SURGE_TARGET(target))
  spell.onCast(player.level, spellLevel, player, SURGE_SOURCE.COMMAND, magic)
  if (target) magic.resetAdditionalCastData()
}

function surgeHurt(player, mob, amount) {
  mob.attack(player.damageSources().magic(), amount)
}

function surgeFire(player, level) {
  const hostile = surgeHostiles(player)
  surgeIronCast(player, 'irons_spellbooks:heat_surge', level + 1, null)
  return `熱浪捲過 ${hostile.length} 個敵人`
}

function surgeIce(player, level, power) {
  const hostile = surgeHostiles(player)
  surgeIronCast(player, 'irons_spellbooks:frostwave', level + 1, null)
  hostile.forEach(mob => surgeHurt(player, mob, (2 + level) * power))
  return `${hostile.length} 個敵人被凍住`
}

function surgeLightning(player, level, power) {
  const hostile = surgeHostiles(player)
  if (hostile.length === 0) return '附近沒有敵人'
  surgeIronCast(player, 'irons_spellbooks:chain_lightning', level + 1, hostile[0])
  surgeHurt(player, hostile[0], (2 + level) * power)
  return '連鎖閃電出手'
}

function surgeHoly(player, level, server, power) {
  const hostile = surgeHostiles(player)
  let undead = 0
  hostile.forEach(mob => {
    let amount = (4 + 2 * level) * power
    if (mob.isUndead()) {
      amount *= 2
      undead++
    }
    surgeHurt(player, mob, amount)
  })
  if (hostile.length > 0) surgeIronCast(player, 'irons_spellbooks:sunbeam', level + 1, hostile[0])
  const shields = level >= 3 ? SURGE_SHIELDS + 1 : SURGE_SHIELDS
  let allies = 0
  surgeNearby(player).forEach(ally => {
    if (!ally.isPlayer() || !ally.isAlive() || ally.isSpectator()) return
    server.runCommandSilent(`twilightforest shield ${ally.getStringUuid()} add ${shields} true`)
    allies++
  })
  return `神聖打擊 ${hostile.length} 個敵人（不死族 ${undead}），${allies} 名隊友得到護盾`
}

function surgeCast(ctx) {
  const player = ctx.getEntity()
  if (!player || !player.isPlayer()) return
  const server = player.getServer()
  const level = ctx.getSpellLevel()
  const data = player.getPersistentData()
  const stored = String(data.getString(SURGE_NEXT_KEY))
  const element = SURGE_ELEMENTS[stored] ? stored : surgeRandomElement()
  const power = surgePower(player, element)
  let result = ''
  if (element === 'fire') result = surgeFire(player, level)
  else if (element === 'ice') result = surgeIce(player, level, power)
  else if (element === 'lightning') result = surgeLightning(player, level, power)
  else result = surgeHoly(player, level, server, power)

  const next = surgeNextElement(element)
  data.putString(SURGE_NEXT_KEY, next)
  const now = SURGE_ELEMENTS[element]
  const later = SURGE_ELEMENTS[next]
  const bar = [
    { text: `元素湧現・${now.name}！`, color: now.color },
    { text: `${result}　`, color: 'white' },
    { text: '下一次：', color: 'gray' },
    { text: later.name, color: later.color }
  ]
  server.runCommandSilent(`title ${player.getProfile().getName()} actionbar ${JSON.stringify(bar)}`)
  if (!surgeLogged) {
    surgeLogged = true
    console.info(`[Expedition Guild] Elemental Surge cast by ${player.getProfile().getName()}: ${element} (power ${power.toFixed(2)}), next ${next}`)
  }
}

global.egElementalSurge = ctx => {
  try {
    surgeCast(ctx)
  } catch (e) {
    console.error(`[Expedition Guild] Elemental Surge error: ${e}`)
  }
}
