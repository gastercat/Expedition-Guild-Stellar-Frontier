// Expedition Guild: Chapter 5 finale, a fire dragon during the Nexus siege
//
// When the first invader of wave 8 (or later) spawns, one adult fire dragon
// (Ice and Fire CE, stage 4) is summoned above it. It fights with its own AI;
// it is not part of the invasion. One dragon per invasion: the flag resets
// when an invader from an earlier wave appears, which means a new invasion.
//
// Sources: Invasion-Mod (Fork) 4.6.0 writes invmodWaveNumber into the mob's
// Forge persistent data before adding it to the world
// (com/invasion/nexus/spawns/IMWaveSpawner). Ice and Fire CE 1.2.7 stores a
// dragon's age as AgeTicks (24000 per day; EntityDragonBase), stage 4 is
// 75-99 days. EntityEvents.spawned, server.persistentData and
// server.scheduleInTicks from kubejs-forge-2001.6.5. First use of
// getPersistentData() and of this summon command: confirm in game.

const DRAGON_WAVE = 8
const DRAGON_AGE_TICKS = 80 * 24000 // 80 days, stage 4
const DRAGON_HEIGHT = 30 // blocks above the invader
const DRAGON_FLAG = 'egDragonSummoned'

function waveOf(entity) {
  if (typeof entity.getPersistentData !== 'function') return 0
  const data = entity.getPersistentData()
  return data.contains('invmodWaveNumber') ? data.getInt('invmodWaveNumber') : 0
}

function summonDragon(server, dimension, x, y, z) {
  const command = `execute in ${dimension} run summon iceandfire:fire_dragon ` +
    `${x.toFixed(1)} ${(y + DRAGON_HEIGHT).toFixed(1)} ${z.toFixed(1)} ` +
    `{AgeTicks:${DRAGON_AGE_TICKS},PersistenceRequired:1b}`
  // runCommand (not Silent) so a failing summon shows up in the log
  server.runCommand(command)
  server.tell('§c[公會警報] 天空暗下來了。火龍朝 Nexus 飛來，守住它！')
  console.info(`[Expedition Guild] Dragon summoned: ${command}`)
}

function onInvader(entity) {
  const wave = waveOf(entity)
  if (wave <= 0) return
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

EntityEvents.spawned(event => {
  try {
    if (!event.entity.isLiving()) return
    onInvader(event.entity)
  } catch (e) {
    console.error(`[Expedition Guild] Dragon finale error: ${e}`)
  }
})
