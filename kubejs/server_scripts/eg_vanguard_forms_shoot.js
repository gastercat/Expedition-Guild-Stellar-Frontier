// Expedition Guild: PROBE, the heavy crossbow's bolts
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵. Test branch only, not to
// be merged. The last extra form, with a placeholder look: this is to find out
// how shooting feels before the model is made (Project Maintainer, 2026-12-19).
//
// - Left click: one heavy bolt, SB_RANGE blocks at most, then it is gone. Slow:
//   one for every swing of 0.8 attack speed, the same panel DPS as the others.
// - Right click: after the wind-up, a bolt that nails one mob to the ground.
//   Charge makes it hit harder and hold longer, and is spent only if it hits.
//   Bosses take the damage but are never held.
// It must not become a second gun: short range, one target, no aiming down.
//
// The bolt is a vanilla arrow, so it flies, draws and meets walls like one. Its
// hit is taken over (startup_scripts/eg_vanguard_forms_shoot.js) and dealt as
// the player's own melee damage: an arrow's damage would grow with speed and
// count as a projectile, which some mobs shrug off.
//
// The click comes from client_scripts/eg_vanguard_forms_shoot.js. The client
// only says "now"; weapon, speed and direction are read here.
//
// Sources: Projectile#shoot, setOwner, Entity#setNoGravity/addTag/getTags/
// discard, EnchantmentHelper.getDamageBonus(stack, mobType) are vanilla 1.20.1;
// PartEntity#getParent is Forge; level.createEntity is LevelKJS. First use:
// confirm in game.

const SB_WEAPON = 'egsf:triform_crossbow'
const SB_TAG = 'egsf_bolt'
const SB_RANGE = 10
const SB_SPEED = 2.5               // blocks a tick
const SB_STUCK_TICKS = 40          // how long one stays in a wall
const SB_EARLY = 2                 // ticks a click may come early, for lag
const SK_PIN = { cooldown: 12 * 20, damage: 1.2, perCharge: 0.3, ticks: 40, perChargeTicks: 10 }
const SB_PIN_ID = 'eg_triform_pin'
const SB_ENCHANTS = Java.loadClass('net.minecraft.world.item.enchantment.EnchantmentHelper')

const sbBolts = {}                 // arrow uuid -> { player, pin, x, y, z }
const sbPins = {}                  // mob uuid -> { mob, until }

// ---- shooting
function sbHolds(player) {
  return player.isAlive() && !player.isSpectator() && String(player.getMainHandItem().getId()) === SB_WEAPON
}

function sbShoot(player) {
  const state = vfStateOf(player)
  const now = player.getServer().getTickCount()
  if (!sbHolds(player) || state.busy > now) return
  const wait = 20 / player.getAttributeTotalValue('minecraft:generic.attack_speed')
  if (state.shotAt !== undefined && now - state.shotAt < wait - SB_EARLY) return
  state.shotAt = now
  player.resetAttackStrengthTicker()
  player.damageHeldItem('main_hand', 1)
  skTell(player, 'shot')
  bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound minecraft:item.crossbow.shoot player @a[distance=..24] ~ ~ ~ 1 0.75')
  sbFire(player, false)
}

function sbFire(player, pin) {
  const look = player.getLookAngle()
  const from = { player: player, pin: pin, x: player.getX(), y: player.getEyeY() - 0.1, z: player.getZ() }
  // an arrow that starts inside a mob misses it
  const close = sbTouching(player, from)
  if (close) return sbStrike(from, close)
  const bolt = player.level.createEntity('minecraft:arrow')
  bolt.setPos(from.x, from.y, from.z)
  bolt.setOwner(player)
  bolt.setNoGravity(true)
  bolt.addTag(SB_TAG)
  bolt.shoot(look.x(), look.y(), look.z(), SB_SPEED, 0)
  sbBolts[String(bolt.getStringUuid())] = from
  player.level.addFreshEntity(bolt)
  const flight = Math.ceil(SB_RANGE / SB_SPEED)
  for (let t = 0; t < flight; t++) sbTrailLater(player, from, look, bolt, t)
  bospLater(player, flight, () => sbSpent(bolt, from))
  bospLater(player, flight + SB_STUCK_TICKS, () => sbForget(bolt))
}

function sbTouching(player, from) {
  let found = null
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(0.5)).forEach(mob => {
    if (sbMayHit(player, mob) && mob.getBoundingBox().inflate(0.3).contains(from.x, from.y, from.z)) found = mob
  })
  return found
}

// Out of range: gone in the air, but a bolt in a wall stays a moment.
function sbSpent(bolt, from) {
  if (bolt.isRemoved()) return sbForget(bolt)
  const flown = Math.abs(bolt.getX() - from.x) + Math.abs(bolt.getY() - from.y) + Math.abs(bolt.getZ() - from.z)
  if (flown < SB_RANGE - 1) return
  bospCommand(bolt.level, bolt.getX(), bolt.getY(), bolt.getZ(), 'particle minecraft:soul_fire_flame ~ ~ ~ 0.05 0.05 0.05 0.02 4 force')
  sbForget(bolt)
}

function sbForget(bolt) {
  delete sbBolts[String(bolt.getStringUuid())]
  if (!bolt.isRemoved()) bolt.discard()
}

function sbTrailLater(player, from, look, bolt, tick) {
  bospLater(player, tick, () => {
    if (tick === 0 || !bolt.isRemoved()) sbTrail(bolt.level, from, look, tick)
  })
}

function sbTrail(level, from, look, tick) {
  for (let i = 0; i < 5; i++) {
    let far = 0.8 + (tick + i / 5) * SB_SPEED
    bospCommand(level, from.x + look.x() * far, from.y + look.y() * far, from.z + look.z() * far, from.pin ? 'particle minecraft:soul_fire_flame ~ ~ ~ 0.06 0.06 0.06 0.01 3 force' : `particle minecraft:dust ${SK_SOUL} 0.7 ~ ~ ~ 0 0 0 0 1 force`)
  }
}

// ---- hitting
// Not players, pets and the like: the bolt flies past them.
function sbMayHit(player, entity) {
  if (entity.isPlayer() || entity.getId() === player.getId()) return false
  if (typeof entity.getOwnerUUID === 'function' && entity.getOwnerUUID()) return false
  return entity.isAlive() && (entity.isLiving() || typeof entity.getParent === 'function')
}

// Returns true when the arrow's own hit must not happen. Also runs for every
// other projectile, and on the client, where the tag is not known.
function sbImpact(projectile, hit) {
  if (!projectile.getTags().contains(SB_TAG)) return false
  if (typeof hit.getEntity !== 'function') return false
  const from = sbBolts[String(projectile.getStringUuid())]
  if (!from) {
    projectile.discard()
    return true
  }
  if (!sbMayHit(from.player, hit.getEntity())) return true
  sbForget(projectile)
  sbStrike(from, hit.getEntity())
  return true
}

// entity can be a part of a dragon; the mob itself is its parent.
function sbStrike(from, entity) {
  const player = from.player
  const mob = entity.isLiving() ? entity : entity.getParent()
  const charge = from.pin ? skCharge(player) : 0
  const factor = from.pin ? SK_PIN.damage + SK_PIN.perCharge * charge : 1
  const held = player.getMainHandItem()
  const sharp = mob && mob.isLiving() ? SB_ENCHANTS.getDamageBonus(held, mob.getMobType()) : 0
  entity.invulnerableTime = 0
  entity.attack(player.damageSources().playerAttack(player), (player.getAttributeTotalValue('minecraft:generic.attack_damage') + sharp) * factor)
  const y = entity.getY() + entity.getBbHeight() / 2
  bospCommand(player.level, entity.getX(), y, entity.getZ(), `particle minecraft:soul_fire_flame ~ ~ ~ 0.2 0.3 0.2 0.04 ${from.pin ? 20 : 6} force`)
  bospCommand(player.level, entity.getX(), y, entity.getZ(), 'playsound minecraft:item.trident.hit player @a[distance=..24] ~ ~ ~ 1 0.8')
  if (from.pin && mob && mob.isLiving()) sbNail(player, mob, charge)
}

// ---- the pin
function sbPin(player) {
  if (vfStateOf(player).busy > player.getServer().getTickCount()) return
  bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound minecraft:item.crossbow.loading_end player @a[distance=..24] ~ ~ ~ 1.2 0.6')
  skCast(player, SB_WEAPON, 'pin', SK_PIN.cooldown, () => {
    bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound minecraft:item.crossbow.shoot player @a[distance=..24] ~ ~ ~ 1.4 0.5')
    vfShowCharge(player, '釘箭射出')
    sbFire(player, true)
  })
}

function sbNail(player, mob, charge) {
  skSetCharge(player, 0)
  if (!mob.isAlive()) return vfShowCharge(player, '一箭斃命')
  if (bospIsBoss(mob)) return vfShowCharge(player, `釘箭命中（頭目釘不住），用掉 ${charge} 格充能`)
  const ticks = SK_PIN.ticks + SK_PIN.perChargeTicks * charge
  const uuid = String(mob.getStringUuid())
  sbFree(mob)
  mob.modifyAttribute('minecraft:generic.movement_speed', SB_PIN_ID, -1, 'multiply_total')
  mob.modifyAttribute('minecraft:generic.knockback_resistance', SB_PIN_ID, 1, 'addition')
  sbPins[uuid] = { mob: mob, until: player.getServer().getTickCount() + ticks }
  bospCommand(player.level, mob.getX(), mob.getY(), mob.getZ(), 'playsound minecraft:block.chain.place player @a[distance=..24] ~ ~ ~ 1.4 0.6')
  bospCommand(player.level, mob.getX(), mob.getY(), mob.getZ(), 'playsound minecraft:item.trident.hit_ground player @a[distance=..24] ~ ~ ~ 1 0.6')
  vfShowCharge(player, `釘住 ${(ticks / 20).toFixed(1)} 秒`)
}

function sbFree(mob) {
  delete sbPins[String(mob.getStringUuid())]
  mob.removeAttribute('minecraft:generic.movement_speed', SB_PIN_ID)
  mob.removeAttribute('minecraft:generic.knockback_resistance', SB_PIN_ID)
}

// Speed alone does not stop a jump, a leap or a shove.
function sbHoldPins(server) {
  const now = server.getTickCount()
  Object.keys(sbPins).forEach(uuid => {
    const pin = sbPins[uuid]
    if (pin.mob.isRemoved() || !pin.mob.isAlive()) {
      delete sbPins[uuid]
      return
    }
    if (pin.until <= now) return sbFree(pin.mob)
    pin.mob.setDeltaMovement(new EN_VEC3(0, Math.min(0, pin.mob.getDeltaMovement().y()), 0))
    if (now % 5 === 0) sbPinRing(pin.mob)
  })
}

function sbPinRing(mob) {
  const wide = mob.getBbWidth() / 2 + 0.25
  for (let i = 0; i < 8; i++) {
    let angle = i * 0.785398
    bospCommand(mob.level, mob.getX() + Math.cos(angle) * wide, mob.getY() + 0.1, mob.getZ() + Math.sin(angle) * wide, `particle minecraft:dust ${SK_SOUL} 1 ~ ~ ~ 0 0 0 0 1 force`)
  }
}

// ---- events
global.EG_FORM_BOLT = (projectile, hit) => {
  try {
    return sbImpact(projectile, hit)
  } catch (e) {
    console.error(`[eg_vanguard_forms_shoot] hit: ${e}`)
    return false
  }
}

NetworkEvents.dataReceived('egsf_triform_shoot', event => skGuard('shoot', () => sbShoot(event.player)))
ItemEvents.rightClicked(SB_WEAPON, event => skGuard('pin', () => skUse(event.player, sbPin)))
ServerEvents.tick(event => skGuard('pins', () => sbHoldPins(event.server)))
