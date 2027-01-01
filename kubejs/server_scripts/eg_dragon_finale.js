// Expedition Guild: Chapter 5 finale, a fire dragon
//
// The Ch5 guild warrant (Gateways to Eternity, egsf:ch5_fire_dragon). Its
//    last wave is a single invulnerable, AI-less "Dragon's Herald" tagged
//    HERALD_TAG. A flying dragon cannot be a wave mob (leash_range keeps
//    pulling it back to the gate), so the herald stands in for it: when the
//    herald spawns, the dragon is summoned DRAGON_DISTANCE blocks out and flies
//    at the gate. dragonRetreatCheck then watches both every two seconds: a
//    slain dragon (a corpse) kills the herald, which clears the wave and
//    completes the gate; the wave's max_wave_time is the time limit for the
//    fight. If the herald is gone while the dragon still lives (the gate
//    failed, or players left), the dragon is removed with no corpse.
//    Sources: Gateways 4.2.6 GatewayEntity#tick drops a wave mob from the wave
//    once it is no longer alive, and only fails the gate for the DISCARDED
//    removal reason, so /kill (KILLED) counts as cleared (javap).
//    Ice and Fire CE 1.2.7, found in the 2026-12-07 /smoke:
//    - KubeJS EntityEvents.death never fires for its dragons (a zombie's
//      does), so the win is read from the corpse, not from an event.
//    - The corpse keeps isAlive() true (its health can be reset), so only
//      isModelDead() (EntityDragonBase) tells a corpse from a live dragon.
//    - EntityDragonBase#kill (what /kill calls) removes the dragon outright,
//      no corpse: /kill cannot stand in for a player's kill when testing.
//    All three paths (slain, herald removed, dragon removed) confirmed in game.
//
// Until 2026-12-07 the Invasion siege also summoned a dragon at wave 8. That
// path is gone: Invasion is now a side activity with no bosses, so the heart
// only comes from the warrant (eg_siege_control.js).
//
// The dragon's home is set to the herald's gate. Home alone does not bring it over:
// Ice and Fire's DragonAIReturnToRoost only runs while lookingForRoostAIFlag
// is set, so the first target is given with Mob.setTarget, the same call the
// Vanguard war cry uses on dragons (confirmed in game 2026-12-03). Flying:1b
// is a saved field of EntityDragonBase, so it starts in the air. Its health is raised to its kind's DRAGON_KINDS health, which
// needs AttributeFix (vanilla caps max health at 1024).
// Confirmed in game on 2026-12-02: the dragon spawns with 10000 health.
//
// Ice and Fire CE 1.2.7 stores a dragon's age as AgeTicks (24000 per day;
// EntityDragonBase), stage 4 is 75-99 days. EntityEvents.spawned,
// server.persistentData and server.scheduleInTicks from kubejs-forge-2001.6.5.

const DRAGON_AGE_TICKS = 80 * 24000 // 80 days, stage 4
const DRAGON_HEIGHT = 30 // blocks above the highest block where it appears
const DRAGON_DISTANCE = 64 // blocks from the gate, in a random direction (inside simulation distance)
// Math.PI is undefined in KubeJS 2001.6.5's Rhino (Math.cos and friends work):
// "Math.random() * 2 * Math.PI" made every summon position NaN, so the dragon
// never appeared, at the RC either (smoke test 2026-12-07).
const DRAGON_FULL_TURN = 6.283185307179586 // 2 pi radians
const DRAGON_TARGET_RANGE = 96 // blocks around the gate that count as "at the fight"
// Ch6 (2026-12-09): the same warrant pattern summons an ice or a lightning
// dragon. The herald carries egsf_dragon_kind_<kind> in the gate JSON; a
// herald without one (the Ch5 gates) calls a fire dragon. The summoned dragon
// gets the same kind tag, so its health and messages follow. Ch6 health is a
// first guess the Project Maintainer will tune in game.
const DRAGON_KINDS = {
  fire: { entity: 'iceandfire:fire_dragon', name: '火龍', health: 10000 },
  ice: { entity: 'iceandfire:ice_dragon', name: '冰龍', health: 15000 },
  lightning: { entity: 'iceandfire:lightning_dragon', name: '雷龍', health: 15000 }
}
const KIND_TAG_PREFIX = 'egsf_dragon_kind_'
const DRAGON_TAG = 'eg_finale_dragon'   // summoned by this script
const HEALTH_TAG = 'eg_finale_health'   // health already raised
const HEALTH_UUID = '6f4a1c2e-8b7d-4e5a-9c3f-2d1b0a9e8f77'
const HERALD_TAG = 'egsf_dragon_herald'     // set in the gate JSON
const HERALD_CALLED_TAG = 'egsf_dragon_called' // this herald already summoned its dragon
const GATE_DRAGON_FLAG = 'egGateDragonActive'  // a gate dragon may be alive: run dragonRetreatCheck
const RETREAT_CHECK_TICKS = 40
let retreatTicks = 0

// Where the dragon flies to: the herald's gate. Saved so a dragon loaded
// again after a restart still finds a target.
function saveHome(server, pos) {
  const data = server.persistentData
  data.putInt('egDragonHomeX', pos.x)
  data.putInt('egDragonHomeY', pos.y)
  data.putInt('egDragonHomeZ', pos.z)
}

function dragonHome(server, fallback) {
  const data = server.persistentData
  if (!data.contains('egDragonHomeX')) return fallback
  return { x: data.getInt('egDragonHomeX'), y: data.getInt('egDragonHomeY'), z: data.getInt('egDragonHomeZ') }
}

// Permanent attribute modifier through commands: it is saved with the dragon
// and survives Ice and Fire resetting the base value when it recalculates.
function raiseHealth(entity) {
  const server = entity.getServer()
  // KubeJS renames vanilla getStringUUID to getStringUuid
  const uuid = String(entity.getStringUuid())
  const health = DRAGON_KINDS[dragonKindOf(entity)].health
  const extra = health - entity.getMaxHealth()
  entity.addTag(HEALTH_TAG)
  if (extra <= 0) return
  server.runCommand(`attribute ${uuid} minecraft:generic.max_health modifier add ${HEALTH_UUID} eg_dragon_health ${extra.toFixed(1)} add`)
  server.runCommand(`data modify entity ${uuid} Health set value ${health}.0f`)
  server.scheduleInTicks(5, () => {
    console.info(`[Expedition Guild] Dragon health: ${entity.getHealth()} / ${entity.getMaxHealth()}`)
  })
}

// 'fire', 'ice' or 'lightning' from an entity's kind tag; fire when it has none.
function dragonKindOf(entity) {
  const tags = entity.getTags()
  const kinds = Object.keys(DRAGON_KINDS)
  for (let i = 0; i < kinds.length; i++) {
    if (tags.contains(KIND_TAG_PREFIX + kinds[i])) return kinds[i]
  }
  return 'fire'
}

function isGateDragonType(type) {
  const t = String(type)
  return Object.keys(DRAGON_KINDS).some(k => DRAGON_KINDS[k].entity === t)
}

function summonDragon(server, dimension, home, kind, warning) {
  // "positioned over" (vanilla 1.19.4+) moves to the top of the column, so the
  // dragon never appears inside a building (it got stuck in one in testing).
  // HasHomePosition/HomeArea* are read by Ice and Fire's EntityDragonBase.
  let angle = Math.random() * DRAGON_FULL_TURN
  let x = home.x + Math.round(Math.cos(angle) * DRAGON_DISTANCE)
  let z = home.z + Math.round(Math.sin(angle) * DRAGON_DISTANCE)
  const nbt = `{AgeTicks:${DRAGON_AGE_TICKS},PersistenceRequired:1b,Flying:1b,Tags:["${DRAGON_TAG}","${KIND_TAG_PREFIX}${kind}"],` +
    `HasHomePosition:1b,HomeAreaX:${home.x},HomeAreaY:${home.y + 10},HomeAreaZ:${home.z}}`
  const command = `execute in ${dimension} positioned ${x}.5 ${home.y} ${z}.5 ` +
    `positioned over motion_blocking run summon ${DRAGON_KINDS[kind].entity} ~ ~${DRAGON_HEIGHT} ~ ${nbt}`
  // runCommand (not Silent) so a failing summon shows up in the log
  server.runCommand(command)
  server.tell(warning)
  console.info(`[Expedition Guild] Dragon summoned: ${command}`)
}

// The herald of the Ch5 dragon warrant has appeared at the gate. A
// herald loaded again from the save fires the spawned event too, so it is
// marked once it has called its dragon.
function onHerald(herald) {
  if (herald.getTags().contains(HERALD_CALLED_TAG)) return
  herald.addTag(HERALD_CALLED_TAG)
  const server = herald.getServer()
  const home = { x: Math.floor(herald.getX()), y: Math.floor(herald.getY()), z: Math.floor(herald.getZ()) }
  saveHome(server, home)
  const dimension = String(herald.level.dimension)
  const kind = dragonKindOf(herald)
  server.scheduleInTicks(20, () => summonGateDragon(server, dimension, home, kind))
}

// The flag goes up together with the summon, not when the herald appears:
// a retreat check in the 20 ticks between would find no dragon yet and
// switch the watch off.
function summonGateDragon(server, dimension, home, kind) {
  server.persistentData.putBoolean(GATE_DRAGON_FLAG, true)
  summonDragon(server, dimension, home, kind,
    `§c[公會警報] 使者點燃了信號，遠方傳來翅膀拍動的聲音。${DRAGON_KINDS[kind].name}正朝討伐令飛來，守住陣地！`)
}

// Runs every RETREAT_CHECK_TICKS while GATE_DRAGON_FLAG is set: the gate
// dragon's fight is over when it is slain (the herald goes, the gate
// completes) or when the herald is gone first (the dragon leaves).
function dragonRetreatCheck(server) {
  let dragons = []
  let slain = 0
  let heralds = 0
  server.getEntities().forEach(e => {
    let tags = e.getTags()
    if (tags.contains(HERALD_TAG)) {
      heralds++
      return
    }
    if (!tags.contains(DRAGON_TAG) || !isGateDragonType(e.getType())) return
    // A slain dragon stays as a corpse that isAlive() does not rule out:
    // only isModelDead() tells them apart (see the header).
    if (e.isModelDead()) slain++
    else if (e.isAlive()) dragons.push(e)
  })
  // No living dragon (slain, or removed some other way): nothing left to watch.
  if (dragons.length === 0) {
    // Slain while the herald still holds the gate: clear the last wave.
    if (slain > 0 && heralds > 0) {
      server.runCommand(`kill @e[tag=${HERALD_TAG}]`)
      console.info('[Expedition Guild] Finale dragon slain; herald removed')
    }
    server.persistentData.putBoolean(GATE_DRAGON_FLAG, false)
    return
  }
  // The herald is still holding the gate open: the fight goes on.
  if (heralds > 0) return
  // The gate failed or nobody is near it: the dragon leaves, without a corpse
  // (a corpse could be dissected for the heart without finishing the gate).
  const name = DRAGON_KINDS[dragonKindOf(dragons[0])].name
  dragons.forEach(d => d.discard())
  server.persistentData.putBoolean(GATE_DRAGON_FLAG, false)
  server.tell(`§6[公會] ${name}失去了耐心，振翅飛離了戰場。回公會重新申請討伐令吧。`)
  console.info(`[Expedition Guild] Gate dragon retreated (${dragons.length})`)
}

// Rhino pitfall (VERIFIED_FORMATS.md): a const declared inside a try block of a
// repeatedly called arrow function throws "redeclaration of var". The handlers
// below only wrap a call; all logic lives in plain functions.

// The player the dragon flies at first. Returns a player entity or null.
function pickDragonTarget(dragon, home) {
  const dimension = String(dragon.level.dimension)
  const players = []
  dragon.getServer().getPlayers().forEach(p => {
    if (String(p.level.dimension) !== dimension || !p.isAlive() || p.isSpectator() || p.isCreative()) return
    let dx = p.getX() - home.x
    let dz = p.getZ() - home.z
    if (dx * dx + dz * dz <= DRAGON_TARGET_RANGE * DRAGON_TARGET_RANGE) players.push(p)
  })
  // Random on purpose: a team may have no Vanguard (decided 2026-12-06).
  if (players.length === 0) return null
  return players[Math.floor(Math.random() * players.length)]
}

function aimDragon(dragon) {
  const home = dragonHome(dragon.getServer(), null)
  if (!home) return
  const target = pickDragonTarget(dragon, home)
  if (!target) return
  dragon.setTarget(target)
  console.info(`[Expedition Guild] Dragon target: ${target.getName().getString()}`)
}

function onLivingSpawned(entity) {
  if (!entity.isLiving()) return
  if (!isGateDragonType(entity.getType())) {
    if (entity.getTags().contains(HERALD_TAG)) onHerald(entity)
    return
  }
  if (entity.getTags().contains(DRAGON_TAG) && !entity.getTags().contains(HEALTH_TAG)) {
    entity.getServer().scheduleInTicks(20, () => {
      raiseHealth(entity)
      aimDragon(entity)
    })
  }
}

EntityEvents.spawned(event => {
  try {
    onLivingSpawned(event.entity)
  } catch (e) {
    console.error(`[Expedition Guild] Dragon finale error: ${e}`)
  }
})

// Only while a gate dragon may be alive, every RETREAT_CHECK_TICKS.
ServerEvents.tick(event => {
  if (++retreatTicks < RETREAT_CHECK_TICKS) return
  retreatTicks = 0
  try {
    if (event.server.persistentData.getBoolean(GATE_DRAGON_FLAG)) dragonRetreatCheck(event.server)
  } catch (e) {
    console.error(`[Expedition Guild] Dragon retreat error: ${e}`)
  }
})
