// Expedition Guild: guild tier difficulty
//
// Decided 2026-12-06 (closed draft PR #116 §1): one difficulty tier per finished
// chapter, read from the highest tier among players near a spawning monster.
// The guild moving up a rank makes the world more dangerous, without
// Apotheosis (its world tiers only exist in 1.21.1, see PR #116 §1).
//
// Tier = the highest chapter whose completion stage a nearby player has
// (DIFF_CHAPTER_STAGES). A monster spawning with no player within
// DIFF_PLAYER_RANGE stays tier 0. "Highest" on purpose: a new player next to a
// veteran gets the veteran's world.
//
// Not scaled:
// - forge:bosses (Naga, Lich, the Dead King, the Wither, ...): read from the
//   entity_type tag when tags load, plus DIFF_EXTRA_BOSSES for boss-sized
//   mobs the tag misses (Ice and Fire dragons, Terramity bosses). Bosses keep
//   their own tuning.
// - Invasion wave mobs (invmodWaveNumber in ForgeData, as in
//   eg_dragon_finale.js) and the Dead King's Creeper Gunners: the siege waves
//   are tuned on their own.
// - Gateways to Eternity wave mobs: Wave#spawnWaveEntity writes the gate's
//   UUID under "gateways.owner" in the mob's Forge persistent data before it
//   is added to the world (javap of GatewaysToEternity-1.20.1-4.2.6
//   gate/Wave). The guild warrant gates set their own modifiers per wave.
// - Anything that is not a monster (isMonster(), same test as the war cry).
//
// The modifiers are transient (KubeJS modifyAttribute calls
// AttributeInstance#addTransientModifier, javap of core/LivingEntityKJS), so
// they are not saved. The tier is kept in an entity tag (egsf_tier_<n>) and
// the modifiers are applied again whenever the mob is loaded. A reloaded mob
// keeps its tier, but its saved health is clamped to the unscaled maximum on
// load; the missing health heals back over time like any other damage.
//
// Sources (kubejs-forge-2001.6.5):
// - EntityEvents.spawned (also fires when a saved entity is loaded), as in
//   eg_dragon_finale.js.
// - ServerEvents.tags('entity_type') and TagWrapper#getObjectIds
//   (server/tag/TagWrapper).
// - entity.modifyAttribute / removeAttribute: as in eg_classes.js.
// - entity.getTags / addTag, setHealth / getMaxHealth: vanilla, as in
//   eg_dragon_finale.js.

const DIFF_GATE_OWNER_KEY = 'gateways.owner'

const DIFF_CHAPTER_STAGES = [
  'eg.chapter.1.class_training',
  'eg.chapter.2.boss_prep',
  'eg.chapter.3.first_hunt',
  'eg.chapter.4.first_defense',
  'eg.chapter.5.calamity_foreshadowing',
  'eg.chapter.6.mid_gear',
  'eg.chapter.7.astral_prep'
]
const DIFF_PLAYER_RANGE = 128  // blocks, horizontal; mobs spawn within 128 of a player
const DIFF_TAG_PREFIX = 'egsf_tier_'
const DIFF_MODIFIER_ID = 'egsf.difficulty_tier'
// The first two were set by the removed eg_ch4_dead_king.js; kept so a mob
// saved with them in an older world is still left alone.
const DIFF_SKIP_TAGS = ['eg_ch4_dead_king_gunner', 'eg_ch4_dead_king', 'eg_finale_dragon']
// Boss-sized mobs that are not in forge:bosses (2026-12-06: that tag only has
// vanilla, Iron's Spells and Twilight Forest bosses). Ice and Fire ids from
// its entity loot tables, Terramity ids from its boss-style drop tables.
const DIFF_EXTRA_BOSSES = [
  'iceandfire:fire_dragon', 'iceandfire:ice_dragon', 'iceandfire:lightning_dragon',
  'iceandfire:sea_serpent', 'iceandfire:cyclops', 'iceandfire:gorgon', 'iceandfire:hydra',
  'iceandfire:dread_lich',
  'terramity:super_sniffer', 'terramity:ultra_sniffer', 'terramity:trial_guardian', 'terramity:gundalf'
]

// Bonus per tier rises exponentially (Project Maintainer, 2026-12-06):
// tier n multiplies the mob's base value by RATE^n, so the multiply_base
// bonus is RATE^n - 1. Health x1.15 and damage x1.10 per tier give, for
// tiers 0-7, health +0/15/32/52/75/101/131/166% and damage
// +0/10/21/33/46/61/77/95%. Tiers 6 and 7 came with the moon (2026-12-29):
// without them it would be no harder than Earth after the first dragon.
// Damage rises slower on purpose: with "highest nearby", a new player next to
// a veteran meets tier 5 monsters.
const DIFF_HEALTH_RATE = 1.15
const DIFF_DAMAGE_RATE = 1.10
const DIFF_MAX_TIER = DIFF_CHAPTER_STAGES.length
const DIFF_TIERS = []
for (let tier = 0; tier <= DIFF_MAX_TIER; tier++) {
  DIFF_TIERS.push({
    health: Math.pow(DIFF_HEALTH_RATE, tier) - 1,
    damage: Math.pow(DIFF_DAMAGE_RATE, tier) - 1
  })
}

let diffBosses = []
let diffLogged = false

function diffReadBosses(event) {
  const ids = []
  event.get('forge:bosses').getObjectIds().forEach(id => ids.push(String(id)))
  diffBosses = ids
  console.info(`[Expedition Guild] Difficulty tiers: ${diffBosses.length} boss types excluded`)
}

// Rhino pitfall (VERIFIED_FORMATS.md): no const inside the try block.
ServerEvents.tags('entity_type', event => {
  try {
    diffReadBosses(event)
  } catch (e) {
    console.error(`[Expedition Guild] Difficulty tiers: could not read forge:bosses: ${e}`)
  }
})

function diffIsWaveMob(entity) {
  const nbt = entity.nbt
  if (!nbt || !nbt.contains('ForgeData')) return false
  const forge = nbt.getCompound('ForgeData')
  return forge.contains('invmodWaveNumber') || forge.contains(DIFF_GATE_OWNER_KEY)
}

function diffShouldScale(entity) {
  if (!entity.isLiving() || entity.isPlayer() || !entity.isMonster()) return false
  const type = String(entity.getType())
  if (diffBosses.includes(type) || DIFF_EXTRA_BOSSES.includes(type)) return false
  const tags = entity.getTags()
  if (DIFF_SKIP_TAGS.some(tag => tags.contains(tag))) return false
  return !diffIsWaveMob(entity)
}

function diffPlayerTier(player) {
  let tier = 0
  DIFF_CHAPTER_STAGES.forEach((stage, i) => {
    if (player.stages.has(stage)) tier = i + 1
  })
  return tier
}

function diffNearbyTier(entity) {
  let tier = 0
  const dimension = String(entity.level.dimension)
  entity.getServer().getPlayers().forEach(player => {
    if (String(player.level.dimension) !== dimension) return
    if (Math.abs(player.getX() - entity.getX()) > DIFF_PLAYER_RANGE) return
    if (Math.abs(player.getZ() - entity.getZ()) > DIFF_PLAYER_RANGE) return
    tier = Math.max(tier, diffPlayerTier(player))
  })
  return Math.min(tier, DIFF_TIERS.length - 1)
}

function diffSavedTier(entity) {
  let tier = -1
  entity.getTags().forEach(tag => {
    const name = String(tag)
    if (name.startsWith(DIFF_TAG_PREFIX)) tier = parseInt(name.substring(DIFF_TAG_PREFIX.length))
  })
  return tier
}

function diffApply(entity, tier, fresh) {
  const bonus = DIFF_TIERS[tier]
  if (!bonus || (bonus.health <= 0 && bonus.damage <= 0)) return
  if (bonus.health > 0) {
    entity.modifyAttribute('minecraft:generic.max_health', DIFF_MODIFIER_ID, bonus.health, 'multiply_base')
    if (fresh) entity.setHealth(entity.getMaxHealth())
  }
  if (bonus.damage > 0) diffApplyDamage(entity, bonus.damage)
}

// Not every monster has attack damage (creepers, ghasts): modifyAttribute
// then throws, and those mobs just keep their damage.
function diffApplyDamage(entity, amount) {
  try {
    entity.modifyAttribute('minecraft:generic.attack_damage', DIFF_MODIFIER_ID, amount, 'multiply_base')
  } catch (e) {
    // no attack damage attribute
  }
}

function diffOnSpawn(entity) {
  const saved = diffSavedTier(entity)
  if (saved >= 0) {
    diffApply(entity, saved, false)
    return
  }
  const tier = diffNearbyTier(entity)
  entity.addTag(DIFF_TAG_PREFIX + tier)
  diffApply(entity, tier, true)
  if (tier > 0 && !diffLogged) {
    diffLogged = true
    console.info(`[Expedition Guild] Difficulty tiers: first scaled spawn ${entity.getType()} at tier ${tier}`)
  }
}

// The filter runs at once (the wave number or gate owner is already in
// ForgeData when the spawned event fires); the change waits one tick so the entity is
// in the level before its health is set.
function diffOnSpawned(entity) {
  if (!diffShouldScale(entity)) return
  entity.getServer().scheduleInTicks(1, () => diffOnSpawnSafe(entity))
}

function diffOnSpawnSafe(entity) {
  try {
    if (entity.isAlive()) diffOnSpawn(entity)
  } catch (e) {
    console.error(`[Expedition Guild] Difficulty tiers error: ${e}`)
  }
}

EntityEvents.spawned(event => {
  try {
    diffOnSpawned(event.entity)
  } catch (e) {
    console.error(`[Expedition Guild] Difficulty tiers spawn check error: ${e}`)
  }
})
