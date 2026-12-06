// Expedition Guild: Chapter 4 boss, the Dead King leads the Nexus siege
//
// When the first invader of wave DK_WAVE (or later) spawns, Iron's Spells'
// Dead King is summoned on the ground near that invader. It fights with its
// own AI and boss bar; it is not part of the invasion. One Dead King per
// invasion, reset the same way as the Ch5 dragon (eg_dragon_finale.js): an
// invader from an earlier wave appears, or a player opens an idle Nexus.
//
// Only while the guild is still in Ch4: the Dead King is summoned only if a
// player within DK_PLAYER_RANGE of the invader does not have DK_DONE_STAGE,
// which 守住 Nexus gives. Ch5's invasion (everyone already has the stage)
// therefore only gets the dragon.
//
// The Dead King brings DK_GUNNERS Creeper Gunners (Creeper Artillery, the
// project maintainer's own mod) as its artillery. They fire carrier payloads at
// players from 12-50 blocks; mod defaults do not break blocks or set fire.
//
// Sources:
// - Wave number: Invasion-Mod (Fork) 4.6.0 writes invmodWaveNumber into the
//   mob's Forge persistent data (com/invasion/nexus/spawns/IMWaveSpawner),
//   read through entity.nbt ForgeData (confirmed in game 2026-11-30, see
//   eg_dragon_finale.js).
// - irons_spellbooks:dead_king, Iron's Spells 'n Spellbooks 1.20.1-3.16.4
//   (entity/mobs/dead_king_boss/DeadKingBoss, in forge:bosses). Default max
//   health 500, armor 15, attack damage 10 (DeadKingBoss#prepareAttributes).
//   500 was far too little for a group in RC (2026-12-06), so its max health
//   is raised to DK_HEALTH with LivingEntity.modifyAttribute (KubeJS, used on
//   players in eg_classes.js; VERIFIED_FORMATS.md) one tick after it spawns.
//   Above 1024 needs AttributeFix, as for the dragon.
// - level.getEntitiesWithin(box.inflate(r)), entity.isPlayer(), player.stages
//   as in eg_vanguard_war_cry.js / eg_gunner_threat.js.
// - creeper_artillery:creeper_gunner, Creeper Artillery 0.3.4-alpha
//   (registry/CAModEntities, entity/CreeperGunnerEntity: targets players,
//   config creeper_gunner.break_blocks / set_fire default false). Summoned on a
//   dedicated server 2026-12-04 without errors.
// - "positioned over motion_blocking" (vanilla 1.19.4+), as for the dragon.
//
// KubeJS server scripts share one scope, so every name here starts with dk /
// DK_ to avoid clashing with eg_dragon_finale.js.

const DK_WAVE = 5
const DK_PLAYER_RANGE = 96 // blocks around the invader that count as "at the siege"
const DK_DONE_STAGE = 'eg.chapter.4.first_defense'
const DK_FLAG = 'egDeadKingSummoned'
const DK_TAG = 'eg_ch4_dead_king'
const DK_GUNNER_TAG = 'eg_ch4_dead_king_gunner'
const DK_HEALTH = 3000
const DK_HEALTH_ID = 'eg_dead_king_health' // KubeJS derives the modifier UUID from this
const DK_GUNNERS = 3 // Creeper Gunners escorting the Dead King
const DK_GUNNER_OFFSETS = [[6, 0], [-6, 0], [0, 6]] // blocks from the Dead King, one per gunner
let dkLogged = false

function dkWaveOf(entity) {
  const nbt = entity.nbt
  if (!nbt || !nbt.contains('ForgeData')) return 0
  const forge = nbt.getCompound('ForgeData')
  return forge.contains('invmodWaveNumber') ? forge.getInt('invmodWaveNumber') : 0
}

// true if someone near the invader has not finished Ch4 yet
function dkGuildInCh4(entity) {
  let found = false
  entity.level.getEntitiesWithin(entity.getBoundingBox().inflate(DK_PLAYER_RANGE)).forEach(other => {
    if (!found && other.isPlayer() && !other.stages.has(DK_DONE_STAGE)) found = true
  })
  return found
}

function dkSummon(server, dimension, pos) {
  const nbt = `{PersistenceRequired:1b,Tags:["${DK_TAG}"]}`
  const command = `execute in ${dimension} positioned ${pos.x}.5 ${pos.y} ${pos.z}.5 ` +
    `positioned over motion_blocking run summon irons_spellbooks:dead_king ~ ~ ~ ${nbt}`
  // runCommand (not Silent) so a failing summon shows up in the log
  server.runCommand(command)
  const gunnerNbt = `{PersistenceRequired:1b,Tags:["${DK_GUNNER_TAG}"]}`
  for (let i = 0; i < DK_GUNNERS; i++) {
    let offset = DK_GUNNER_OFFSETS[i % DK_GUNNER_OFFSETS.length]
    server.runCommand(`execute in ${dimension} positioned ${pos.x + offset[0]}.5 ${pos.y} ${pos.z + offset[1]}.5 ` +
      `positioned over motion_blocking run summon creeper_artillery:creeper_gunner ~ ~ ~ ${gunnerNbt}`)
  }
  server.tell('§5[公會警報] 入侵軍的指揮官現身了：死者之王，還帶著苦力怕砲兵。擊倒它，防線才算守住！')
  console.info(`[Expedition Guild] Dead King summoned: ${command}`)
}

function dkOnInvader(entity) {
  const wave = dkWaveOf(entity)
  if (wave <= 0) return
  const server = entity.getServer()
  const flags = server.persistentData
  if (wave < DK_WAVE) {
    if (flags.getBoolean(DK_FLAG)) flags.putBoolean(DK_FLAG, false)
    return
  }
  if (flags.getBoolean(DK_FLAG)) return
  if (!dkGuildInCh4(entity)) {
    if (!dkLogged) {
      dkLogged = true
      console.info('[Expedition Guild] Wave 5 reached, but everyone nearby has finished Ch4: no Dead King')
    }
    return
  }
  flags.putBoolean(DK_FLAG, true)

  const dimension = String(entity.level.dimension)
  const pos = { x: Math.floor(entity.getX()), y: Math.floor(entity.getY()), z: Math.floor(entity.getZ()) }
  // summon a moment later, outside the entity-join event
  server.scheduleInTicks(20, () => dkSummon(server, dimension, pos))
}

function dkOnNexusOpened(event) {
  if (String(event.block.properties.lit) !== 'false') return
  const flags = event.server.persistentData
  if (flags.getBoolean(DK_FLAG)) {
    flags.putBoolean(DK_FLAG, false)
    console.info('[Expedition Guild] Idle Nexus opened: Dead King can be summoned again')
  }
}

function dkRaiseHealth(entity) {
  const extra = DK_HEALTH - entity.getMaxHealth()
  if (extra <= 0) return
  entity.modifyAttribute('minecraft:generic.max_health', DK_HEALTH_ID, extra, 'addition')
  entity.setHealth(entity.getMaxHealth())
  console.info(`[Expedition Guild] Dead King health: ${entity.getHealth()} / ${entity.getMaxHealth()}`)
}

function dkOnSpawned(entity) {
  if (!entity.isLiving()) return
  if (String(entity.type) === 'irons_spellbooks:dead_king') {
    if (entity.getTags().contains(DK_TAG)) entity.getServer().scheduleInTicks(1, () => dkRaiseHealth(entity))
    return
  }
  dkOnInvader(entity)
}

// Rhino pitfall (VERIFIED_FORMATS.md): keep logic in plain functions and only
// wrap the call in try/catch.
BlockEvents.rightClicked('invmod:nexus_core', event => {
  try {
    dkOnNexusOpened(event)
  } catch (e) {
    console.error(`[Expedition Guild] Dead King Nexus check error: ${e}`)
  }
})

EntityEvents.spawned(event => {
  try {
    dkOnSpawned(event.entity)
  } catch (e) {
    console.error(`[Expedition Guild] Dead King error: ${e}`)
  }
})
