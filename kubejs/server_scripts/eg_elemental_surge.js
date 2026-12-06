// Expedition Guild: Arcanist class spell "Elemental Surge" (effects)
//
// Registered in kubejs/startup_scripts/eg_elemental_surge.js, whose onCast
// calls global.egElementalSurge. Every cast uses the element announced by the
// previous cast (random on the first cast), then announces the next one (always a different element) on
// the action bar (decided 2026-12-06). All effects reach SURGE_RADIUS blocks
// around the caster. Spell level L (1-5) and the caster's power P for the
// element being cast make them stronger:
// - fire: hostile mobs burn for (4 + L) * P seconds
// - ice: hostile mobs get Slowness II for (4 + L) * P seconds
// - lightning: the SURGE_BOLTS nearest hostile mobs are struck by a cosmetic
//   bolt (no fire, harms nobody else) and take (4 + 2L) * P magic damage
// - holy: players (caster included) get Regeneration II for 5 * P seconds and
//   Absorption (2 hearts, 4 at level 3+) for 10 * P seconds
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
// isMonster (LevelKJS / EntityKJS, as in the war cry), persistentData
// (PlayerKJS), entity.attack(source, amount) and damageSources().magic()
// (vanilla; Mojang names work in server scripts), getAttributeTotalValue
// (LivingEntityKJS; the attribute id string is wrapped like modifyAttribute in
// eg_gunner_weak_point.js), attribute ids irons_spellbooks:spell_power and
// irons_spellbooks:<school>_spell_power (Iron's 3.16.4 lang), summon lightning_bolt with
// Cosmetic:1b (vanilla 1.20.1 LightningBolt#visualOnly). Context methods from
// CustomSpell$CastContext (irons_spells_js, javap).

const SURGE_RADIUS = 12
const SURGE_BOLTS = 3
const SURGE_EXTRA_HOSTILE = ['iceandfire:fire_dragon']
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

function surgeSeconds(base, power) {
  return Math.max(1, Math.round(base * power))
}

function surgeIsHostile(mob) {
  if (mob.isPlayer() || !mob.isLiving() || !mob.isAlive()) return false
  if (mob.isMonster()) return true
  return SURGE_EXTRA_HOSTILE.includes(String(mob.getType()))
}

function surgeNearby(player) {
  return player.level.getEntitiesWithin(player.getBoundingBox().inflate(SURGE_RADIUS))
}

function surgeFire(player, level, power) {
  let count = 0
  surgeNearby(player).forEach(mob => {
    if (!surgeIsHostile(mob)) return
    mob.setSecondsOnFire(surgeSeconds(4 + level, power))
    count++
  })
  return `${count} 個敵人著火`
}

function surgeIce(player, level, server, power) {
  let count = 0
  surgeNearby(player).forEach(mob => {
    if (!surgeIsHostile(mob)) return
    server.runCommandSilent(`effect give ${mob.getStringUuid()} minecraft:slowness ${surgeSeconds(4 + level, power)} 1`)
    count++
  })
  return `${count} 個敵人被凍慢`
}

function surgeLightning(player, level, server, power) {
  const hostile = []
  surgeNearby(player).forEach(mob => {
    if (surgeIsHostile(mob)) hostile.push(mob)
  })
  hostile.sort((a, b) => a.distanceToSqr(player) - b.distanceToSqr(player))
  const struck = hostile.slice(0, SURGE_BOLTS)
  struck.forEach(mob => {
    server.runCommandSilent(`summon minecraft:lightning_bolt ${mob.getX()} ${mob.getY()} ${mob.getZ()} {Cosmetic:1b}`)
    mob.attack(player.damageSources().magic(), (4 + 2 * level) * power)
  })
  return `${struck.length} 個敵人被雷擊中`
}

function surgeHoly(player, level, server, power) {
  let count = 0
  const absorption = level >= 3 ? 1 : 0
  surgeNearby(player).forEach(ally => {
    if (!ally.isPlayer() || !ally.isAlive() || ally.isSpectator()) return
    const uuid = ally.getStringUuid()
    server.runCommandSilent(`effect give ${uuid} minecraft:regeneration ${surgeSeconds(5, power)} 1`)
    server.runCommandSilent(`effect give ${uuid} minecraft:absorption ${surgeSeconds(10, power)} ${absorption}`)
    count++
  })
  return `${count} 名隊友受到祝福`
}

function surgeCast(ctx) {
  const player = ctx.getEntity()
  if (!player || !player.isPlayer()) return
  const server = player.getServer()
  const level = ctx.getSpellLevel()
  const data = player.persistentData
  const stored = String(data.getString(SURGE_NEXT_KEY))
  const element = SURGE_ELEMENTS[stored] ? stored : surgeRandomElement()
  const power = surgePower(player, element)
  let result = ''
  if (element === 'fire') result = surgeFire(player, level, power)
  else if (element === 'ice') result = surgeIce(player, level, server, power)
  else if (element === 'lightning') result = surgeLightning(player, level, server, power)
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
