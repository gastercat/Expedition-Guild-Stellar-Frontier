// Expedition Guild: Chapter 5 finale, a fire dragon during the Nexus siege
//
// When the first invader of wave 8 (or later) spawns, one adult fire dragon
// (Ice and Fire CE, stage 4) is summoned above it. It fights with its own AI;
// it is not part of the invasion. One dragon per invasion. The flag resets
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
const DRAGON_HEIGHT = 20 // blocks above the highest block at the invader's column
const DRAGON_FLAG = 'egDragonSummoned'
let loggedWave = 0       // log each new wave number once, for testing
let loggedUntagged = false

function waveOf(entity) {
  const nbt = entity.nbt
  if (!nbt || !nbt.contains('ForgeData')) return 0
  const forge = nbt.getCompound('ForgeData')
  return forge.contains('invmodWaveNumber') ? forge.getInt('invmodWaveNumber') : 0
}

function summonDragon(server, dimension, x, y, z) {
  // "positioned over" (vanilla 1.19.4+) moves to the top of the column, so the
  // dragon never appears inside a building (it got stuck in one in testing).
  const command = `execute in ${dimension} positioned ${x.toFixed(1)} ${y.toFixed(1)} ${z.toFixed(1)} ` +
    `positioned over motion_blocking run summon iceandfire:fire_dragon ~ ~${DRAGON_HEIGHT} ~ ` +
    `{AgeTicks:${DRAGON_AGE_TICKS},PersistenceRequired:1b}`
  // runCommand (not Silent) so a failing summon shows up in the log
  server.runCommand(command)
  server.tell('§c[公會警報] 天空暗下來了。火龍朝 Nexus 飛來，守住它！')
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
  const x = entity.getX(), y = entity.getY(), z = entity.getZ()
  // summon a moment later, outside the entity-join event
  server.scheduleInTicks(20, () => summonDragon(server, dimension, x, y, z))
}

// BlockEvents.rightClicked and block.properties from kubejs-forge-2001.6.5
// (BlockRightClickedEventJS, level/BlockContainerJS#getProperties).
BlockEvents.rightClicked('invmod:nexus_core', event => {
  try {
    if (String(event.block.properties.lit) !== 'false') return
    const flags = event.server.persistentData
    if (flags.getBoolean(DRAGON_FLAG)) {
      flags.putBoolean(DRAGON_FLAG, false)
      console.info('[Expedition Guild] Idle Nexus opened: dragon can be summoned again')
    }
  } catch (e) {
    console.error(`[Expedition Guild] Nexus check error: ${e}`)
  }
})

EntityEvents.spawned(event => {
  try {
    if (!event.entity.isLiving()) return
    onInvader(event.entity)
  } catch (e) {
    console.error(`[Expedition Guild] Dragon finale error: ${e}`)
  }
})
