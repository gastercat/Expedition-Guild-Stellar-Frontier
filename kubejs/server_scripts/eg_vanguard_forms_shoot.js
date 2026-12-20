// Expedition Guild: the heavy crossbow's bolts
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵.
// Players cannot get the weapon yet: its quests come later.
// 落日 is a TaCZ gun (egsf:setting_sun, tacz/egsf_armory), so it
// shoots, aims and reloads like one; its skills are cases of bolts in the
// extended magazine's place (Project Maintainer, 2026-12-20).
//
// - The change from another form plays on our own item (egsf:triform_crossbow).
//   When it is over sbArm turns that item into the gun, with the same model. The
//   weapon's NBT stays on it (durability, enchantments, EgForms, EgTier), and the
//   gun's own (bolts left, case) stays on the other forms, so nothing is lost.
// - Plain bolts burst where they land: the mob that is hit takes the full damage
//   from TaCZ, the others near it a share.
// - 釘箭匣: the bolt nails the mob to the ground and goes off SK_PIN.fuse ticks
//   later. The player's charge makes that blast harder and wider, and is spent
//   on a hit. Bosses are not held, but it goes off.
// - 擴充箭匣: more plain bolts.
// - 破甲箭匣: for one strong target. No blast; every hit takes armor off, and a
//   bolt spends one charge, if there is one, to hit harder.
// - The first two have an improved version with more bolts (eg_tacz_mags.js).
// The blasts are ours, not TaCZ's or vanilla's: no blocks, no players, no pets.
//
// Sources: EntityHurtByGunEvent$Pre (both sides; getHurtEntity can be a part of a
// dragon), AmmoHitBlockEvent, IGun#getAttachmentId, AttachmentType.EXTENDED_MAG:
// tacz-forge-1.20.1-1.2.0-hotfix, javap. Gun NBT keys: GunItemDataAccessor.

const SB_WEAPON = global.EG_FORM_GUN.item
const SB_IGUN = Java.loadClass('com.tacz.guns.api.item.IGun')
const SB_SLOT = Java.loadClass('com.tacz.guns.api.item.attachment.AttachmentType').EXTENDED_MAG
const SB_PIN_CASES = ['egsf:pin_bolt_case', 'egsf:pin_bolt_case_2']
const SB_PIERCE_CASE = 'egsf:pierce_bolt_case'
const SB_DAMAGE = 50               // as in setting_sun_data.json, at 22 panel DPS
const SB_FULL = 5                  // bolts in a fresh weapon
const SB_CHANGE_TICKS = 15         // MILLIS in scripts/art/build_triform.py
const SB_MAX_WEAR = 2030           // netherite's durability, less one
const SB_BLAST = { radius: 3, share: 0.5 }
const SB_LAVA = '1 0.42 0.12'
// hit: the bolt itself. The blast: damage for all it reaches, more per charge.
const SK_PIN = { hit: 0.4, fuse: 30, blast: 0.6, perCharge: 0.22, radius: 3, perChargeRadius: 0.3 }
const SB_PIN_ID = 'eg_triform_pin'
// armor: share per hit, the same limit as the greatsword's sweep at full charge
const SK_PIERCE = { hit: 1.2, charged: 1.4, armor: 0.05, stacks: 5, ticks: 6 * 20 }

const sbPierced = {}               // mob uuid -> { stacks, until }
const sbPins = {}                  // mob uuid -> { mob, until }, held until the bolt goes off

// ---- from our item to the gun
function sbArm(player, held) {
  if (String(held.getId()) !== SB_WEAPON) return
  const age = held.nbt && held.nbt.contains('EgMorph') ? player.level.getTime() - Number(held.nbt.getLong('EgMorph')) : SB_CHANGE_TICKS
  if (age >= 0 && age < SB_CHANGE_TICKS) return
  player.setMainHandItem(sbGun(held))
}

function sbGun(held) {
  const gun = Item.of(global.EG_FORM_GUN.holder)
  const tag = held.nbt ? held.nbt.copy() : VF_TAG_PARSER.parseTag('{}')
  tag.putString('GunId', global.EG_FORM_GUN.id)
  tag.putString('GunFireMode', 'SEMI')
  if (!tag.contains('GunCurrentAmmoCount')) tag.put('GunCurrentAmmoCount', VF_TAG_PARSER.parseTag(`{n:${SB_FULL}}`).get('n'))
  // the blade's damage and speed are not the gun's
  tag.put('AttributeModifiers', sbOtherModifiers(tag))
  gun.nbt = tag
  return gun
}

function sbOtherModifiers(tag) {
  const list = VF_TAG_PARSER.parseTag('{l:[]}').getList('l', 10)
  const old = tag.getList('AttributeModifiers', 10)
  let name = ''
  for (let i = 0; i < old.size(); i++) {
    name = String(old.getCompound(i).getString('Name'))
    if (name !== VF_DAMAGE.name && name !== VF_SPEED.name) list.add(old.getCompound(i).copy())
  }
  return list
}

// A gun item has no durability of its own; the number waits for the other forms.
function sbShot(event) {
  if (String(event.getLogicalSide()) !== 'SERVER') return
  const stack = event.getGunItemStack()
  if (vfId(stack) !== SB_WEAPON) return
  const worn = Math.min(SB_MAX_WEAR, stack.nbt.getInt('Damage') + 1)
  stack.nbt.put('Damage', VF_TAG_PARSER.parseTag(`{n:${worn}}`).get('n'))
}

function sbCase(player) {
  const held = player.getMainHandItem()
  const gun = SB_IGUN.getIGunOrNull(held)
  return gun ? String(gun.getAttachmentId(held, SB_SLOT)) : ''
}

function sbPinning(player) {
  return SB_PIN_CASES.indexOf(sbCase(player)) >= 0
}

function sbPiercing(player) {
  return sbCase(player) === SB_PIERCE_CASE
}

// ---- hitting
// Not players, pets and the like.
function sbMayHit(player, entity) {
  if (entity.isPlayer() || entity.getId() === player.getId()) return false
  if (typeof entity.getOwnerUUID === 'function' && entity.getOwnerUUID()) return false
  return entity.isAlive() && (entity.isLiving() || typeof entity.getParent === 'function')
}

// Before TaCZ deals the damage. The rest waits a tick, until it has.
function sbHit(event) {
  if (String(event.getLogicalSide()) !== 'SERVER') return
  const player = event.getAttacker()
  const entity = event.getHurtEntity()
  if (!player || !player.isPlayer() || !entity) return
  const mob = entity.isLiving() ? entity : typeof entity.getParent === 'function' ? entity.getParent() : null
  const pin = sbPinning(player)
  const pierce = sbPiercing(player)
  const charged = pierce && skCharge(player) > 0
  event.setBaseAmount(event.getBaseAmount() * sbScale(player) * (pin ? SK_PIN.hit : pierce ? SK_PIERCE.hit * (charged ? SK_PIERCE.charged : 1) : 1))
  const spot = { level: player.level, x: entity.getX(), y: entity.getY() + entity.getBbHeight() / 2, z: entity.getZ() }
  bospLater(player, 1, () => {
    if (pin) sbNail(player, entity, mob, spot)
    else if (pierce) sbPierce(player, mob, spot, charged)
    else sbBlast(player, spot.x, spot.y, spot.z, SB_BLAST.radius, SB_BLAST.share, mob, 1)
  })
}

function sbWall(event) {
  const bolt = event.getAmmo()
  const player = bolt.getOwner()
  if (!player || !player.isPlayer()) return
  const at = event.getHitResult().getLocation()
  if (sbPiercing(player)) return sbPierceLook({ level: player.level, x: at.x(), y: at.y(), z: at.z() }, 0)
  sbBlast(player, at.x(), at.y(), at.z(), SB_BLAST.radius, SB_BLAST.share, null, 1)
}

// The weapon's step (eg_vanguard_forms_growth.js); the gun data has one number.
function sbScale(player) {
  return global.EG_FORM_SCALE(player.getMainHandItem().nbt)
}

function sbHurt(player, entity, factor) {
  entity.invulnerableTime = 0
  enMuted = true      // a blast is no melee hit: eg_engravings.js
  try {
    sbDeal(player, entity, factor)
  } finally {
    enMuted = false
  }
}

function sbDeal(player, entity, factor) {
  // too early or the wrong class: TaCZ's own hit is cut in eg_weapon_penalty.js
  entity.attack(player.damageSources().playerAttack(player), SB_DAMAGE * sbScale(player) * factor * global.EG_GEAR.gunMultiplier(player, global.EG_FORM_GUN.id))
}

// ---- the blast
// Hurts every hostile mob within radius of the point, measured to its box.
// spared has had its share already.
function sbBlast(player, x, y, z, radius, factor, spared, size) {
  let count = 0
  player.level.getEntitiesWithin(AABB.of(x - radius, y - radius, z - radius, x + radius, y + radius, z + radius)).forEach(mob => {
    if (!surgeIsHostile(mob) || !sbMayHit(player, mob) || (spared && mob.getId() === spared.getId())) return
    if (sbFar(mob, x, y, z) > radius) return
    sbHurt(player, mob, factor)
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

// ---- the piercing bolt
function sbPierce(player, mob, spot, charged) {
  if (charged) skSetCharge(player, skCharge(player) - 1)
  let stacks = 0
  if (mob && mob.isLiving() && mob.isAlive()) {
    const uuid = String(mob.getStringUuid())
    const now = player.getServer().getTickCount()
    const old = sbPierced[uuid]
    stacks = Math.min(SK_PIERCE.stacks, (old && old.until > now ? old.stacks : 0) + 1)
    sbPierced[uuid] = { stacks: stacks, until: now + SK_PIERCE.ticks }
    skBreakArmor(mob, SK_PIERCE.armor * stacks)
  }
  sbPierceLook(spot, stacks)
  vfShowCharge(player, `破甲 ${stacks} 層：護甲 -${Math.round(SK_PIERCE.armor * stacks * 100)}%`)
}

function sbPierceLook(spot, stacks) {
  bospCommand(spot.level, spot.x, spot.y, spot.z, `particle minecraft:crit ~ ~ ~ 0.2 0.3 0.2 0.5 ${12 + stacks * 4} force`)
  bospCommand(spot.level, spot.x, spot.y, spot.z, `playsound minecraft:item.trident.hit player @a[distance=..24] ~ ~ ~ 1 ${(0.7 + stacks * 0.08).toFixed(2)}`)
}

function sbForgetPierced(server) {
  const now = server.getTickCount()
  Object.keys(sbPierced).forEach(uuid => { if (sbPierced[uuid].until <= now) delete sbPierced[uuid] })
}

// ---- the pin
// The bolt sits in the mob and goes off later, wherever the mob is by then.
// A mob that died from the hit, or dies meanwhile, blows up all the same.
function sbNail(player, entity, mob, spot) {
  const charge = skCharge(player)
  skSetCharge(player, 0)
  sbFollow(entity, spot)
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
  if (there) sbHurt(player, entity, factor)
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
function sbGuard(label, event, action) {
  try {
    action(event)
  } catch (e) {
    console.error(`[eg_vanguard_forms_shoot] ${label}: ${e}`)
  }
}

global.EG_FORM_BOLT = event => sbGuard('hit', event, sbHit)
global.EG_FORM_BOLT_WALL = event => sbGuard('wall', event, sbWall)
global.EG_FORM_BOLT_SHOT = event => sbGuard('shot', event, sbShot)

ServerEvents.tick(event => skGuard('pins', () => sbHoldPins(event.server)))
ServerEvents.tick(event => {
  if (event.server.getTickCount() % 40 === 0) skGuard('pierced', () => sbForgetPierced(event.server))
})
