// Expedition Guild: the Invasion Nexus side activity
//
// Since 2026-12-07 the main-line sieges are Gateways guild warrants (Ch4,
// Ch5). Invasion-Mod stays as an optional side activity after Ch4 (05 section
// 7.1, decided by the Project Maintainer): Ch4's 「支線：裂隙防衛戰」 hands out
// the Nexus core, which can no longer be crafted. No boss joins these waves
// (eg_ch4_dead_king.js and the wave 8 dragon were removed), so the dragon
// heart only comes from the warrant; the reward is the rift flux the Nexus
// makes while the waves run.
//
// 1. Recipes: the Nexus core and every catalyst are removed, so the activity
//    only opens through Ch4 quests: 「支線：裂隙防衛戰」 gives the core and two
//    catalysts, 「補充催化劑」 trades 5 star coins for one more (the same fee as
//    re-applying for a warrant, so the side activity is not a cheaper flux
//    farm than the main line). Only the plain catalyst is handed out: the
//    others do not fit a side activity that ends at wave SIEGE_LAST_WAVE
//    (Nexus#tickInventory, javap): strong starts at wave 10, stable runs a
//    wave every night and blocks sleeping, player is a wave-skip switch,
//    versus is PvP (its recipe never loaded on 1.20.1 anyway).
// 2. Invaders glow from the moment they spawn (RC: they tunnel up from far
//    away underground and nobody could find them). Glowing shows through
//    walls and ground. Two kinds count as invaders (/smoke of PR #150,
//    2026-12-07): wave mobs (any entity type) and every invmod: mob. While a
//    Nexus is active, Invasion converts naturally spawning zombies and
//    skeletons around it into IM mobs that are not part of a wave and also
//    dig; without them glowing, players read the side activity as "some
//    invaders do not glow".
// 3. Siege control, once a second (RC feedback 2026-12-05, decided
//    2026-12-06, closed draft PR #116 section 5):
//    - End: wave SIEGE_LAST_WAVE is cleared, or the guild retreats (below).
//      Retreat takes nothing away and gives nothing.
//    - Unattended pause: no player within the Nexus spawn radius +
//      SIEGE_MARGIN for SIEGE_AWAY_SECONDS pauses the invasion; a player
//      coming back resumes it. Paused for SIEGE_RETREAT_SECONDS stops it as a
//      retreat. Only pauses started here are resumed here; an OP's
//      /invasion pause is left alone. Paused invaders are frozen (setNoAi)
//      but can still be hurt; nobody is near them while this pause runs.
//    - Notices: every player online hears when a wave starts and when the
//      Nexus drops below half and a quarter health, in any dimension. Players
//      away from the Nexus also get a title and a bell, since the mod's own
//      messages only reach players near it.
//
// Sources (invasion-4.6.0-1.20.1forge-neoforge.jar, javap):
// - com.invasion.nexus.WorldNexusStorage.of(ServerLevel).getNexus() returns
//   Optional<ControllableNexusAccess>, the level's active Nexus.
// - ControllableNexusAccess / NexusAccess: isActive, isPaused, togglePause,
//   stop(boolean), getCurrentWave, getMobsLeftInWave, getMobsToKillInWave,
//   getHealthPercent, getSpawnRadius, getOrigin.
// - /invasion stop calls stop(true) (InvasionCommand), which also kills the
//   wave's mobs.
// - /invasion pause and continue both call togglePause, guarded by isPaused.
// - Nexus#tick returns before doInvasion while paused, so the wave timers
//   stop too; the chunks stay force-loaded (NexusChunkLoader.force runs first).
// - Invasion-Mod writes invmodWaveNumber into each invader's Forge persistent
//   data before it joins the world (com/invasion/nexus/spawns/IMWaveSpawner),
//   read through entity.nbt ForgeData (confirmed in game 2026-11-30; not
//   entity.getPersistentData(), which KubeJS remaps to its own data).
// - VanillaMobSpawnReplacement: queueVanillaMob and blockNaturalSpawn only
//   act while hasActiveNexus(level), so invmod: mobs outside a wave exist only
//   during an invasion (or from spawn eggs and commands).
// - BudgetWavePlan adds bosses (ConfiguredModMobs.activeBossTypes, e.g.
//   invmod:wither) only from wave 15, and siegeWaveCleared also ends the
//   activity when the wave is past SIEGE_LAST_WAVE (catalyst skips), so the
//   generated config/invasion_mod_mobs.json can stay at the mod's defaults.
// - "effect give <uuid> ... infinite" (vanilla 1.19.4+) through
//   server.runCommand, the same call as eg_vanguard_war_cry.js.
// - event.remove({ id }) as in eg_armor_gates.js; recipe ids are the file
//   names under data/invmod/recipes/ in the jar.

const SIEGE_STORAGE = Java.loadClass('com.invasion.nexus.WorldNexusStorage')

const SIEGE_CHECK_TICKS = 20
const SIEGE_LAST_WAVE = 8            // the old Ch5 length, without its dragon
const SIEGE_REMOVED_RECIPES = [
  'invmod:nexus_core',
  'invmod:catalyst_mixture',
  'invmod:nexus_catalyst_smelting',
  'invmod:stable_catalyst_mixture',
  'invmod:stable_nexus_catalyst_smelting',
  'invmod:strong_nexus_catalyst',
  'invmod:player_nexus_catalyst',
  'invmod:versus_catalyst'
]
const SIEGE_MARGIN = 16             // blocks beyond the Nexus spawn radius that still count as "at the siege"
const SIEGE_AWAY_SECONDS = 30
const SIEGE_RETREAT_SECONDS = 10 * 60
const SIEGE_HEALTH_WARNINGS = [50, 25] // percent

// Saved in server.persistentData so a restart during an unattended pause does
// not leave the Nexus paused forever.
const SIEGE_KEY_PAUSED = 'egSiegeAutoPaused'
const SIEGE_KEY_PAUSED_SECONDS = 'egSiegePausedSeconds'

// Per running invasion; reset when no Nexus is active.
let siege = null
let siegeTicks = 0

function siegeNew() {
  return { wave: 0, awaySeconds: 0, healthWarned: [] }
}

// Returns { nexus, level } for the first level with an active Nexus, or null.
function siegeFindNexus(server) {
  let found = null
  server.getAllLevels().forEach(level => {
    if (found) return
    const nexus = SIEGE_STORAGE.of(level).getNexus()
    if (nexus.isPresent() && nexus.get().isActive()) found = { nexus: nexus.get(), level: level }
  })
  return found
}

function siegeRange(nexus) {
  return nexus.getSpawnRadius() + SIEGE_MARGIN
}

// server.getPlayers() is a Java list: copy into a JS array before filter/some.
function siegeAllPlayers(server) {
  const players = []
  server.getPlayers().forEach(player => players.push(player))
  return players
}

function siegePlayersNear(server, found) {
  const origin = found.nexus.getOrigin()
  const range = siegeRange(found.nexus)
  const dimension = String(found.level.dimension)
  return siegeAllPlayers(server).filter(player =>
    player.isAlive() && !player.isSpectator() &&
    String(player.level.dimension) === dimension &&
    Math.abs(player.getX() - origin.x) <= range &&
    Math.abs(player.getY() - origin.y) <= range &&
    Math.abs(player.getZ() - origin.z) <= range)
}

// Chat for everyone; a title and a bell for players away from the Nexus.
function siegeNotify(server, near, title, chat) {
  server.tell(chat)
  const nearNames = near.map(player => String(player.getProfile().getName()))
  siegeAllPlayers(server).forEach(player => {
    const name = String(player.getProfile().getName())
    if (nearNames.includes(name)) return
    server.runCommandSilent(`title ${name} title {"text":"${title}","color":"red"}`)
    server.runCommandSilent(`execute as ${name} at @s run playsound minecraft:block.bell.use master @s ~ ~ ~ 1 1`)
  })
}

function siegeWhere(nexus) {
  const origin = nexus.getOrigin()
  return `${origin.x} ${origin.y} ${origin.z}`
}

function siegeStop(server, found, chat, reason) {
  // stop() does not clear the pause flag; unpause first so the next invasion
  // does not start frozen.
  const wave = found.nexus.getCurrentWave()
  if (found.nexus.isPaused()) found.nexus.togglePause()
  found.nexus.stop(true)
  server.persistentData.putBoolean(SIEGE_KEY_PAUSED, false)
  server.persistentData.putInt(SIEGE_KEY_PAUSED_SECONDS, 0)
  server.tell(chat)
  console.info(`[Expedition Guild] Siege control: invasion stopped (${reason}) at wave ${wave}`)
  siege = null
}

// true once wave `wave` has been fought to the end.
function siegeWaveCleared(nexus, wave) {
  const current = nexus.getCurrentWave()
  if (current > wave) return true
  return current === wave && nexus.getMobsToKillInWave() > 0 && nexus.getMobsLeftInWave() === 0
}

// Returns true when the invasion was stopped.
function siegeCheckEnd(server, found) {
  if (!siegeWaveCleared(found.nexus, SIEGE_LAST_WAVE)) return false
  siegeStop(server, found, `§a[公會公告] 第 ${SIEGE_LAST_WAVE} 波守住了，入侵軍撤退。裂隙防衛戰結束！`, `wave ${SIEGE_LAST_WAVE} cleared`)
  return true
}

// Returns true when the invasion was stopped.
function siegeCheckAttendance(server, found, near) {
  const nexus = found.nexus
  const data = server.persistentData
  const autoPaused = data.getBoolean(SIEGE_KEY_PAUSED)

  if (near.length > 0) {
    siege.awaySeconds = 0
    if (autoPaused) {
      if (nexus.isPaused()) nexus.togglePause()
      data.putBoolean(SIEGE_KEY_PAUSED, false)
      data.putInt(SIEGE_KEY_PAUSED_SECONDS, 0)
      server.tell('§e[公會公告] 有人回到 Nexus 了，入侵繼續。')
      console.info('[Expedition Guild] Siege control: resumed, a player is back')
    }
    return false
  }

  if (autoPaused) {
    const seconds = data.getInt(SIEGE_KEY_PAUSED_SECONDS) + 1
    data.putInt(SIEGE_KEY_PAUSED_SECONDS, seconds)
    if (seconds >= SIEGE_RETREAT_SECONDS) {
      siegeStop(server, found, '§6[公會公告] Nexus 太久沒人守，公會下令撤退。這場入侵結束了，拿到的裂隙通量照樣算數。', 'retreat')
      return true
    }
    return false
  }

  // An OP paused it by hand: not ours to resume or time out.
  if (nexus.isPaused()) return false

  siege.awaySeconds++
  if (siege.awaySeconds < SIEGE_AWAY_SECONDS) return false
  nexus.togglePause()
  data.putBoolean(SIEGE_KEY_PAUSED, true)
  data.putInt(SIEGE_KEY_PAUSED_SECONDS, 0)
  server.tell(`§e[公會公告] Nexus 附近沒有人，入侵先暫停。回到 Nexus（${siegeWhere(nexus)}）就會繼續；${SIEGE_RETREAT_SECONDS / 60} 分鐘沒人回來就算撤退。`)
  console.info('[Expedition Guild] Siege control: paused, nobody near the Nexus')
  return false
}

function siegeCheckNotices(server, found, near) {
  const nexus = found.nexus
  const wave = nexus.getCurrentWave()
  if (wave > siege.wave) {
    siege.wave = wave
    siegeNotify(server, near, `第 ${wave} 波來襲`, `§c[公會警報] 第 ${wave} 波入侵開始了！Nexus 在 ${siegeWhere(nexus)}。`)
  }
  const health = nexus.getHealthPercent()
  SIEGE_HEALTH_WARNINGS.forEach(limit => {
    if (health > limit || siege.healthWarned.includes(limit)) return
    siege.healthWarned.push(limit)
    siegeNotify(server, near, `Nexus 剩 ${health}%`, `§c[公會警報] Nexus 只剩 ${health}% 了！快回去守（${siegeWhere(nexus)}）。`)
  })
}

function siegeTick(server) {
  siegeTicks++
  if (siegeTicks < SIEGE_CHECK_TICKS) return
  siegeTicks = 0

  const found = siegeFindNexus(server)
  if (!found) {
    siege = null
    return
  }
  const near = siegePlayersNear(server, found)
  if (!siege) {
    siege = siegeNew()
    siege.wave = found.nexus.getCurrentWave()
    console.info(`[Expedition Guild] Siege control: invasion seen at wave ${siege.wave}`)
  }
  if (siegeCheckAttendance(server, found, near)) return
  if (found.nexus.isPaused()) return
  if (siegeCheckEnd(server, found)) return
  siegeCheckNotices(server, found, near)
}

// An invader glows from the start, through walls and ground (header, 2.).
// entity.getType() is the registry id, e.g. "invmod:zombie" or "minecraft:zombie_horse";
// a wave mob carries ForgeData.invmodWaveNumber (header, Sources).
function siegeIsInvader(entity) {
  // The string check first: entity.nbt serialises the whole entity, and this
  // runs for every entity that spawns.
  if (String(entity.getType()).indexOf('invmod:') === 0) return true
  const nbt = entity.nbt
  if (!nbt || !nbt.contains('ForgeData')) return false
  return nbt.getCompound('ForgeData').contains('invmodWaveNumber')
}

function siegeOnSpawned(entity) {
  if (!entity.isLiving() || entity.isPlayer() || !siegeIsInvader(entity)) return
  // one tick later, once the entity is in the level
  entity.getServer().scheduleInTicks(1, () => siegeGlow(entity))
}

function siegeGlow(entity) {
  if (!entity.isAlive()) return
  entity.getServer().runCommand(`effect give ${entity.getStringUuid()} minecraft:glowing infinite 0 true`)
}

// Rhino pitfall (VERIFIED_FORMATS.md): logic in plain functions, the handlers
// only wrap the call.
ServerEvents.tick(event => {
  try {
    siegeTick(event.getServer())
  } catch (e) {
    siege = null
    console.error(`[Expedition Guild] Siege control error: ${e}`)
  }
})

ServerEvents.recipes(event => {
  SIEGE_REMOVED_RECIPES.forEach(id => event.remove({ id: id }))
})

EntityEvents.spawned(event => {
  try {
    siegeOnSpawned(event.entity)
  } catch (e) {
    console.error(`[Expedition Guild] Invader glow error: ${e}`)
  }
})
