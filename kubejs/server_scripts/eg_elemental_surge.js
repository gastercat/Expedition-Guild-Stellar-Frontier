// Expedition Guild: Arcanist class spell "Elemental Surge" (effects)
//
// Registered in kubejs/startup_scripts/eg_elemental_surge.js, whose onCast
// calls global.egElementalSurge. Every cast uses the element announced by the
// previous cast (random on the first cast), then announces the next one (always a different element) on
// the action bar (decided 2026-12-06). All effects reach SURGE_RADIUS blocks
// around the caster; spell level L (1-5) makes them stronger:
// - fire: hostile mobs burn for 4 + L seconds
// - ice: hostile mobs get Slowness II for 4 + L seconds
// - lightning: the SURGE_BOLTS nearest hostile mobs are struck by a cosmetic
//   bolt (no fire, harms nobody else) and take 4 + 2L magic damage
// - holy: players (caster included) get Regeneration II for 5 seconds and
//   Absorption (2 hearts, 4 at level 3+) for 10 seconds
// "Hostile" is the war cry rule: mob category MONSTER, or an Ice and Fire
// dragon (eg_vanguard_war_cry.js).
//
// The next element is kept in the player's persistentData, so it survives
// relogs and /reload.
//
// Sources (kubejs-forge-2001.6.5): level.getEntitiesWithin(AABB) and
// isMonster (LevelKJS / EntityKJS, as in the war cry), persistentData
// (PlayerKJS), entity.attack(source, amount) and damageSources().magic()
// (vanilla; Mojang names work in server scripts), summon lightning_bolt with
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

function surgeIsHostile(mob) {
  if (mob.isPlayer() || !mob.isLiving() || !mob.isAlive()) return false
  if (mob.isMonster()) return true
  return SURGE_EXTRA_HOSTILE.includes(String(mob.getType()))
}

function surgeNearby(player) {
  return player.level.getEntitiesWithin(player.getBoundingBox().inflate(SURGE_RADIUS))
}

function surgeFire(player, level) {
  let count = 0
  surgeNearby(player).forEach(mob => {
    if (!surgeIsHostile(mob)) return
    mob.setSecondsOnFire(4 + level)
    count++
  })
  return `${count} 個敵人著火`
}

function surgeIce(player, level, server) {
  let count = 0
  surgeNearby(player).forEach(mob => {
    if (!surgeIsHostile(mob)) return
    server.runCommandSilent(`effect give ${mob.getStringUuid()} minecraft:slowness ${4 + level} 1`)
    count++
  })
  return `${count} 個敵人被凍慢`
}

function surgeLightning(player, level, server) {
  const hostile = []
  surgeNearby(player).forEach(mob => {
    if (surgeIsHostile(mob)) hostile.push(mob)
  })
  hostile.sort((a, b) => a.distanceToSqr(player) - b.distanceToSqr(player))
  const struck = hostile.slice(0, SURGE_BOLTS)
  struck.forEach(mob => {
    server.runCommandSilent(`summon minecraft:lightning_bolt ${mob.getX()} ${mob.getY()} ${mob.getZ()} {Cosmetic:1b}`)
    mob.attack(player.damageSources().magic(), 4 + 2 * level)
  })
  return `${struck.length} 個敵人被雷擊中`
}

function surgeHoly(player, level, server) {
  let count = 0
  const absorption = level >= 3 ? 1 : 0
  surgeNearby(player).forEach(ally => {
    if (!ally.isPlayer() || !ally.isAlive() || ally.isSpectator()) return
    const uuid = ally.getStringUuid()
    server.runCommandSilent(`effect give ${uuid} minecraft:regeneration 5 1`)
    server.runCommandSilent(`effect give ${uuid} minecraft:absorption 10 ${absorption}`)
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
  let result = ''
  if (element === 'fire') result = surgeFire(player, level)
  else if (element === 'ice') result = surgeIce(player, level, server)
  else if (element === 'lightning') result = surgeLightning(player, level, server)
  else result = surgeHoly(player, level, server)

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
    console.info(`[Expedition Guild] Elemental Surge cast by ${player.getProfile().getName()}: ${element}, next ${next}`)
  }
}

global.egElementalSurge = ctx => {
  try {
    surgeCast(ctx)
  } catch (e) {
    console.error(`[Expedition Guild] Elemental Surge error: ${e}`)
  }
}
