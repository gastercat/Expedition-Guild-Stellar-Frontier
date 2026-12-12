// Expedition Guild: the two Ch6 boss spells (effects)
//
// Registered in kubejs/startup_scripts/eg_boss_spells.js. Tuned with a probe
// the Project Maintainer tried in game on 2026-12-13.
// P = the caster's spell power (global.egBossSpellPower).
// - 焚城: 6 flame pillars, 2 blocks apart and 2 ticks after each other, along
//   the caster's view. 24 x P once per mob, and 烈焰詛咒 (armor -20%) for 8 s.
// - 震獄: 12 x P to everything within 8 blocks, throws it up and away and
//   slows it for 3 s. Bosses only take the damage.
// Only hostile mobs (surgeIsHostile, eg_elemental_surge.js) are hit; no block
// is changed. The damage is indirect magic with the caster as the attacker:
// it ignores armor and fire immunity, and the kill counts for the caster.
//
// The pillars, flying blocks and screen shake are Cataclysm's entities
// (L_Enders_Cataclysm-3.31, javap), used for their looks only:
// - Flame_Strike_Entity(level, x, y, z, yaw, duration, wait, warmup, radius,
//   damage, hpDamage, soul, owner). Even at 0 damage it hits every half second
//   and stacks 烈焰詛咒, and it explodes at the end of its duration. So its
//   hits are cancelled below, and it is removed long before it ends.
// - Cm_Falling_Block_Entity(level, x, y, z, state, ticks) never becomes a
//   block again. ScreenShake_Entity.ScreenShake(level, pos, radius, magnitude,
//   duration, fade).
// KubeJS 2001.6.5: EntityEvents.hurt (source.immediate) and
// EntityEvents.spawned can be cancelled; level.getEntitiesWithin and AABB as
// in eg_elemental_surge.js. event.cancel() throws EventExit, so it stays
// outside try.

const BOSP_FLAME = Java.loadClass('com.github.L_Ender.cataclysm.entity.effect.Flame_Strike_Entity')
const BOSP_DEBRIS = Java.loadClass('com.github.L_Ender.cataclysm.entity.effect.Cm_Falling_Block_Entity')
const BOSP_SHAKE = Java.loadClass('com.github.L_Ender.cataclysm.entity.effect.ScreenShake_Entity')
const BOSP_VEC3 = Java.loadClass('net.minecraft.world.phys.Vec3')
const BOSP_POS = Java.loadClass('net.minecraft.core.BlockPos')
const BOSP_TAU = 6.283185 // Math.PI is undefined in this Rhino
const BOSP_VISUAL_TAG = 'egsf_spell_visual'
const BOSP_BURN = { pillars: 6, first: 2, spacing: 2, stepTicks: 2, radius: 1.5, lifeTicks: 16, curseTicks: 160 }
const BOSP_QUAKE = { radius: 8, lift: 0.65, push: 0.75, slowTicks: 60, rings: [2.5, 5, 7.5] }
// Mobs this big are not thrown around either (health of a small boss).
const BOSP_BOSS_HEALTH = 150

function bospLater(player, ticks, action) {
  player.getServer().scheduleInTicks(ticks, () => {
    try {
      action()
    } catch (e) {
      console.error(`[Expedition Guild] Boss spell error: ${e}`)
    }
  })
}

function bospCommand(level, x, y, z, command) {
  level.getServer().runCommandSilent(`execute in ${level.dimension} positioned ${x.toFixed(2)} ${y.toFixed(2)} ${z.toFixed(2)} run ${command}`)
}

// The floor at (x, z), at most 3 blocks above or below y.
function bospFloor(level, x, y, z) {
  for (let d = 3; d >= -3; d--) {
    let pos = new BOSP_POS(Math.floor(x), Math.floor(y) + d - 1, Math.floor(z))
    if (!level.getBlockState(pos).getCollisionShape(level, pos).isEmpty()) return pos.getY() + 1
  }
  return y
}

function bospHostiles(player, x, y, z, range) {
  const found = []
  player.level.getEntitiesWithin(AABB.of(x - range, y - 3, z - range, x + range, y + 4, z + range)).forEach(mob => {
    if (surgeIsHostile(mob)) found.push(mob)
  })
  return found
}

function bospHurt(player, mob, spell, power) {
  mob.attack(player.damageSources().indirectMagic(player, player), spell.damage * power * global.egSpellChapter(player, spell.id))
}

function bospIsBoss(mob) {
  return mob.getMaxHealth() >= BOSP_BOSS_HEALTH || SURGE_EXTRA_HOSTILE.includes(String(mob.getType()))
}

// ---- 焚城
function bospPillar(player, from, dirX, dirZ, index, power, hit) {
  const level = player.level
  const distance = BOSP_BURN.first + index * BOSP_BURN.spacing
  const x = from.x() + dirX * distance
  const z = from.z() + dirZ * distance
  const y = bospFloor(level, x, from.y(), z)
  const flame = new BOSP_FLAME(level, x, y, z, 0, 200, 0, 0, BOSP_BURN.radius, 0, 0, false, player)
  level.addFreshEntity(flame)
  // after it joined the world: see the spawned handler
  flame.addTag(BOSP_VISUAL_TAG)
  bospLater(player, BOSP_BURN.lifeTicks, () => flame.discard())
  bospCommand(level, x, y, z, 'playsound cataclysm:flame_burst player @a[distance=..32] ~ ~ ~ 0.7 1.1')
  bospHostiles(player, x, y, z, BOSP_BURN.radius + 0.5).forEach(mob => {
    const id = String(mob.getStringUuid())
    if (hit[id]) return
    hit[id] = true
    bospHurt(player, mob, global.EG_BOSS_SPELLS.burn, power)
    mob.potionEffects.add('cataclysm:blazing_brand', BOSP_BURN.curseTicks, 0, false, true)
  })
}

function bospBurn(player) {
  const look = player.getLookAngle()
  const length = Math.sqrt(look.x() * look.x() + look.z() * look.z()) || 1
  const dirX = look.x() / length
  const dirZ = look.z() / length
  const from = player.position()
  const power = global.egBossSpellPower(player, true)
  const hit = {}
  for (let i = 0; i < BOSP_BURN.pillars; i++) bospPillarLater(player, from, dirX, dirZ, i, power, hit)
}

function bospPillarLater(player, from, dirX, dirZ, index, power, hit) {
  bospLater(player, 1 + index * BOSP_BURN.stepTicks, () => bospPillar(player, from, dirX, dirZ, index, power, hit))
}

// ---- 震獄
function bospDebris(level, x, y, z) {
  const top = bospFloor(level, x, y, z)
  const state = level.getBlockState(new BOSP_POS(Math.floor(x), top - 1, Math.floor(z)))
  if (state.isAir()) return
  const block = new BOSP_DEBRIS(level, x, top + 0.1, z, state, 10)
  block.setDeltaMovement(new BOSP_VEC3(0, 0.22 + Math.random() * 0.12, 0))
  level.addFreshEntity(block)
}

function bospRing(level, center, radius) {
  const count = Math.round(radius * 4)
  for (let i = 0; i < count; i++) {
    bospDebris(level, center.x() + Math.cos(BOSP_TAU * i / count) * radius, center.y(), center.z() + Math.sin(BOSP_TAU * i / count) * radius)
  }
}

function bospQuake(player) {
  const level = player.level
  const center = player.position()
  const power = global.egBossSpellPower(player, false)
  BOSP_SHAKE.ScreenShake(level, center, 16, 0.12, 8, 12)
  bospCommand(level, center.x(), center.y(), center.z(), 'playsound cataclysm:monstrosityland player @a[distance=..32] ~ ~ ~ 1 1')
  bospCommand(level, center.x(), center.y(), center.z(), 'particle minecraft:lava ~ ~0.3 ~ 3 0.2 3 0 60 force')
  BOSP_QUAKE.rings.forEach((radius, i) => bospLater(player, 1 + i * 2, () => bospRing(level, center, radius)))
  bospHostiles(player, center.x(), center.y(), center.z(), BOSP_QUAKE.radius).forEach(mob => {
    const dx = mob.getX() - center.x()
    const dz = mob.getZ() - center.z()
    const distance = Math.sqrt(dx * dx + dz * dz)
    if (distance > BOSP_QUAKE.radius) return
    bospHurt(player, mob, global.EG_BOSS_SPELLS.quake, power)
    if (bospIsBoss(mob)) return
    // after the damage: its knockback would replace this
    mob.setDeltaMovement(new BOSP_VEC3(dx / (distance || 1) * BOSP_QUAKE.push, BOSP_QUAKE.lift, dz / (distance || 1) * BOSP_QUAKE.push))
    mob.hurtMarked = true
    mob.potionEffects.add('minecraft:slowness', BOSP_QUAKE.slowTicks, 2, false, true)
  })
}

global.egBurningCity = player => bospBurn(player)
global.egHellQuake = player => bospQuake(player)

// The pillars are only for looks.
EntityEvents.hurt(event => {
  const direct = event.source.immediate
  if (direct && direct.getTags().contains(BOSP_VISUAL_TAG)) event.cancel()
})

// A pillar only has the tag while joining the world when it was saved with its
// chunk (server stopped mid-spell). It would explode later, so it stays out.
EntityEvents.spawned('cataclysm:flame_strike', event => {
  if (event.entity.getTags().contains(BOSP_VISUAL_TAG)) event.cancel()
})
