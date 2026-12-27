// Expedition Guild: the Gunner's Ch6 lightning dragonsteel weapons strike back
//
// Two of the three Ch6 lines (Project Maintainer, 2026-12-10) have an on-hit
// effect; the third, 紫電神諭 · 天罰, has its anti-air bonus in
// kubejs/startup_scripts/eg_thunder_marksman.js.
// - 紫電神諭 · 霆鳴 (egsf:thunder_assault): a bullet that hits casts Iron's Chain
//   Lightning at level 5 from the target, every 8 s. "Siege chain" in 12 §2.
// - 紫電神諭 · 雷弦 (iceandfire:dragonbone_bow with EgGear:"thunder_bow"): an
//   arrow that hits calls down a lightning strike on the target, every 6 s:
//   a visual-only bolt (no fire, no damage to anyone else) plus 8 magic
//   damage to the target.
// - 紫電神諭 · 雷弦 is a heavy bow (Project Maintainer, 2026-12-10): its arrows
//   leave with x6 base damage, so a full draw hits for about 80 (Power IV,
//   13.5 before), and a half-drawn shot stays weak, since vanilla scales
//   arrow damage by speed. The price, -15% movement speed in the main hand,
//   is an attribute modifier in forge/ch6_thunder_bow.mcfunction.
// Only for Gunners: anyone else holding the weapon gets no effect (the gun's
// own damage is already cut by eg_weapon_penalty.js).
//
// How a hit is recognised: event.getSource().getActual() is the player, and
// getImmediate() is the projectile, a TaCZ bullet (tacz:bullet) or an arrow
// (minecraft:arrow / minecraft:spectral_arrow). Requiring the projectile keeps
// the spell's own hits (immediate = the player or Iron's entity) from
// triggering another cast. The cooldown is also set before casting.
// The effect runs one tick later and resets the target's invulnerable time:
// the bullet or arrow has just hurt it, and vanilla ignores a second hit in
// the same window.
//
// The cast is the weapon's, not the player's, so eg_weapon_penalty.js must skip
// the Arcanist rule. global.EG_SPELL_EXEMPT around the cast is not enough here:
// onCast only spawns a ChainLightning entity, which does all of its damage in
// later ticks (every 6 ticks a new jump: ChainLightning#tick, javap), when the
// flag is off again, so every hit was cut to 25% with the "wrong class" notice
// (Project Maintainer and a player, 2026-12-13). The player gets a short pass
// for this one spell instead, the same one the 星紋 use (eg_engravings.js).
//
// Sources:
// - Iron's cast: eg_elemental_surge.js surgeIronCast (TargetEntityCastData,
//   CastSource.COMMAND; Chain Lightning needs a target).
//   ChainLightningSpell (irons_spellbooks-1.20.1-3.16.4, javap): max level 10.
// - Lightning: EntityType.LIGHTNING_BOLT.create(level), setVisualOnly(true),
//   moveTo, addFreshEntity (vanilla 1.20.1, Mojang names work in server
//   scripts). damageSources().magic() and attack as in eg_elemental_surge.js.
// - server.scheduleInTicks (kubejs-forge-2001.6.5), as in eg_dragon_finale.js.
// - Heavy arrows: EntityEvents.spawned fires from Forge's EntityJoinLevelEvent,
//   after BowItem#releaseUsing has added Power to the base damage, so the
//   multiplier covers it. AbstractArrow getBaseDamage / setBaseDamage and
//   getOwner (vanilla 1.20.1). The event also fires when a chunk with an old
//   arrow loads, so each arrow is tagged once and never multiplied again.
//   First use: confirm in game.

const THUNDER_GEAR_TAG = /EgGear:"([^"]+)"/
const THUNDER_GUN_TAG = /GunId:"([^"]+)"/
const THUNDER_SPELLS = Java.loadClass('io.redspace.ironsspellbooks.api.registry.SpellRegistry')
const THUNDER_MAGIC = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
const THUNDER_SOURCE = Java.loadClass('io.redspace.ironsspellbooks.api.spells.CastSource')
const THUNDER_TARGET = Java.loadClass('io.redspace.ironsspellbooks.capabilities.magic.TargetEntityCastData')
const THUNDER_ENTITY_TYPE = Java.loadClass('net.minecraft.world.entity.EntityType')
const THUNDER_VEC3 = Java.loadClass('net.minecraft.world.phys.Vec3')

const THUNDER_ASSAULT = { gun: 'egsf:thunder_assault', spell: 'irons_spellbooks:chain_lightning', level: 5, cooldownMs: 8000, passMs: 5000 }
const THUNDER_BOW = { gear: 'thunder_bow', damage: 8, cooldownMs: 6000, arrowMultiplier: 6, heavyTag: 'eg_thunder_heavy' }
const THUNDER_ARROWS = ['minecraft:arrow', 'minecraft:spectral_arrow']

const thunderLast = {}

function thunderReady(player, kind, cooldownMs) {
  const key = String(player.getStringUuid()) + kind
  const now = Date.now()
  if (thunderLast[key] && now - thunderLast[key] < cooldownMs) return false
  thunderLast[key] = now
  return true
}

function thunderMatch(stack, regex) {
  const nbt = stack.nbt
  if (!nbt) return null
  const m = regex.exec(String(nbt))
  return m ? m[1] : null
}

function thunderChain(player, target) {
  const spell = THUNDER_SPELLS['getSpell(java.lang.String)'](THUNDER_ASSAULT.spell)
  const magic = THUNDER_MAGIC.getPlayerMagicData(player)
  global.EG_ENGRAVING.allowSpell(player, THUNDER_ASSAULT.spell, THUNDER_ASSAULT.passMs)
  try {
    target.invulnerableTime = 0
    magic.setAdditionalCastData(new THUNDER_TARGET(target))
    spell.onCast(player.level, THUNDER_ASSAULT.level, player, THUNDER_SOURCE.COMMAND, magic)
  } finally {
    magic.resetAdditionalCastData()
  }
}

// The bolt falls where the target was hit, even if the arrow killed it: the
// heavy arrows (x6) kill most mobs outright, and checking isAlive() first
// left no lightning at all (Project Maintainer, in game, 2026-12-10).
function thunderStrike(player, target, level, x, y, z) {
  const bolt = THUNDER_ENTITY_TYPE.LIGHTNING_BOLT.create(level)
  bolt.setVisualOnly(true)
  // One Vec3 argument: moveTo(x, y, z) is ambiguous to Rhino, which sees
  // several Entity methods taking three numbers (Project Maintainer's log,
  // 2026-12-10). Entity#moveTo(Vec3), vanilla 1.20.1.
  bolt.moveTo(new THUNDER_VEC3(x, y, z))
  level.addFreshEntity(bolt)
  if (!target.isAlive()) return
  target.invulnerableTime = 0
  target.attack(player.damageSources().magic(), THUNDER_BOW.damage)
}

function thunderOnHurt(event) {
  const source = event.getSource()
  const player = source.getActual()
  if (!player || !player.isPlayer()) return
  const target = event.getEntity()
  if (target === player) return
  const projectile = source.getImmediate()
  if (!projectile || projectile === player) return
  if (!player.stages.has('eg.class.gunner')) return
  const kind = String(projectile.getType())
  const hand = player.getMainHandItem()
  // Declared here, not inside the arrow branch: Rhino throws "redeclaration
  // of var" on the second hit for a const in a block of a function that also
  // holds a closure (Project Maintainer's log, 2026-12-10).
  const off = player.getOffHandItem()
  const server = player.getServer()

  if (kind === 'tacz:bullet') {
    if (thunderMatch(hand, THUNDER_GUN_TAG) !== THUNDER_ASSAULT.gun) return
    // A 星紋 replaces the weapon's own effect (eg_engravings.js).
    if (global.EG_ENGRAVING.of(hand)) return
    if (!thunderReady(player, 'assault', THUNDER_ASSAULT.cooldownMs)) return
    server.scheduleInTicks(1, () => {
      try {
        if (target.isAlive()) thunderChain(player, target)
      } catch (e) {
        console.error(`[Expedition Guild] thunder assault failed: ${e}`)
      }
    })
    return
  }

  if (THUNDER_ARROWS.indexOf(kind) >= 0) {
    if (thunderMatch(hand, THUNDER_GEAR_TAG) !== THUNDER_BOW.gear && thunderMatch(off, THUNDER_GEAR_TAG) !== THUNDER_BOW.gear) return
    if (global.EG_ENGRAVING.of(thunderMatch(hand, THUNDER_GEAR_TAG) === THUNDER_BOW.gear ? hand : off)) return
    if (!thunderReady(player, 'bow', THUNDER_BOW.cooldownMs)) return
    thunderScheduleStrike(server, player, target)
  }
}

function thunderScheduleStrike(server, player, target) {
  const level = target.level
  const x = target.x
  const y = target.y
  const z = target.z
  server.scheduleInTicks(1, () => {
    try {
      thunderStrike(player, target, level, x, y, z)
    } catch (e) {
      console.error(`[Expedition Guild] thunder bow failed: ${e}`)
    }
  })
}

EntityEvents.hurt(event => {
  try {
    thunderOnHurt(event)
  } catch (e) {
    console.error(`[Expedition Guild] thunder weapons failed: ${e}`)
  }
})

function thunderHeavyArrow(arrow) {
  if (arrow.getTags().contains(THUNDER_BOW.heavyTag)) return
  arrow.addTag(THUNDER_BOW.heavyTag)
  const owner = arrow.getOwner()
  if (!owner || !owner.isPlayer() || !owner.stages.has('eg.class.gunner')) return
  if (thunderMatch(owner.getMainHandItem(), THUNDER_GEAR_TAG) !== THUNDER_BOW.gear &&
      thunderMatch(owner.getOffHandItem(), THUNDER_GEAR_TAG) !== THUNDER_BOW.gear) return
  arrow.setBaseDamage(arrow.getBaseDamage() * THUNDER_BOW.arrowMultiplier)
  thunderSeen(arrow)
}

// Tells everybody near what they will see and hear: client_scripts/
// eg_thunder_arrow.js. Vanilla marks an arrow of a full draw as critical.
function thunderSeen(arrow) {
  const way = arrow.getDeltaMovement()
  const long = Math.max(0.001, way.length())
  const data = { id: arrow.getId(), full: arrow.isCritArrow(), x: arrow.getX(), y: arrow.getY(), z: arrow.getZ(), dx: way.x() / long, dy: way.y() / long, dz: way.z() / long }
  arrow.level.getPlayers().forEach(player => { if (player.distanceToSqr(arrow) < 96 * 96) player.sendData('egsf_thunder_arrow', data) })
}

THUNDER_ARROWS.forEach(type => {
  EntityEvents.spawned(type, event => {
    try {
      thunderHeavyArrow(event.getEntity())
    } catch (e) {
      console.error(`[Expedition Guild] thunder heavy arrow failed: ${e}`)
    }
  })
})
