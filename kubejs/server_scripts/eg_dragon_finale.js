// Expedition Guild: Chapter 5 finale, a fire dragon
//
// Two ways bring the dragon in, both through summonDragon below:
//
// A. The Ch5 guild warrant (Gateways to Eternity, egsf:ch5_fire_dragon). Its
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
// B. The Invasion-Mod siege, now a side activity (05 section 7.1):
// When the first invader of wave 8 (or later) spawns, one adult fire dragon
// (Ice and Fire CE, stage 4) is summoned in the air DRAGON_DISTANCE blocks
// from the Nexus and told to attack a player at the siege, so the players see
// it fly in. It fights with its own AI; it is not part of the invasion.
// (Until 2026-12-06 it was summoned right above the Nexus and looked like it
// fell out of the sky; RC feedback.) One dragon per invasion. The flag resets
// when a player opens an idle Nexus (block state lit=false), which is how a
// new invasion is started, or when an invader from an earlier wave appears.
// Waves alone are not enough: jumping straight to wave 8 with
// /invasion set never spawns an earlier wave (confirmed in game 2026-11-30).
//
// Sources: Invasion-Mod (Fork) 4.6.0 writes invmodWaveNumber into the mob's
// Forge persistent data before adding it to the world
// (com/invasion/nexus/spawns/IMWaveSpawner). Forge saves that data under
// "ForgeData" in the entity NBT, which KubeJS exposes as entity.nbt
// (core/EntityKJS kjs$getNbt).
//
// The dragon's home is set to the Nexus the players opened (it does not damage
// the Nexus' health: only invaders can). Home alone does not bring it over:
// Ice and Fire's DragonAIReturnToRoost only runs while lookingForRoostAIFlag
// is set, so the first target is given with Mob.setTarget, the same call the
// Vanguard war cry uses on dragons (confirmed in game 2026-12-03). Flying:1b
// is a saved field of EntityDragonBase, so it starts in the air. Its health is raised to DRAGON_HEALTH, which
// needs AttributeFix (vanilla caps max health at 1024).
// Confirmed in game on 2026-12-02: the dragon spawns with 10000 health.
//
// Do NOT use entity.getPersistentData() for this: KubeJS remaps that name to
// its own persistent data (core/WithPersistentData kjs$getPersistentData is
// @RemapForJS("getPersistentData")), so Forge data written by mods is not
// there. Confirmed in game on 2026-11-30: with getPersistentData() no invader
// ever had a wave number.
//
// Ice and Fire CE 1.2.7 stores a dragon's age as AgeTicks (24000 per day;
// EntityDragonBase), stage 4 is 75-99 days. EntityEvents.spawned,
// server.persistentData and server.scheduleInTicks from kubejs-forge-2001.6.5.

const DRAGON_WAVE = 8
const DRAGON_AGE_TICKS = 80 * 24000 // 80 days, stage 4
const DRAGON_HEIGHT = 30 // blocks above the highest block where it appears
const DRAGON_DISTANCE = 64 // blocks from the Nexus, in a random direction (inside simulation distance)
// Math.PI is undefined in KubeJS 2001.6.5's Rhino (Math.cos and friends work):
// "Math.random() * 2 * Math.PI" made every summon position NaN, so the dragon
// never appeared, at the RC either (smoke test 2026-12-07).
const DRAGON_FULL_TURN = 6.283185307179586 // 2 pi radians
const DRAGON_TARGET_RANGE = 96 // blocks around the Nexus that count as "at the siege"
const DRAGON_FLAG = 'egDragonSummoned'
const DRAGON_HEALTH = 10000
const DRAGON_TAG = 'eg_finale_dragon'   // summoned by this script
const HEALTH_TAG = 'eg_finale_health'   // health already raised
const HEALTH_UUID = '6f4a1c2e-8b7d-4e5a-9c3f-2d1b0a9e8f77'
const HERALD_TAG = 'egsf_dragon_herald'     // set in the gate JSON
const HERALD_CALLED_TAG = 'egsf_dragon_called' // this herald already summoned its dragon
const GATE_DRAGON_FLAG = 'egGateDragonActive'  // a gate dragon may be alive: run dragonRetreatCheck
const RETREAT_CHECK_TICKS = 40
let retreatTicks = 0
let loggedWave = 0       // log each new wave number once, for testing
let loggedUntagged = false

function waveOf(entity) {
  const nbt = entity.nbt
  if (!nbt || !nbt.contains('ForgeData')) return 0
  const forge = nbt.getCompound('ForgeData')
  return forge.contains('invmodWaveNumber') ? forge.getInt('invmodWaveNumber') : 0
}

// Where the dragon flies to: the herald's gate, or the Nexus a player last
// opened. egNexus* is the key the Invasion path has always used.
function saveHome(server, pos) {
  const data = server.persistentData
  data.putInt('egNexusX', pos.x)
  data.putInt('egNexusY', pos.y)
  data.putInt('egNexusZ', pos.z)
}

function dragonHome(server, fallback) {
  const data = server.persistentData
  if (!data.contains('egNexusX')) return fallback
  return { x: data.getInt('egNexusX'), y: data.getInt('egNexusY'), z: data.getInt('egNexusZ') }
}

// Permanent attribute modifier through commands: it is saved with the dragon
// and survives Ice and Fire resetting the base value when it recalculates.
function raiseHealth(entity) {
  const server = entity.getServer()
  // KubeJS renames vanilla getStringUUID to getStringUuid
  const uuid = String(entity.getStringUuid())
  const extra = DRAGON_HEALTH - entity.getMaxHealth()
  entity.addTag(HEALTH_TAG)
  if (extra <= 0) return
  server.runCommand(`attribute ${uuid} minecraft:generic.max_health modifier add ${HEALTH_UUID} eg_dragon_health ${extra.toFixed(1)} add`)
  server.runCommand(`data modify entity ${uuid} Health set value ${DRAGON_HEALTH}.0f`)
  server.scheduleInTicks(5, () => {
    console.info(`[Expedition Guild] Dragon health: ${entity.getHealth()} / ${entity.getMaxHealth()}`)
  })
}

function summonDragon(server, dimension, home, warning) {
  // "positioned over" (vanilla 1.19.4+) moves to the top of the column, so the
  // dragon never appears inside a building (it got stuck in one in testing).
  // HasHomePosition/HomeArea* are read by Ice and Fire's EntityDragonBase.
  let angle = Math.random() * DRAGON_FULL_TURN
  let x = home.x + Math.round(Math.cos(angle) * DRAGON_DISTANCE)
  let z = home.z + Math.round(Math.sin(angle) * DRAGON_DISTANCE)
  const nbt = `{AgeTicks:${DRAGON_AGE_TICKS},PersistenceRequired:1b,Flying:1b,Tags:["${DRAGON_TAG}"],` +
    `HasHomePosition:1b,HomeAreaX:${home.x},HomeAreaY:${home.y + 10},HomeAreaZ:${home.z}}`
  const command = `execute in ${dimension} positioned ${x}.5 ${home.y} ${z}.5 ` +
    `positioned over motion_blocking run summon iceandfire:fire_dragon ~ ~${DRAGON_HEIGHT} ~ ${nbt}`
  // runCommand (not Silent) so a failing summon shows up in the log
  server.runCommand(command)
  server.tell(warning)
  console.info(`[Expedition Guild] Dragon summoned: ${command}`)
}

function onInvader(entity) {
  const wave = waveOf(entity)
  if (wave <= 0) {
    // an invmod mob without a wave number would mean the tag is read wrong
    if (!loggedUntagged && String(entity.type).startsWith('invmod:')) {
      loggedUntagged = true
      console.warn(`[Expedition Guild] ${entity.type} spawned without a readable invmodWaveNumber`)
    }
    return
  }
  if (wave !== loggedWave) {
    loggedWave = wave
    console.info(`[Expedition Guild] Invasion wave ${wave} seen (${entity.type})`)
  }
  const server = entity.getServer()
  const flags = server.persistentData
  if (wave < DRAGON_WAVE) {
    if (flags.getBoolean(DRAGON_FLAG)) flags.putBoolean(DRAGON_FLAG, false)
    return
  }
  if (flags.getBoolean(DRAGON_FLAG)) return
  flags.putBoolean(DRAGON_FLAG, true)

  const dimension = String(entity.level.dimension)
  const invader = { x: Math.floor(entity.getX()), y: Math.floor(entity.getY()), z: Math.floor(entity.getZ()) }
  const home = dragonHome(server, invader)
  // summon a moment later, outside the entity-join event
  server.scheduleInTicks(20, () => summonDragon(server, dimension, home,
    '§c[公會警報] 遠方傳來翅膀拍動的聲音。火龍正朝 Nexus 飛來，守住它！'))
}

// Path A: the herald of the Ch5 dragon warrant has appeared at the gate. A
// herald loaded again from the save fires the spawned event too, so it is
// marked once it has called its dragon.
function onHerald(herald) {
  if (herald.getTags().contains(HERALD_CALLED_TAG)) return
  herald.addTag(HERALD_CALLED_TAG)
  const server = herald.getServer()
  const home = { x: Math.floor(herald.getX()), y: Math.floor(herald.getY()), z: Math.floor(herald.getZ()) }
  saveHome(server, home)
  const dimension = String(herald.level.dimension)
  server.scheduleInTicks(20, () => summonGateDragon(server, dimension, home))
}

// The flag goes up together with the summon, not when the herald appears:
// a retreat check in the 20 ticks between would find no dragon yet and
// switch the watch off.
function summonGateDragon(server, dimension, home) {
  server.persistentData.putBoolean(GATE_DRAGON_FLAG, true)
  summonDragon(server, dimension, home,
    '§c[公會警報] 使者點燃了信號，遠方傳來翅膀拍動的聲音。火龍正朝討伐令飛來，守住陣地！')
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
    if (!tags.contains(DRAGON_TAG) || String(e.type) !== 'iceandfire:fire_dragon') return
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
  dragons.forEach(d => d.discard())
  server.persistentData.putBoolean(GATE_DRAGON_FLAG, false)
  server.tell('§6[公會] 火龍失去了耐心，振翅飛離了戰場。回公會重新申請討伐令吧。')
  console.info(`[Expedition Guild] Gate dragon retreated (${dragons.length})`)
}

// Rhino pitfall (VERIFIED_FORMATS.md): a const declared inside a try block of a
// repeatedly called arrow function throws "redeclaration of var". The handlers
// below only wrap a call; all logic lives in plain functions.

// BlockEvents.rightClicked and block.properties from kubejs-forge-2001.6.5
// (BlockRightClickedEventJS, level/BlockContainerJS#getProperties).
function onNexusOpened(event) {
  const flags = event.server.persistentData
  const pos = event.block.pos
  saveHome(event.server, { x: pos.x, y: pos.y, z: pos.z })
  if (String(event.block.properties.lit) !== 'false') return
  if (flags.getBoolean(DRAGON_FLAG)) {
    flags.putBoolean(DRAGON_FLAG, false)
    console.info('[Expedition Guild] Idle Nexus opened: dragon can be summoned again')
  }
}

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
  if (String(entity.type) !== 'iceandfire:fire_dragon') {
    if (entity.getTags().contains(HERALD_TAG)) onHerald(entity)
    else onInvader(entity)
    return
  }
  if (entity.getTags().contains(DRAGON_TAG) && !entity.getTags().contains(HEALTH_TAG)) {
    entity.getServer().scheduleInTicks(20, () => {
      raiseHealth(entity)
      aimDragon(entity)
    })
  }
}

BlockEvents.rightClicked('invmod:nexus_core', event => {
  try {
    onNexusOpened(event)
  } catch (e) {
    console.error(`[Expedition Guild] Nexus check error: ${e}`)
  }
})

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
