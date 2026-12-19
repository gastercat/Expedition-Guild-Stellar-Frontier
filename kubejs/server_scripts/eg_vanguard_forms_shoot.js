// Expedition Guild: PROBE, the heavy crossbow's bolts
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵. Test branch only, not to
// be merged. The last extra form, with the Chapter 6 machine's lava in its
// bolts. High damage with a blast (Project Maintainer, 2026-12-20).
//
// - Left click: one heavy bolt, SB_RANGE blocks at most, that bursts where it
//   lands: the mob it hits takes the full damage, the others near it a share.
//   Slow, one every 2 seconds (0.5 attack speed), so its panel DPS on one mob
//   is that of the other forms.
// - Right click: after the wind-up, a bolt that nails one mob to the ground and
//   goes off SK_PIN.fuse ticks later. Charge makes that blast harder and wider,
//   and is spent only if the bolt hits. Bosses are not held, but it goes off.
// The blasts are ours, not vanilla explosions: no blocks, no players, no pets.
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
const SB_BLAST = { radius: 3, share: 0.5 }
const SB_LAVA = '1 0.42 0.12'
const SB_EARLY = 2                 // ticks a click may come early, for lag
// hit: the bolt itself. The blast: damage for all it reaches, more per charge.
const SK_PIN = { cooldown: 12 * 20, hit: 0.4, fuse: 30, blast: 0.6, perCharge: 0.22, radius: 3, perChargeRadius: 0.3 }
const SB_PIN_ID = 'eg_triform_pin'
const SB_ENCHANTS = Java.loadClass('net.minecraft.world.item.enchantment.EnchantmentHelper')

const sbBolts = {}                 // arrow uuid -> { player, pin, x, y, z }
const sbPins = {}                  // mob uuid -> { mob, until }, held until the bolt goes off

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
}

function sbTouching(player, from) {
  let found = null
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(0.5)).forEach(mob => {
    if (sbMayHit(player, mob) && mob.getBoundingBox().inflate(0.3).contains(from.x, from.y, from.z)) found = mob
  })
  return found
}

// Out of range it goes off in the air. One in a wall did so when it hit.
function sbSpent(bolt, from) {
  if (!bolt.isRemoved()) sbLand(from, bolt)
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
    bospCommand(level, from.x + look.x() * far, from.y + look.y() * far, from.z + look.z() * far, from.pin ? 'particle minecraft:flame ~ ~ ~ 0.06 0.06 0.06 0.01 3 force' : `particle minecraft:dust ${SB_LAVA} 0.9 ~ ~ ~ 0 0 0 0 1 force`)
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
  const from = sbBolts[String(projectile.getStringUuid())]
  if (!from) {
    projectile.discard()
    return true
  }
  if (typeof hit.getEntity !== 'function') {          // a wall
    const at = hit.getLocation()
    sbForget(projectile)
    sbBurst(from, at.x(), at.y(), at.z(), null)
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
  sbHurt(player, entity, mob, from.pin ? SK_PIN.hit : 1)
  const y = entity.getY() + entity.getBbHeight() / 2
  bospCommand(player.level, entity.getX(), y, entity.getZ(), 'playsound minecraft:item.trident.hit player @a[distance=..24] ~ ~ ~ 1 0.8')
  if (from.pin) return sbNail(player, entity, mob, charge)
  sbBurst(from, entity.getX(), y, entity.getZ(), mob)
}

function sbHurt(player, entity, mob, factor) {
  const sharp = mob && mob.isLiving() ? SB_ENCHANTS.getDamageBonus(player.getMainHandItem(), mob.getMobType()) : 0
  entity.invulnerableTime = 0
  entity.attack(player.damageSources().playerAttack(player), (player.getAttributeTotalValue('minecraft:generic.attack_damage') + sharp) * factor)
}

// ---- the blast
function sbLand(from, bolt) {
  sbBurst(from, bolt.getX(), bolt.getY(), bolt.getZ(), null)
}

// Of a bolt. spared has had the full damage already.
function sbBurst(from, x, y, z, spared) {
  sbBlast(from.player, x, y, z, SB_BLAST.radius, SB_BLAST.share, spared, 1)
}

// Hurts every hostile mob within radius of the point, measured to its box.
function sbBlast(player, x, y, z, radius, factor, spared, size) {
  let count = 0
  player.level.getEntitiesWithin(AABB.of(x - radius, y - radius, z - radius, x + radius, y + radius, z + radius)).forEach(mob => {
    if (!surgeIsHostile(mob) || !sbMayHit(player, mob) || (spared && mob.getId() === spared.getId())) return
    if (sbFar(mob, x, y, z) > radius) return
    sbHurt(player, mob, mob, factor)
    count++
  })
  sbBlastLook(player.level, x, y, z, radius, size)
  return count
}

function sbFar(mob, x, y, z) {
  const half = mob.getBbWidth() / 2
  const dx = Math.max(0, Math.abs(mob.getX() - x) - half)
  const dz = Math.max(0, Math.abs(mob.getZ() - z) - half)
  const dy = Math.max(0, mob.getY() - y, y - mob.getY() - mob.getBbHeight())
  return Math.sqrt(dx * dx + dy * dy + dz * dz)
}

// Not the big white explosion_emitter, which hides the fight.
function sbBlastLook(level, x, y, z, radius, size) {
  const wide = (radius * 0.35).toFixed(2)
  bospCommand(level, x, y, z, `particle minecraft:explosion ~ ~ ~ ${size > 1 ? '0.8 0.4 0.8' : '0.2 0.2 0.2'} 0 ${size > 1 ? 4 : 1} force`)
  bospCommand(level, x, y, z, `particle minecraft:flame ~ ~ ~ ${wide} ${wide} ${wide} 0.08 ${30 * size} force`)
  bospCommand(level, x, y, z, `particle minecraft:lava ~ ~ ~ ${wide} 0.2 ${wide} 0 ${6 * size} force`)
  bospCommand(level, x, y, z, `particle minecraft:dust ${SB_LAVA} 1.8 ~ ~ ~ ${wide} ${wide} ${wide} 0 ${20 * size} force`)
  for (let i = 0; i < 20; i++) {
    let angle = i * 0.314159
    bospCommand(level, x + Math.cos(angle) * radius, y, z + Math.sin(angle) * radius, `particle minecraft:dust ${SB_LAVA} 1.1 ~ ~ ~ 0.1 0.1 0.1 0 1 force`)
  }
  bospCommand(level, x, y, z, `playsound minecraft:entity.generic.explode player @a[distance=..32] ~ ~ ~ ${size > 1 ? '0.9 0.8' : '0.5 1.25'}`)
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

// The bolt sits in the mob and goes off later, wherever the mob is by then.
// A mob that died from the hit, or dies meanwhile, blows up all the same.
function sbNail(player, entity, mob, charge) {
  skSetCharge(player, 0)
  const spot = { level: player.level, x: entity.getX(), y: entity.getY() + entity.getBbHeight() / 2, z: entity.getZ() }
  const held = !!mob && mob.isLiving() && mob.isAlive() && !bospIsBoss(mob)
  if (held) sbHold(player, mob)
  for (let t = 0; t < SK_PIN.fuse; t += 5) sbFuseLater(player, entity, spot, t)
  bospLater(player, SK_PIN.fuse, () => sbGoOff(player, entity, mob, spot, charge))
  vfShowCharge(player, held ? '釘住了，準備引爆' : '釘箭命中，準備引爆')
}

function sbHold(player, mob) {
  sbFree(mob)
  mob.modifyAttribute('minecraft:generic.movement_speed', SB_PIN_ID, -1, 'multiply_total')
  mob.modifyAttribute('minecraft:generic.knockback_resistance', SB_PIN_ID, 1, 'addition')
  sbPins[String(mob.getStringUuid())] = { mob: mob, until: player.getServer().getTickCount() + SK_PIN.fuse }
  bospCommand(player.level, mob.getX(), mob.getY(), mob.getZ(), 'playsound minecraft:block.chain.place player @a[distance=..24] ~ ~ ~ 1.4 0.6')
}

// Faster and higher ticks towards the end.
function sbFuseLater(player, entity, spot, tick) {
  bospLater(player, tick, () => {
    sbFollow(entity, spot)
    bospCommand(spot.level, spot.x, spot.y, spot.z, `playsound minecraft:block.note_block.hat player @a[distance=..24] ~ ~ ~ 1 ${(0.8 + tick / 30).toFixed(2)}`)
    bospCommand(spot.level, spot.x, spot.y, spot.z, `particle minecraft:flame ~ ~ ~ 0.2 0.3 0.2 0.03 ${6 + tick / 3 | 0} force`)
  })
}

function sbFollow(entity, spot) {
  if (entity.isRemoved() || !entity.isAlive()) return
  spot.x = entity.getX()
  spot.y = entity.getY() + entity.getBbHeight() / 2
  spot.z = entity.getZ()
}

function sbGoOff(player, entity, mob, spot, charge) {
  sbFollow(entity, spot)
  const factor = SK_PIN.blast + SK_PIN.perCharge * charge
  const there = !entity.isRemoved() && entity.isAlive()
  // the mob it sits in always takes it, also a dragon's part or a passive mob
  if (there) sbHurt(player, entity, mob, factor)
  const others = sbBlast(player, spot.x, spot.y, spot.z, SK_PIN.radius + SK_PIN.perChargeRadius * charge, factor, there ? mob : null, 2)
  vfShowCharge(player, `引爆，炸到 ${others + (there ? 1 : 0)} 隻`)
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
    bospCommand(mob.level, mob.getX() + Math.cos(angle) * wide, mob.getY() + 0.1, mob.getZ() + Math.sin(angle) * wide, `particle minecraft:dust ${SB_LAVA} 1 ~ ~ ~ 0 0 0 0 1 force`)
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
