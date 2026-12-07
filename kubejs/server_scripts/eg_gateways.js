// Expedition Guild: Gateways to Eternity, guild warrant gates
//
// 1. Gates are handed out by the guild (Ch4 warrant quests), never crafted.
//    Gateways to Eternity 4.2.6 ships seven example gates with crafting
//    recipes (data/gateways/recipes/**, type gateways:gate_recipe, all under
//    the gateways namespace). Players could craft those to farm loot, so every
//    recipe from the mod is removed. The example gates stay registered; only
//    their recipes go.
//
// 2. Party scaling. A gate's JSON is tuned for one player (smoke test
//    2026-12-07: a solo Ch4 Vanguard beat the 3000-health Dead King with 8
//    seconds left). When a wave mob spawns, the players around it are counted
//    and its max health is multiplied by gatePartyHealthMultiplier(count).
//    Only health scales: max_wave_time is fixed in the JSON, so a steep curve
//    would let the timer beat a big party.
//
//    Bosses that scale themselves are left alone (GATE_SELF_SCALING). Iron's
//    Spells' Dead King counts players within 60 blocks (not spectators or
//    creative) in finalizeSpawn and multiplies its max health by
//    1 + 0.4n + 0.1n^2, n = players - 1 (x1.5 for 2, x2.2 for 3, x3.1 for 4;
//    DeadKingBoss#finalizeSpawn, modifier "player_scale", MULTIPLY_TOTAL).
//    Gateways calls finalizeSpawn after the wave modifiers, so this scales the
//    gate's 3000. Stacking our curve on top would square it, so those bosses
//    only get GATE_BOSS_MAX_HEALTH as a ceiling. Its two phases split the same
//    pool: the first boss bar is the top half, and at half health it fakes a
//    death and comes back for the second half (DeadKingBoss#tick).
//
//    The multiplier is kept in an entity tag (GATE_SCALE_TAG_PREFIX + percent)
//    and applied again when the mob is loaded, the same pattern as
//    eg_difficulty_tiers.js (KubeJS modifyAttribute adds a transient
//    modifier, so it is not saved). Wave mobs skip the guild tier scaling in
//    eg_difficulty_tiers.js, so the two never stack.
//
// Sources:
// - Wave#spawnWaveEntity writes the gate's UUID under "gateways.owner" in the
//   mob's Forge persistent data before adding it to the world, and fills its
//   health after the wave modifiers (javap of GatewaysToEternity-1.20.1-4.2.6
//   gate/Wave). Read through entity.nbt ForgeData, as eg_difficulty_tiers.js.
// - ServerEvents.recipes and event.remove({ mod }) from kubejs-forge-2001.6.5
//   (RecipesEventJS); event.remove({ id }) is used the same way in
//   eg_armor_gates.js.
// - EntityEvents.spawned, scheduleInTicks, getPlayers, modifyAttribute with
//   'multiply_total' (eg_gunner_weak_point.js), getTags / addTag, setHealth:
//   as in eg_difficulty_tiers.js and eg_dragon_finale.js.

const GATE_OWNER_KEY = 'gateways.owner'
const GATE_PLAYER_RANGE = 32   // blocks: leash_range 24 + spawn_range 8 of the guild gates
const GATE_SCALE_TAG_PREFIX = 'egsf_gate_scale_'
const GATE_SCALE_MODIFIER_ID = 'egsf.gate_party_health'
const GATE_SELF_SCALING = ['irons_spellbooks:dead_king']
const GATE_BOSS_MAX_HEALTH = 10000   // ceiling for bosses that scale themselves
const GATE_CAP_MODIFIER_ID = 'egsf.gate_boss_cap'
let gateScaleLogged = false

ServerEvents.recipes(event => {
  event.remove({ mod: 'gateways' })
})

// Max health multiplier for a gate wave mob that does not scale itself, given
// how many players are fighting at the gate (always at least 1). 1.0 keeps
// the JSON value.
function gatePartyHealthMultiplier(players) {
  // Project Maintainer's curve (2026-12-07): flatter than the Dead King's own
  // x2.2 at three, because a party splits up to clear minions. Five or more
  // stay at the last step.
  return [1.0, 1.4, 1.7, 2.0][Math.min(players, 4) - 1]
}

function gateIsWaveMob(entity) {
  const nbt = entity.nbt
  if (!nbt || !nbt.contains('ForgeData')) return false
  return nbt.getCompound('ForgeData').contains(GATE_OWNER_KEY)
}

// Players near the mob: same dimension, alive, not spectating or in creative
// (as pickDragonTarget in eg_dragon_finale.js). At least 1, so a mob that
// spawns while everyone stepped back still gets the solo value.
function gateNearbyPlayers(entity) {
  const dimension = String(entity.level.dimension)
  let count = 0
  entity.getServer().getPlayers().forEach(p => {
    if (String(p.level.dimension) !== dimension || !p.isAlive() || p.isSpectator() || p.isCreative()) return
    let dx = p.getX() - entity.getX()
    let dz = p.getZ() - entity.getZ()
    if (dx * dx + dz * dz <= GATE_PLAYER_RANGE * GATE_PLAYER_RANGE) count++
  })
  return Math.max(count, 1)
}

function gateSavedPercent(entity) {
  let percent = -1
  entity.getTags().forEach(tag => {
    const name = String(tag)
    if (name.startsWith(GATE_SCALE_TAG_PREFIX)) percent = parseInt(name.substring(GATE_SCALE_TAG_PREFIX.length))
  })
  return percent
}

function gateApply(entity, percent, fresh) {
  if (percent === 100) return
  entity.modifyAttribute('minecraft:generic.max_health', GATE_SCALE_MODIFIER_ID, percent / 100 - 1, 'multiply_total')
  if (fresh) entity.setHealth(entity.getMaxHealth())
}

// A self-scaling boss above the ceiling is pulled back down to it. The
// boss's own modifier is saved with it, so the cap is worked out again from
// the current max health whenever it loads (and stays put once under it).
function gateCapBoss(entity, fresh) {
  entity.removeAttribute('minecraft:generic.max_health', GATE_CAP_MODIFIER_ID)
  const max = entity.getMaxHealth()
  if (max <= GATE_BOSS_MAX_HEALTH) return
  entity.modifyAttribute('minecraft:generic.max_health', GATE_CAP_MODIFIER_ID, GATE_BOSS_MAX_HEALTH / max - 1, 'multiply_total')
  if (fresh) entity.setHealth(entity.getMaxHealth())
  console.info(`[Expedition Guild] Gate boss ${entity.type} capped from ${Math.round(max)} to ${GATE_BOSS_MAX_HEALTH} health`)
}

function gateOnSpawn(entity) {
  if (GATE_SELF_SCALING.includes(String(entity.type))) {
    gateCapBoss(entity, entity.getHealth() >= entity.getMaxHealth())
    return
  }
  const saved = gateSavedPercent(entity)
  if (saved >= 0) {
    gateApply(entity, saved, false)
    return
  }
  const players = gateNearbyPlayers(entity)
  const percent = Math.round(gatePartyHealthMultiplier(players) * 100)
  entity.addTag(GATE_SCALE_TAG_PREFIX + percent)
  gateApply(entity, percent, true)
  if (!gateScaleLogged) {
    gateScaleLogged = true
    console.info(`[Expedition Guild] Gate party scaling: ${entity.type} with ${players} player(s), health x${percent / 100}`)
  }
}

// The filter runs at once (gateways.owner is already in ForgeData); the change
// waits one tick so the entity is in the level before its health is set.
// Kept in functions, not in the event arrow: Rhino reports "redeclaration of
// var" when a const inside a handler is declared again on the next event (see
// eg_dragon_finale.js, commit 6c71093).
function gateOnSpawned(entity) {
  if (!entity.isLiving() || entity.isPlayer() || !gateIsWaveMob(entity)) return
  entity.getServer().scheduleInTicks(1, () => gateOnSpawnSafe(entity))
}

function gateOnSpawnSafe(entity) {
  try {
    if (entity.isAlive()) gateOnSpawn(entity)
  } catch (e) {
    console.error(`[Expedition Guild] Gate party scaling error: ${e}`)
  }
}

EntityEvents.spawned(event => {
  try {
    gateOnSpawned(event.entity)
  } catch (e) {
    console.error(`[Expedition Guild] Gate party scaling error: ${e}`)
  }
})
