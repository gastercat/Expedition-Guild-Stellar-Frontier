// Expedition Guild: what is bound to the off hand, and the skills
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵.
// Switching is in eg_vanguard_forms.js (vfFind, vfStateOf).
//
// The loop: blocking and the thrust fill the charge, the sweep spends it.
// - Tower shield (永晝, two-handed since 2026-12-21), hold right click: guard,
//   stopped like 碎星's (skGuardHit). A guarded hit gives 1 charge, at most one
//   every SK_BLOCK_GAP ticks. One within SK_PERFECT ticks of raising it is a
//   perfect block: 2 charges, and the attackers close by are thrown back and
//   slowed. Any guarded hit also sends out a shockwave that hurts but does not
//   push (Project Maintainer, 2026-12-21) and a small war cry, at most every
//   SK_TOWER.cooldown ticks. Left click is a shield bash that knocks back.
//   The bound off-hand shield of the old sword and shield is no longer given;
//   one left in an off hand from before is taken away like any bound item.
// - Greatsword, hold right click: guard (Project Maintainer, 2026-12-21, after
//   the multiplayer test). A hit from the front is stopped (skGuardHit), gives
//   1 charge, and answers with a counter-cut at once: the sweep's damage for
//   the charge held, which it does not spend. The guard then stays up for
//   SK_GUARD.hold ticks more and cannot be raised again for SK_GUARD.cooldown
//   (Project Maintainer, 2026-12-26: held for good it was too strong). Waiting
//   with it raised costs nothing. Sneak + right click: a sweep in front. Every charge adds damage and
//   armor break; at full charge it goes all the way round. Its cooldown sits on
//   egsf:triform_sweep_cooldown, so that the guard and the sweep wait apart.
// - Claw spear, right click: a thrust along the crosshair. It pulls what it
//   hits to the player, makes it target the player and gives Absorption, plus
//   1 charge, so bosses whose attacks cannot be blocked still fill it.
// - Chain blade, right click: two turns with the chain stretched out. Each
//   turn hits, slows and drags in everything around, and gives 1 charge if it hit.
//   Every hit of this form burns: it sets the mob on fire and adds fire damage.
//   The second turn bursts on mobs that burn (Project Maintainer, 2026-12-19).
// - Banner spear, right click: drives a banner of light into the ground and
//   spends the charge. Players near it deal more damage, all kinds of it, take
//   less (startup_scripts/eg_vanguard_forms_banner.js), heal and regain mana,
//   and get a shield once. Starflame burns the mobs close to it.
// - Scythe: every hit leaves a mark on the mob, five at most. Right click
//   reaps: one wide cut that uses them up. Each mark makes it hurt more and
//   heals the player. For one strong target, where the others are for groups.
// - Twin swords, right click: a dash ahead, through everything. Each mob on the
//   way is cut once. If one was, the dash is ready again sooner and gives 1
//   charge. The only form that moves the player (Project Maintainer, 2026-12-20).
//   Sneak + right click: 晨昏絕響 (Project Maintainer, 2026-12-23), 16 cuts on
//   the spot at whatever is in front, left and right in turn, that spend the
//   charge for more damage. Its cooldown is its own (state.starEnd), not the
//   item's, so the dash keeps its own.
// - Heavy crossbow: see eg_vanguard_forms_shoot.js.
// Bosses (bospIsBoss) are hit but never pulled or thrown.
//
// Armor break is a transient modifier like the Gunner's weak point (-50%).
// Both multiply, so together at most 0.5 x 0.75 = 37.5% of the armor is left.
//
// The shield belongs to the weapon. It is put in an empty off hand while the
// sword form is held and taken away again otherwise. Nothing can be lost: it
// has no durability, enchantments or data, and it works for nobody else,
// because every player's copies outside the off hand are removed. If the off
// hand is taken, that item stays and the player is told once in a while.
//
// 暮影, the second of the twin swords, is bound the same way. Better Combat
// strikes with it in turn and then counts the attributes and enchantments of
// that item, so it carries those of the weapon (skDuskTag). It has none of the
// affixes themselves, engravings or anything else that could count twice. Its
// wear goes to the weapon.
//
// Sources: as in eg_vanguard_war_cry.js, eg_gunner_weak_point.js and
// eg_rare_engravings.js (surgeIsHostile, bospIsBoss, bospLater, bospCommand,
// EN_VEC3, hurtMarked, modifyAttribute). damageSources().playerAttack(player),
// getYaw (KubeJS name of getYRot), getTicksUsingItem, containerMenu.getCarried/setCarried, Slot.set and
// Inventory slot 40 (off hand) are vanilla 1.20.1. EntityEvents.spawned can be cancelled
// (EntityJoinLevelEvent). LivingDeathEvent comes before the drops. First use
// of these here: confirm in game.
// For 暮影: ItemStack getAttributeModifiers(slot) and addAttributeModifier(attribute,
// modifier, slot) are vanilla 1.20.1; which item a left strike counts is in
// PlayerAttackHelper#setAttributesForOffHandAttack and PlayerEntityMixin (Better
// Combat 1.9.0, javap). Server probe, 2026-12-20.

const SK_SHIELD = 'egsf:triform_shield'
const SK_DUSK = 'egsf:triform_dusk'
const SK_MAX_CHARGE = 5
// Charge stays while the player fights: any damage dealt to or taken from
// somebody starts the wait again. After it, one is lost per SK_CHARGE_FADE.
const SK_CHARGE_TICKS = 20 * 20
const SK_CHARGE_FADE = 3 * 20
const SK_CHARGE_TELL = 10           // the wheel hears of a new wait this often at most
const SK_PERFECT = 12               // vanilla blocks from tick 5 on
const SK_BLOCK_GAP = 10
const SK_MAX_WEAR = 5               // weapon durability per blocked hit
const SK_WINDUP = 10                // from the click to the blow
const SK_BUSY = { sweep: 13, spin: 16, thrust: 18, whirl: 22, plant: 17, reap: 15, dash: 12, starburst: global.EG_STAR.free }   // no switching until the move is over
const SK_QUICK = { dash: 3, counter: 3 }   // skills with a shorter wind-up
// 碎星's guard: blocks from this many ticks after raising it (a shield's 5). From
// the first hit it stops it stays up for hold ticks, so a crowd's blows are one
// guard, then it waits for cooldown. One counter-cut each time.
const SK_GUARD = { delay: 5, hold: 20, cooldown: 5 * 20 }
const SK_GUARD_WAIT = 'egsf:triform_guard_cooldown'     // startup eg_vanguard_forms_model.js
const SK_BYPASS = Java.loadClass('net.minecraft.tags.DamageTypeTags').BYPASSES_SHIELD
// 永晝's tower: the shockwave's reach and share of the attack damage, the
// small war cry (eg_vanguard_war_cry.js's taunt, shorter, and a short
// Regeneration for allies close by), and the bash's knockback.
const SK_TOWER = { cooldown: 8 * 20, range: 3.5, damage: 0.6, taunt: 4, rally: 6, regen: 3, bash: 0.7 }
// 晨昏絕響: 16 cuts at the ticks of global.EG_STAR (startup_scripts/
// eg_vanguard_forms_star.js), each a share of the attack damage, plus perCharge
// of that for every charge spent. 16 x 0.35 = 5.6 attacks without charge, 8.4
// with all five. lines: the impact lines shown for a cut, at most.
const SK_STAR = { cooldown: 20 * 20, range: 3.5, damage: 0.35, perCharge: 0.1, lines: 4 }
// By part of the move: slow, fast, flat, last. Some cuts have a second sound.
const SK_STAR_SOUNDS = [
  { cuts: [0, 1, 2], id: 'bettercombat:sword_slash', loud: 0.9, pitch: 1 },
  { cuts: [3], id: 'bettercombat:claymore_swing', loud: 0.8, pitch: 1.25 },
  { cuts: [4, 5, 6, 7, 8, 9], id: 'bettercombat:rapier_slash', loud: 0.8, pitch: 1.3 },
  { cuts: [10, 11, 12, 13], id: 'bettercombat:katana_slash', loud: 0.9, pitch: 1.05 },
  { cuts: [14, 15], id: 'bettercombat:claymore_swing', loud: 1, pitch: 1 },
  { cuts: [15], id: 'minecraft:entity.player.attack.crit', loud: 0.9, pitch: 0.7 },
  { cuts: [15], id: 'minecraft:block.amethyst_block.chime', loud: 1.2, pitch: 0.8 }
]
// The caster's own client moves them: VP_DASH in eg_vanguard_forms_pose.js.
// ticks: how long the blades cut, a little longer than that for a slow line.
// again: the cooldown instead of the full one, after a hit.
const SK_DASH = { cooldown: 8 * 20, again: 5 * 20, ticks: 8, width: 1.4, damage: 1 }
const SK_DAWN_LIGHT = '1 0.85 0.45'
const SK_DUSK_LIGHT = '0.62 0.32 1'
const SK_REAP = { cooldown: 9 * 20, range: 5, damage: 0.8, perMark: 0.3, heal: 1, healMost: 8 }
const SK_MARKS = { most: 5, ticks: 8 * 20 }
// Project Maintainer, 2026-12-20: the more charge, the stronger. damage, guard
// (damage taken) and mana: [with no charge, more per charge]. stand: knockback
// resistance for Vanguards. flame: share of the attack damage, every flameEvery
// ticks within flameRadius. strong: charge for the bigger shield.
const SK_BANNER = {
  cooldown: 20 * 20, radius: 15, ticks: 10 * 20, slam: 1, slamRange: 3.5,
  damage: [0.1, 0.03], guard: [0.1, 0.04], mana: [0.25, 0.05], stand: 0.5, strong: 3, shieldTicks: 10 * 20,
  flame: 0.35, flameRadius: 8, flameEvery: 2 * 20
}
const SK_BANNER_ID = 'eg_triform_banner'
const SK_BANNER_TAG = 'egsf_banner'
const SK_WHIRL = { cooldown: 10 * 20, range: 5, damage: 0.6, turns: 2, turnTicks: 7 }
// share and burst of the attack damage. 15.2 x 1.12 is the 16.9 of the other
// forms; a mob that fire cannot hurt takes a tenth less.
const SK_FIRE = { share: 0.12, seconds: 4, burst: 0.45 }
const SK_HAUL_TICKS = 9             // the pull steers the mob in for this long
const SK_HAUL = 4                   // from the thrust to the pull, when the arms go back
const SK_ARMOR_ID = 'eg_triform_armor_break'
const SK_SWEEP = { cooldown: 8 * 20, range: 4.5, damage: 1, perCharge: 0.4, armorPerCharge: 0.05, breakTicks: 6 * 20 }
const SK_THRUST = { cooldown: 12 * 20, range: 8, width: 1, damage: 1.2, targets: 5, stop: 1, shieldSeconds: 10 }
// The guild tiers' colours, as in eg_guild_tier.js.
const SK_COLOURS = { F: '0.75 0.78 0.85', E: '0.95 0.5 0.28', D: '0.36 0.88 0.9', C: '1 0.82 0.4' }
const SK_EMPTY = Java.loadClass('net.minecraft.world.item.ItemStack').EMPTY

const skBreaks = {}   // mob uuid -> number of its newest armor break
let skBreakCount = 0

function vfIsShield(stack) {
  return !!stack && !stack.isEmpty() && String(stack.getId()) === SK_SHIELD
}

function vfIsDusk(stack) {
  return !!stack && !stack.isEmpty() && String(stack.getId()) === SK_DUSK
}

function vfIsBound(stack) {
  return vfIsShield(stack) || vfIsDusk(stack)
}

// ---- charge
function skCharge(player) {
  const state = vfStateOf(player)
  return skChargeAt(state, player.getServer().getTickCount())
}

// state.charge is what there was at state.chargeEnd. The wheel counts the same way.
function skChargeAt(state, now) {
  if (now < state.chargeEnd) return state.charge
  return Math.max(0, state.charge - 1 - Math.floor((now - state.chargeEnd) / SK_CHARGE_FADE))
}

function skSetCharge(player, amount) {
  const state = vfStateOf(player)
  state.charge = Math.max(0, Math.min(SK_MAX_CHARGE, amount))
  state.chargeEnd = player.getServer().getTickCount() + SK_CHARGE_TICKS
  // for the wheel
  player.sendData('egsf_triform_charge', { charge: state.charge, ticks: SK_CHARGE_TICKS, fade: SK_CHARGE_FADE })
}

// Still fighting: the wait starts again with what is left.
function skKeepCharge(player) {
  if (!player || !player.isPlayer() || !player.getServer()) return
  const state = vfState[String(player.getStringUuid())]
  if (!state || state.charge === 0) return
  const now = player.getServer().getTickCount()
  if (state.chargeEnd - now > SK_CHARGE_TICKS - SK_CHARGE_TELL) return
  skSetCharge(player, skChargeAt(state, now))
}

// Falling, drowning or burning has no attacker and is no fight.
function skFought(entity, source) {
  const attacker = source.getActual()
  if (!attacker || attacker.getId() === entity.getId()) return
  skKeepCharge(attacker)
  skKeepCharge(entity)
}

function vfShowCharge(player, text) {
  const charge = skCharge(player)
  const bar = '◆'.repeat(charge) + '◇'.repeat(SK_MAX_CHARGE - charge)
  player.setStatusMessage(charge >= SK_MAX_CHARGE ? Text.aqua(`${bar} ${text}`) : Text.gold(`${bar} ${text}`))
}

// ---- the off hand
// What is really in the off hand slot: while a two-handed weapon is held,
// Better Combat makes getOffhandItem() return nothing (server probe, 2026-12-19).
function vfOffhand(player) {
  return player.getInventory().getItem(40)
}

// A weapon fresh from /give has whole-number damage (vanilla SwordItem takes an
// int), so write the form's own numbers once. Time 0: no change to play.
function skFreshWeapon(held, found) {
  if (held.nbt && held.nbt.contains('AttributeModifiers')) return
  held.nbt = vfTagFor(held, found.set[found.index], 0, 0)
}

function vfBindOffhand(player) {
  const held = player.getMainHandItem()
  const found = vfFind(held)
  if (found && found.set[found.index].gun) sbArm(player, held)
  else if (found) skFreshWeapon(held, found)
  const form = found ? found.set[found.index] : {}
  const wants = form.twin ? SK_DUSK : ''
  const off = vfOffhand(player)
  const has = vfIsBound(off)
  if (has && String(off.getId()) === wants) {
    if (wants === SK_DUSK) skKeepDusk(player, held, off)
  } else if (has || off.isEmpty()) {
    if (has && vfIsShield(player.getUseItem())) player.stopUsingItem()
    if (has || wants) player.setOffHandItem(wants ? skBound(player, held, wants) : SK_EMPTY)
  } else if (wants) {
    skHintOffhand(player, wants === SK_DUSK ? '暮影' : '盾')
  }
}

function skBound(player, held, id) {
  const stack = Item.of(id)
  if (id === SK_DUSK) skCopyToDusk(player, held, stack)
  return stack
}

// What the weapon is worth in the other hand: all its attributes as plain
// numbers, those from affixes and gems too, and its enchantments.
function skCopyToDusk(player, held, dusk) {
  const tag = VF_TAG_PARSER.parseTag('{}')
  ;['EgStage', 'EgTier', 'Enchantments'].forEach(key => {
    if (held.nbt.contains(key)) tag.put(key, held.nbt.get(key).copy())
  })
  dusk.nbt = tag
  held.getAttributeModifiers('mainhand').entries().forEach(entry => dusk.addAttributeModifier(entry.getKey(), entry.getValue(), 'mainhand'))
  vfStateOf(player).duskOf = skDuskSource(held)
}

// The weapon's NBT without what does not matter here.
function skDuskSource(held) {
  const tag = held.nbt.copy()
  ;['Damage', 'EgMorph', 'EgFrom', 'EgForms'].forEach(key => tag.remove(key))
  return tag
}

function skKeepDusk(player, held, dusk) {
  if (player.getServer().getTickCount() % 4 !== 0) return
  const wear = dusk.getDamageValue()
  if (wear > 0) {
    dusk.setDamageValue(0)
    player.damageHeldItem('main_hand', wear)
  }
  if (held.isEmpty() || skDuskSource(held).equals(vfStateOf(player).duskOf)) return
  player.setOffHandItem(skBound(player, held, SK_DUSK))
}

function skHintOffhand(player, what) {
  const state = vfStateOf(player)
  const now = player.getServer().getTickCount()
  if (state.hinted && now - state.hinted < 600) return
  state.hinted = now
  player.setStatusMessage(Text.red(`[鍛造部] 副手有東西，${what}裝不上去。清空副手就會出現`))
}

// Copies that were moved out of the off hand: the bag, the cursor, an open chest.
function skSweepBound(player) {
  const inventory = player.getInventory()
  const menu = player.containerMenu
  for (let i = 0; i < 36; i++) {
    if (vfIsBound(inventory.getItem(i))) inventory.setItem(i, SK_EMPTY)
  }
  if (!menu) return
  if (vfIsBound(menu.getCarried())) menu.setCarried(SK_EMPTY)
  if (menu.equals(player.inventoryMenu)) return
  menu.slots.forEach(slot => {
    if (!slot.container.equals(inventory) && vfIsBound(slot.getItem())) slot.set(SK_EMPTY)
  })
}

// ---- sword and shield
// Also called for mobs and for other shields, which is most of the time.
function skBlocked(player, source, amount) {
  if (!player || !player.isPlayer() || !vfIsShield(player.getUseItem())) return
  const state = vfStateOf(player)
  const now = player.getServer().getTickCount()
  if (amount >= 3) player.damageHeldItem('main_hand', Math.min(SK_MAX_WEAR, 1 + Math.floor(amount / 4)))
  if (now - state.blockAt < SK_BLOCK_GAP) return
  state.blockAt = now
  const perfect = player.getTicksUsingItem() <= SK_PERFECT
  skSetCharge(player, skCharge(player) + (perfect ? 2 : 1))
  vfShowCharge(player, perfect ? '完美格擋！' : '格擋')
  if (perfect) skRepel(player)
}

function skRepel(player) {
  const look = player.getLookAngle()
  const x = player.getX() + look.x() * 0.9
  const z = player.getZ() + look.z() * 0.9
  bospCommand(player.level, x, player.getY() + 1.2, z, 'particle minecraft:electric_spark ~ ~ ~ 0.3 0.4 0.3 0.5 24')
  bospCommand(player.level, x, player.getY() + 1.2, z, 'playsound minecraft:block.anvil.land player @a[distance=..16] ~ ~ ~ 0.5 1.8')
  skTargets(player, 3.5).forEach(mob => {
    if (bospIsBoss(mob) || !skInFront(player, mob, 0)) return
    mob.knockback(1.1, player.getX() - mob.getX(), player.getZ() - mob.getZ())
    mob.hurtMarked = true
    mob.potionEffects.add('minecraft:slowness', 40, 2)
  })
}

// ---- targets
function skTargets(player, range) {
  const found = []
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(range)).forEach(mob => {
    if (surgeIsHostile(mob) && mob.isAlive() && skDistance(player, mob) <= range) found.push(mob)
  })
  return found
}

// From the player to the near side of the mob, flat.
function skDistance(player, mob) {
  const dx = mob.getX() - player.getX()
  const dz = mob.getZ() - player.getZ()
  return Math.max(0, Math.sqrt(dx * dx + dz * dz) - mob.getBbWidth() / 2)
}

// cosine of the angle between the look and the mob, flat, at least min
function skInFront(player, mob, min) {
  const yaw = player.getYaw() * 0.017453292
  const dx = mob.getX() - player.getX()
  const dz = mob.getZ() - player.getZ()
  const length = Math.sqrt(dx * dx + dz * dz)
  return length < 0.3 || (-Math.sin(yaw) * dx + Math.cos(yaw) * dz) / length >= min
}

// Mobs along the crosshair, nearest first.
function skInLine(player, range, width) {
  const look = player.getLookAngle()
  const along = {}
  const found = skTargets(player, range).filter(mob => {
    const dx = mob.getX() - player.getX()
    const dy = mob.getY() + mob.getBbHeight() / 2 - player.getEyeY()
    const dz = mob.getZ() - player.getZ()
    const ahead = dx * look.x() + dy * look.y() + dz * look.z()
    const offX = dx - look.x() * ahead
    const offY = dy - look.y() * ahead
    const offZ = dz - look.z() * ahead
    along[String(mob.getStringUuid())] = ahead
    return ahead > 0 && Math.sqrt(offX * offX + offZ * offZ) <= width + mob.getBbWidth() / 2 &&
      Math.abs(offY) <= width + mob.getBbHeight() / 2 && player.hasLineOfSight(mob)
  })
  return found.sort((a, b) => along[String(a.getStringUuid())] - along[String(b.getStringUuid())])
}

function skHit(player, mob, factor) {
  mob.invulnerableTime = 0
  mob.attack(player.damageSources().playerAttack(player), player.getAttributeTotalValue('minecraft:generic.attack_damage') * factor)
}

// ---- casting
function skTell(player, skill) {
  const data = { id: player.getId(), skill: skill }
  player.getServer().getPlayerList().getPlayers().forEach(other => {
    if (String(other.level.dimension) === String(player.level.dimension) && other.distanceToSqr(player) < 4096) other.sendData('egsf_triform_skill', data)
  })
}

// The blow lands after the wind-up, if the player still holds the weapon.
function skCast(player, id, skill, cooldown, blow) {
  const state = vfStateOf(player)
  const now = player.getServer().getTickCount()
  if (state.busy > now) return
  state.busy = now + SK_BUSY[skill]
  player.getCooldowns().addCooldown(vfCooldownItem(player.getMainHandItem().getId()), cooldown)
  skTell(player, skill)
  bospLater(player, SK_QUICK[skill] || SK_WINDUP, () => {
    if (!player.isAlive() || String(player.getMainHandItem().getId()) !== id) return
    blow()
    lpRelease(player)      // eg_lost_power.js
  })
}

// The tier the weapon shows. 燎原 and 星焰 come after the Chapter 5 dragon, so
// they start at C (FLOOR in build_triform.py).
const SK_FROM_C = ['egsf:triform_chain', 'egsf:triform_banner']
// Forms from the stolen arms have no tiers but a look of their own (OWN there):
// soul fire for the scythe, lava for the crossbow.
const SK_SOUL_FORMS = ['egsf:triform_scythe']
const SK_SOUL = '0.2 0.92 0.92'

function skTier(player) {
  const held = player.getMainHandItem()
  const tier = held.nbt ? String(held.nbt.getString('EgTier')) : ''
  if (SK_FROM_C.indexOf(String(held.getId())) >= 0 && 'FED'.indexOf(tier) >= 0) return 'C'
  return SK_COLOURS[tier] ? tier : 'F'
}

function skIsSoul(player) {
  return SK_SOUL_FORMS.indexOf(String(player.getMainHandItem().getId())) >= 0
}

function skColour(player) {
  if (vfId(player.getMainHandItem()) === SB_WEAPON) return SB_LAVA
  return skIsSoul(player) ? SK_SOUL : SK_COLOURS[skTier(player)]
}

// ---- greatsword
// The blade's path, tick by tick: degrees to the right of straight ahead at the
// start and end of each tick, read off the keys in build_triform_poses.py.
const SK_PATHS = {
  sweep: [[96, 36], [36, -34], [-34, -67], [-67, -100]],
  reap: [[112, 56], [56, 0], [0, -56], [-56, -90]],
  spin: [[100, 38], [38, -24], [-24, -86], [-86, -148], [-148, -210], [-210, -272]]
}

function skTrail(player, skill, charge, start) {
  const colour = skColour(player)
  SK_PATHS[skill].forEach((part, i) => {
    bospLater(player, (start || SK_WINDUP) - 1 + i, () => skTrailPart(player, part, colour, charge))
  })
}

function skTrailPart(player, part, colour, charge) {
  const yaw = player.getYaw()
  for (let i = 0; i < 4; i++) {
    let angle = (yaw + part[0] + (part[1] - part[0]) * i / 4) * 0.017453292
    let sin = -Math.sin(angle)
    let cos = Math.cos(angle)
    bospCommand(player.level, player.getX() + sin * 3.1, player.getY() + 1, player.getZ() + cos * 3.1, `particle minecraft:dust ${colour} 1.3 ~ ~ ~ ${Math.abs(sin * 0.35).toFixed(2)} 0.04 ${Math.abs(cos * 0.35).toFixed(2)} 0 ${5 + charge} force`)
    if (charge > 0) bospCommand(player.level, player.getX() + sin * 3.7, player.getY() + 1, player.getZ() + cos * 3.7, skIsSoul(player) ? 'particle minecraft:soul_fire_flame ~ ~ ~ 0.15 0.08 0.15 0.01 3 force' : `particle minecraft:electric_spark ~ ~ ~ 0.1 0.1 0.1 0.3 ${charge} force`)
  }
  const middle = (yaw + (part[0] + part[1]) / 2) * 0.017453292
  bospCommand(player.level, player.getX() - Math.sin(middle) * 2.8, player.getY() + 1, player.getZ() + Math.cos(middle) * 2.8, 'particle minecraft:sweep_attack ~ ~ ~ 0 0 0 0 1 force')
}

function skSweepBlow(player, charge, what) {
  const around = charge >= SK_MAX_CHARGE
  const x = player.getX()
  const y = player.getY()
  const z = player.getZ()
  const hit = skTargets(player, SK_SWEEP.range).filter(mob => around || skInFront(player, mob, 0))
  hit.forEach(mob => {
    if (charge > 0) skBreakArmor(mob, SK_SWEEP.armorPerCharge * charge)
    skHit(player, mob, SK_SWEEP.damage + SK_SWEEP.perCharge * charge)
  })
  bospCommand(player.level, x, y, z, 'playsound bettercombat:claymore_swing player @a[distance=..24] ~ ~ ~ 1 0.8')
  if (charge > 0) bospCommand(player.level, x, y, z, `playsound minecraft:item.trident.thunder player @a[distance=..24] ~ ~ ~ ${(0.1 * charge).toFixed(1)} 1.6`)
  const name = what || '橫掃'
  vfShowCharge(player, charge > 0 ? `${name} ${hit.length} 隻：護甲 -${Math.round(SK_SWEEP.armorPerCharge * charge * 100)}%` : `${name} ${hit.length} 隻（沒有充能）`)
}

function skBreakArmor(mob, share) {
  const uuid = String(mob.getStringUuid())
  skBreakCount++
  const token = skBreakCount
  skBreaks[uuid] = token
  mob.removeAttribute('minecraft:generic.armor', SK_ARMOR_ID)
  mob.modifyAttribute('minecraft:generic.armor', SK_ARMOR_ID, -share, 'multiply_total')
  mob.getServer().scheduleInTicks(SK_SWEEP.breakTicks, () => {
    if (skBreaks[uuid] !== token) return
    delete skBreaks[uuid]
    if (mob.isAlive()) mob.removeAttribute('minecraft:generic.armor', SK_ARMOR_ID)
  })
}

function skSweep(player) {
  if (vfStateOf(player).busy > player.getServer().getTickCount()) return
  // the greatsword itself is never on cooldown (the guard), so vanilla does not stop this click
  const wait = vfCooldown(player, vfCooldownItem('egsf:triform_greatsword')).left
  if (wait > 0) {
    vfShowCharge(player, `橫掃還要 ${Math.ceil(wait / 20)} 秒`)
    return
  }
  const charge = skCharge(player)
  skSetCharge(player, 0)
  const skill = charge >= SK_MAX_CHARGE ? 'spin' : 'sweep'
  skTrail(player, skill, charge)
  skCast(player, 'egsf:triform_greatsword', skill, SK_SWEEP.cooldown, () => skSweepBlow(player, charge))
}

// The guard: a hit the vanilla shield rules would block (from the front, not
// one that bypasses shields) while 碎星 is raised. True means the hurt event is
// cancelled. Forge's isBlocking never counts it: see the startup script.
const SK_GUARDS = ['egsf:triform_greatsword', 'egsf:triform_sword']

function skGuardHit(entity, source, amount) {
  if (!entity || !entity.isPlayer() || !entity.isUsingItem()) return false
  const raised = String(entity.getUseItem().getId())
  if (SK_GUARDS.indexOf(raised) < 0) return false
  if (entity.getTicksUsingItem() < SK_GUARD.delay || source.is(SK_BYPASS)) return false
  const at = source.getSourcePosition()
  if (!at) return false
  // vanilla LivingEntity#isDamageSourceBlocked: from the source to the player, flat, against the look
  const dx = entity.getX() - at.x()
  const dz = entity.getZ() - at.z()
  const length = Math.sqrt(dx * dx + dz * dz)
  const look = entity.getViewVector(1)
  if (length > 0 && (dx * look.x() + dz * look.z()) / length >= 0) return false
  if (raised === 'egsf:triform_sword') skTowerGuarded(entity, amount)
  else skGuarded(entity, amount)
  return true
}

// 永晝: charge as the old shield gave it, then the shockwave and the small war cry.
function skTowerGuarded(player, amount) {
  const state = vfStateOf(player)
  const now = player.getServer().getTickCount()
  if (amount >= 3) player.damageHeldItem('main_hand', Math.min(SK_MAX_WEAR, 1 + Math.floor(amount / 4)))
  bospCommand(player.level, player.getX(), player.getY() + 1, player.getZ(), 'playsound minecraft:item.shield.block player @a[distance=..16] ~ ~ ~ 1 0.7')
  if (now - state.blockAt >= SK_BLOCK_GAP) {
    state.blockAt = now
    const perfect = player.getTicksUsingItem() <= SK_PERFECT
    skSetCharge(player, skCharge(player) + (perfect ? 2 : 1))
    vfShowCharge(player, perfect ? '完美格擋！' : '格擋')
    if (perfect) skRepel(player)
  }
  if (now - (state.waveAt || -SK_TOWER.cooldown) < SK_TOWER.cooldown) return
  state.waveAt = now
  skShockwave(player)
}

// Hurts all around and leaves the mobs where they are; bosses too.
let skWaving = false                        // the shockwave's own hits are no bash
function skShockwave(player) {
  const x = player.getX()
  const y = player.getY()
  const z = player.getZ()
  const uuid = String(player.getStringUuid())
  const hit = skTargets(player, SK_TOWER.range)
  skWaving = true
  try {
    hit.forEach(mob => skWave(player, mob, uuid))
  } finally {
    skWaving = false
  }
  skTowerRally(player)
  bospCommand(player.level, x, y + 0.2, z, `particle minecraft:dust ${skColour(player)} 1.6 ~ ~ ~ 1.6 0.05 1.6 0 60 force`)
  bospCommand(player.level, x, y + 0.2, z, 'particle minecraft:sonic_boom ~ ~0.8 ~ 0 0 0 0 1 force')
  bospCommand(player.level, x, y, z, 'playsound minecraft:entity.warden.sonic_boom player @a[distance=..24] ~ ~ ~ 0.5 1.4')
  bospCommand(player.level, x, y, z, 'playsound minecraft:item.goat_horn.sound.0 player @a[distance=..32] ~ ~ ~ 0.6 1.3')
  vfShowCharge(player, `震波：${hit.length} 隻轉向你`)
}

function skWave(player, mob, uuid) {
  const before = mob.getDeltaMovement()
  skHit(player, mob, SK_TOWER.damage)
  mob.setDeltaMovement(before)              // no push (Project Maintainer, 2026-12-21)
  mob.hurtMarked = true
  if (shouldTaunt(mob, player)) startTaunt(mob, player, uuid, SK_TOWER.taunt)
}

function skTowerRally(player) {
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(SK_TOWER.rally)).forEach(ally => {
    if (ally.isPlayer() && ally.isAlive() && !ally.isSpectator()) ally.potionEffects.add('minecraft:regeneration', SK_TOWER.regen * 20, 0)
  })
}

// A shield bash knocks back what it hits; bosses stay put.
function skBash(mob, source) {
  const player = source.getActual()
  if (!player || !player.isPlayer() || String(source.getType()) !== 'player' || mob.isPlayer()) return
  if (skWaving || String(player.getMainHandItem().getId()) !== 'egsf:triform_sword' || bospIsBoss(mob)) return
  if (vfStateOf(player).busy > player.getServer().getTickCount()) return
  bospLater(player, 1, () => {
    if (!mob.isAlive()) return
    mob.knockback(SK_TOWER.bash, player.getX() - mob.getX(), player.getZ() - mob.getZ())
    mob.hurtMarked = true
  })
}

function skGuarded(player, amount) {
  const state = vfStateOf(player)
  const now = player.getServer().getTickCount()
  if (amount >= 3) player.damageHeldItem('main_hand', Math.min(SK_MAX_WEAR, 1 + Math.floor(amount / 4)))
  bospCommand(player.level, player.getX(), player.getY() + 1, player.getZ(), 'playsound minecraft:item.shield.block player @a[distance=..16] ~ ~ ~ 1 0.8')
  if (now - state.blockAt >= SK_BLOCK_GAP) {
    state.blockAt = now
    skSetCharge(player, skCharge(player) + 1)
  }
  const wait = Item.of(SK_GUARD_WAIT).getItem()
  if (player.getCooldowns().isOnCooldown(wait)) return
  // from now on, so that letting go early does not get around it
  player.getCooldowns().addCooldown(wait, SK_GUARD.hold + SK_GUARD.cooldown)
  bospLater(player, SK_GUARD.hold, () => {
    if (player.isUsingItem() && String(player.getUseItem().getId()) === 'egsf:triform_greatsword') player.stopUsingItem()
  })
  skCounter(player)
}

// A click while the guard waits; the use itself is refused in the startup script.
function skGuardWaits(player) {
  const left = vfCooldown(player, Item.of(SK_GUARD_WAIT).getItem()).left
  if (left > 0) vfShowCharge(player, `格擋還要 ${Math.ceil(left / 20)} 秒`)
}

// Answers at once (SK_QUICK), with the charge held then, and leaves it.
function skCounter(player) {
  const charge = skCharge(player)
  skTell(player, 'counter')
  skTrail(player, 'sweep', charge, SK_QUICK.counter)
  bospLater(player, SK_QUICK.counter, () => {
    if (player.isAlive() && String(player.getMainHandItem().getId()) === 'egsf:triform_greatsword') skSweepBlow(player, charge, '反劈')
  })
}

// ---- claw spear
// Called every tick of the pull, so it ends at the same place however far the
// mob was and wherever the player steps. One push alone left mobs 2.7 to 3.6
// blocks away.
function skPull(player, mob, first) {
  const dx = player.getX() - mob.getX()
  const dz = player.getZ() - mob.getZ()
  const distance = Math.sqrt(dx * dx + dz * dz)
  const way = distance - SK_THRUST.stop - mob.getBbWidth() / 2
  const speed = way <= 0 ? 0 : Math.min(1.2, way * 0.45)
  const up = first ? 0.33 + Math.min(0.5, Math.max(0, player.getY() - mob.getY()) * 0.15) : mob.getDeltaMovement().y()
  mob.setDeltaMovement(new EN_VEC3(distance > 0 ? dx / distance * speed : 0, up, distance > 0 ? dz / distance * speed : 0))
  mob.hurtMarked = true
}

function skThrustBlow(player) {
  const hit = skInLine(player, SK_THRUST.range, SK_THRUST.width).slice(0, SK_THRUST.targets)
  const look = player.getLookAngle()
  let boss = false
  hit.forEach(mob => {
    skHit(player, mob, SK_THRUST.damage)
    if (bospIsBoss(mob)) boss = true
    else mob.setDeltaMovement(new EN_VEC3(0, 0, 0))   // hooked, until the pull
    if (typeof mob.setTarget === 'function') mob.setTarget(player)
  })
  for (let i = 1; i <= SK_THRUST.range; i++) {
    bospCommand(player.level, player.getX() + look.x() * i, player.getEyeY() - 0.35 + look.y() * i, player.getZ() + look.z() * i, 'particle minecraft:electric_spark ~ ~ ~ 0.08 0.08 0.08 0.1 4 force')
  }
  bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound minecraft:item.trident.throw player @a[distance=..24] ~ ~ ~ 1 0.8')
  if (hit.length === 0) return vfShowCharge(player, '突刺落空')
  const strong = boss || hit.length >= 3
  player.potionEffects.add('minecraft:absorption', SK_THRUST.shieldSeconds * 20, strong ? 1 : 0)
  bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound minecraft:block.chain.place player @a[distance=..24] ~ ~ ~ 1.2 0.7')
  skHaul(player, hit)
  skSetCharge(player, skCharge(player) + 1)
  vfShowCharge(player, `抓到 ${hit.length} 隻，奪得 ${strong ? 4 : 2} 顆護盾心`)
}

// The chain shows for 12 ticks and pulls tight after SK_HAUL.
function skHaul(player, hit) {
  for (let t = 1; t <= 12; t += 2) skHaulLater(player, hit, t)
  for (let t = 0; t < SK_HAUL_TICKS; t++) skPullLater(player, hit, t)
  bospLater(player, SK_HAUL, () => {
    bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound minecraft:item.trident.return player @a[distance=..24] ~ ~ ~ 1 0.7')
  })
}

function skPullLater(player, hit, tick) {
  bospLater(player, SK_HAUL + tick, () => hit.forEach(mob => {
    if (player.isAlive() && mob.isAlive() && !bospIsBoss(mob)) skPull(player, mob, tick === 0)
  }))
}

function skHaulLater(player, hit, ticks) {
  bospLater(player, ticks, () => hit.forEach(mob => {
    if (mob.isAlive()) skChain(player, mob)
  }))
}

// Grey links with a spark of the tier's colour, from the spear to the mob.
function skChain(player, mob) {
  const look = player.getLookAngle()
  const x = player.getX() + look.x() * 1.2
  const y = player.getY() + 1.1
  const z = player.getZ() + look.z() * 1.2
  const dx = mob.getX() - x
  const dy = mob.getY() + mob.getBbHeight() / 2 - y
  const dz = mob.getZ() - z
  const links = Math.min(16, Math.max(2, Math.ceil(Math.sqrt(dx * dx + dy * dy + dz * dz) * 2)))
  const colour = skColour(player)
  for (let i = 0; i <= links; i++) {
    let k = i / links
    bospCommand(player.level, x + dx * k, y + dy * k, z + dz * k, `particle minecraft:dust ${i % 3 === 0 ? colour : '0.5 0.52 0.58'} 0.8 ~ ~ ~ 0 0 0 0 1 force`)
  }
}

function skThrust(player) {
  skCast(player, 'egsf:triform_spear', 'thrust', SK_THRUST.cooldown, () => skThrustBlow(player))
}

// ---- chain blade
// The first turn ends at SK_WINDUP + turnTicks / 2 or so; the second one
// turnTicks later. The chain turns 51 degrees a tick (WHIRL in
// build_triform_poses.py), from 150 degrees to the right at tick 8.
function skWhirl(player) {
  if (vfStateOf(player).busy > player.getServer().getTickCount()) return
  const colour = skColour(player)
  for (let t = 8; t < 22; t++) skWhirlTrail(player, colour, t)
  for (let n = 1; n < SK_WHIRL.turns; n++) skWhirlLater(player, SK_WINDUP + n * SK_WHIRL.turnTicks)
  skCast(player, 'egsf:triform_chain', 'whirl', SK_WHIRL.cooldown, () => skWhirlTurn(player, false))
}

function skWhirlLater(player, ticks) {
  bospLater(player, ticks, () => {
    if (player.isAlive() && String(player.getMainHandItem().getId()) === 'egsf:triform_chain') skWhirlTurn(player, true)
  })
}

function skWhirlTurn(player, burst) {
  const hit = skTargets(player, SK_WHIRL.range)
  hit.forEach(mob => {
    let burning = burst && lpBurns(mob) && lpFire(player)
    skHit(player, mob, SK_WHIRL.damage)
    if (burning) skBurst(player, mob)
    if (!bospIsBoss(mob)) skDragIn(player, mob)
    mob.potionEffects.add('minecraft:slowness', 60, 2)
  })
  bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound bettercombat:staff_spin player @a[distance=..24] ~ ~ ~ 1 0.7')
  bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound minecraft:block.chain.hit player @a[distance=..24] ~ ~ ~ 1 0.8')
  if (hit.length > 0) skSetCharge(player, skCharge(player) + 1)
  vfShowCharge(player, hit.length > 0 ? `甩鎖 ${hit.length} 隻` : '甩鎖落空')
}

// The hit's own knockback threw mobs at the edge out of the second turn (server
// probe, 2026-12-19). The chain drags them in a little instead.
function skDragIn(player, mob) {
  const dx = player.getX() - mob.getX()
  const dz = player.getZ() - mob.getZ()
  const distance = Math.sqrt(dx * dx + dz * dz)
  const speed = distance > 2 ? 0.3 : 0
  mob.setDeltaMovement(new EN_VEC3(distance > 0 ? dx / distance * speed : 0, 0.1, distance > 0 ? dz / distance * speed : 0))
  mob.hurtMarked = true
}

function skWhirlTrail(player, colour, tick) {
  bospLater(player, tick, () => {
    skWhirlArc(player, colour, player.getYaw() + 150 - (tick - 8) * 51.43)
  })
}

function skWhirlArc(player, colour, start) {
  for (let i = 0; i < 4; i++) {
    let angle = (start - i * 12.86) * 0.017453292
    bospCommand(player.level, player.getX() - Math.sin(angle) * 4.3, player.getY() + 1, player.getZ() + Math.cos(angle) * 4.3, `particle minecraft:dust ${colour} 1.2 ~ ~ ~ 0.15 0.05 0.15 0 4 force`)
    bospCommand(player.level, player.getX() - Math.sin(angle) * 4.1, player.getY() + 1, player.getZ() + Math.cos(angle) * 4.1, `particle minecraft:${lpFire(player) ? lpFlame(lpAir(player)) : 'end_rod'} ~ ~ ~ 0.2 0.08 0.2 0.01 3 force`)
  }
}

// ---- banner spear
// player uuid -> { owner, level, x, y, z, until, bonus, guard, mana, flame,
// flameAt, colour, tag }, one each. The
// banner that stands there is an item display (vanilla 1.19.4+) with the weapon
// itself, so it waves and has the tier's colours; it only looks like it.
const skBanners = {}
let skBannerCount = 0

function skPlant(player) {
  if (vfStateOf(player).busy > player.getServer().getTickCount()) return
  const charge = skCharge(player)
  skSetCharge(player, 0)
  skCast(player, 'egsf:triform_banner', 'plant', SK_BANNER.cooldown, () => skPlantBlow(player, charge))
}

function skPlantBlow(player, charge) {
  const yaw = player.getYaw() * 0.017453292
  const x = player.getX() - Math.sin(yaw) * 0.9
  const z = player.getZ() + Math.cos(yaw) * 0.9
  const y = player.getY()
  const key = String(player.getStringUuid())
  const colour = skColour(player)
  const now = player.getServer().getTickCount()
  const worth = pair => pair[0] + pair[1] * charge
  skTargets(player, SK_BANNER.slamRange).forEach(mob => skHit(player, mob, SK_BANNER.slam))
  if (skBanners[key]) skFoldBanner(key)
  skBannerCount++
  const tag = `${SK_BANNER_TAG}_${skBannerCount}`
  const banner = {
    owner: player, level: player.level, x: x, y: y, z: z, until: now + SK_BANNER.ticks, colour: colour, tag: tag,
    bonus: worth(SK_BANNER.damage), guard: worth(SK_BANNER.guard), mana: worth(SK_BANNER.mana),
    // the weapon may be another form when it burns
    flame: player.getAttributeTotalValue('minecraft:generic.attack_damage') * SK_BANNER.flame, flameAt: now + 10,
    star: lpStarred(player.getMainHandItem()), air: lpAirAt(player.level, x, y, z)      // eg_lost_power.js
  }
  skBanners[key] = banner
  // the model is 47 units tall, 4.7 blocks at this scale: lift its foot to just
  // under the ground. The flag is then 2 to 3 blocks up, above everybody's head.
  bospCommand(player.level, x, y, z, `summon minecraft:item_display ~ ~ ~ {Tags:["${SK_BANNER_TAG}","${tag}"],Rotation:[${player.getYaw().toFixed(1)}f,0f],item_display:"none",item:{id:"egsf:triform_banner",Count:1b,tag:{EgTier:"${skTier(player)}"}},brightness:{sky:15,block:12},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,2.2f,0f],scale:[1.6f,1.6f,1.6f]}}`)
  bospCommand(player.level, x, y, z, `particle minecraft:dust ${colour} 1.6 ~ ~1.8 ~ 0.4 1.2 0.4 0 50 force`)
  bospCommand(player.level, x, y, z, 'particle minecraft:electric_spark ~ ~0.2 ~ 0.6 0.1 0.6 0.5 24 force')
  bospCommand(player.level, x, y, z, 'playsound minecraft:item.trident.hit_ground player @a[distance=..32] ~ ~ ~ 1.2 0.7')
  bospCommand(player.level, x, y, z, 'playsound minecraft:block.beacon.activate player @a[distance=..32] ~ ~ ~ 0.9 1.5')
  skBannerAura(player.getServer())
  player.level.getPlayers().forEach(ally => skBannerShield(banner, ally, charge))
  vfShowCharge(player, `插旗：傷害 +${Math.round(banner.bonus * 100)}%、減傷 ${Math.round(banner.guard * 100)}%、魔力恢復 +${Math.round(banner.mana * 100)}%`)
}

// Once, when the banner goes in.
function skBannerShield(banner, ally, charge) {
  if (ally.isSpectator() || !ally.isAlive() || !skNearBanner(banner, ally, SK_BANNER.radius)) return
  ally.potionEffects.add('minecraft:absorption', SK_BANNER.shieldTicks, charge >= SK_BANNER.strong ? 1 : 0)
}

function skFoldBanner(key) {
  const banner = skBanners[key]
  delete skBanners[key]
  bospCommand(banner.level, banner.x, banner.y, banner.z, `kill @e[type=minecraft:item_display,tag=${banner.tag}]`)
  bospCommand(banner.level, banner.x, banner.y, banner.z, `particle minecraft:dust ${banner.colour} 1.3 ~ ~1.4 ~ 0.3 0.8 0.3 0 24 force`)
}

// Who stands near a banner right now. The best one counts, they do not add up.
function skBannerAura(server) {
  const now = server.getTickCount()
  Object.keys(skBanners).forEach(key => {
    if (skBanners[key].until <= now) skFoldBanner(key)
  })
  const banners = Object.keys(skBanners).map(key => skBanners[key])
  global.EG_BANNER.clear()
  global.EG_BANNER_GUARD.clear()
  Object.keys(skRallied).forEach(uuid => { skRallied[uuid].stays = false })
  banners.forEach(banner => {
    skBannerRing(banner)
    if (banner.flameAt <= now) skBannerBurns(banner, now)
    banner.level.getPlayers().forEach(player => skRally(banner, player))
  })
  Object.keys(skRallied).forEach(uuid => {
    if (!skRallied[uuid].stays) skUnrally(uuid)
  })
}

function skNearBanner(banner, entity, radius) {
  const dx = entity.getX() - banner.x
  const dz = entity.getZ() - banner.z
  return Math.abs(entity.getY() - banner.y) <= 5 && dx * dx + dz * dz <= radius * radius
}

function skRally(banner, player) {
  if (player.isSpectator() || !player.isAlive() || !skNearBanner(banner, player, SK_BANNER.radius)) return
  const now = global.EG_BANNER.get(player)
  if (now !== null && now !== undefined && Number(now) >= banner.bonus) return
  global.EG_BANNER.put(player, banner.bonus)
  global.EG_BANNER_GUARD.put(player, banner.guard)
  skRallyBody(player, banner.mana)
  // Regeneration heals when its time left is a multiple of 50 ticks, so adding
  // it again before it has run out would never heal.
  if (!player.potionEffects.isActive('minecraft:regeneration')) player.potionEffects.add('minecraft:regeneration', 100, 0, true, true)
  bospCommand(banner.level, player.getX(), player.getY(), player.getZ(), `particle minecraft:dust ${banner.colour} 0.7 ~ ~0.3 ~ 0.3 0.15 0.3 0 3 force`)
}

// The two bonuses that sit on the player: mana, and a firm stand for Vanguards.
// player uuid -> { player, mana, stays }. They are transient, so a new body
// after death or a new login starts without them.
const skRallied = {}

function skRallyBody(player, mana) {
  const uuid = String(player.getStringUuid())
  const old = skRallied[uuid]
  if (old && old.mana === mana && old.player.getId() === player.getId()) {
    old.stays = true
    return
  }
  player.modifyAttribute('irons_spellbooks:mana_regen', SK_BANNER_ID, mana, 'multiply_base')
  if (vgStages.has(player, VG_CLASS)) player.modifyAttribute('minecraft:generic.knockback_resistance', SK_BANNER_ID, SK_BANNER.stand, 'addition')
  skRallied[uuid] = { player: player, mana: mana, stays: true }
}

function skUnrally(uuid) {
  const player = skRallied[uuid].player
  delete skRallied[uuid]
  player.removeAttribute('irons_spellbooks:mana_regen', SK_BANNER_ID)
  player.removeAttribute('minecraft:generic.knockback_resistance', SK_BANNER_ID)
}

// ---- starflame
// No fire without air, but for a weapon with a star in it (eg_lost_power.js).
function skBannerBurns(banner, now) {
  banner.air = lpAirAt(banner.level, banner.x, banner.y, banner.z)
  if (banner.air || banner.star) skStarflame(banner, now)
}

// The banner burns the mobs close to it. In the planter's name, but no melee
// hit (enMuted), no shove, and it leaves the mob open to everybody's next hit.
function skStarflame(banner, now) {
  banner.flameAt = now + SK_BANNER.flameEvery
  const owner = banner.owner
  if (owner.isRemoved() || !owner.isAlive() || String(owner.level.dimension) !== String(banner.level.dimension)) return
  const r = SK_BANNER.flameRadius
  let shown = 0
  banner.level.getEntitiesWithin(AABB.of(banner.x - r, banner.y - 5, banner.z - r, banner.x + r, banner.y + 5, banner.z + r)).forEach(mob => {
    if (!surgeIsHostile(mob) || !skNearBanner(banner, mob, r + mob.getBbWidth() / 2)) return
    skStarburn(owner, mob, banner.flame)
    if (shown++ < 16) skStarfall(banner, mob)
  })
  skFlameRing(banner, r)
}

function skStarburn(owner, mob, damage) {
  const wait = mob.invulnerableTime
  const motion = mob.getDeltaMovement()
  mob.invulnerableTime = 0
  enMuted = true
  try {
    mob.attack(owner.damageSources().playerAttack(owner), damage)
  } finally {
    enMuted = false
  }
  mob.invulnerableTime = wait
  mob.setDeltaMovement(motion)
}

function skStarfall(banner, mob) {
  const y = mob.getY() + mob.getBbHeight()
  bospCommand(banner.level, mob.getX(), y, mob.getZ(), `particle minecraft:dust ${banner.colour} 1.3 ~ ~0.8 ~ 0.1 0.8 0.1 0 14 force`)
  bospCommand(banner.level, mob.getX(), y, mob.getZ(), `particle minecraft:${lpFlame(banner.air)} ~ ~-0.4 ~ 0.25 0.3 0.25 0.04 10 force`)
}

function skFlameRing(banner, radius) {
  for (let i = 0; i < 24; i++) {
    let angle = i * 0.261799
    bospCommand(banner.level, banner.x + Math.cos(angle) * radius, banner.y + 0.2, banner.z + Math.sin(angle) * radius, `particle minecraft:${lpFlame(banner.air)} ~ ~ ~ 0.5 0.05 0.5 0.02 3 force`)
  }
  bospCommand(banner.level, banner.x, banner.y, banner.z, 'playsound minecraft:item.firecharge.use player @a[distance=..24] ~ ~ ~ 0.5 1.4')
}

function skBannerRing(banner) {
  for (let i = 0; i < 48; i++) {
    let angle = i * 0.1309
    bospCommand(banner.level, banner.x + Math.cos(angle) * SK_BANNER.radius, banner.y + 0.15, banner.z + Math.sin(angle) * SK_BANNER.radius, `particle minecraft:dust ${banner.colour} 1 ~ ~ ~ 0.4 0.05 0.4 0 2 force`)
  }
}

// A banner saved with its chunk has nobody who takes it down again.
function skIsLostBanner(entity) {
  const tags = entity.getTags()
  return tags.contains(SK_BANNER_TAG) && !Object.keys(skBanners).some(key => tags.contains(skBanners[key].tag))
}

// ---- scythe
// mob uuid -> { count, until }. A mark belongs to the mob, whoever put it there.
const skMarks = {}
let skReaping = false

function skMarksOn(mob) {
  const mark = skMarks[String(mob.getStringUuid())]
  return mark && mark.until > mob.getServer().getTickCount() ? mark.count : 0
}

function skMark(player, mob) {
  const count = Math.min(SK_MARKS.most, skMarksOn(mob) + 1)
  skMarks[String(mob.getStringUuid())] = { count: count, until: mob.getServer().getTickCount() + SK_MARKS.ticks }
  skShowMarks(player, mob, count)
  player.setStatusMessage(count >= SK_MARKS.most ? Text.aqua(`印記 ${count}/${SK_MARKS.most}：可以收割了`) : Text.gold(`印記 ${count}/${SK_MARKS.most}`))
}

// One spark for each mark, in a bow over the mob's head.
function skShowMarks(player, mob, count) {
  const colour = skColour(player)
  const yaw = player.getYaw() * 0.017453292
  for (let i = 0; i < count; i++) {
    let side = (i - (count - 1) / 2) * 0.28
    bospCommand(player.level, mob.getX() + Math.cos(yaw) * side, mob.getY() + mob.getBbHeight() + 0.45 - side * side * 0.35, mob.getZ() + Math.sin(yaw) * side, `particle minecraft:dust ${colour} 1.1 ~ ~ ~ 0 0 0 0 2 force`)
  }
}

function skReap(player) {
  if (vfStateOf(player).busy > player.getServer().getTickCount()) return
  skTrail(player, 'reap', 2)
  skCast(player, 'egsf:triform_scythe', 'reap', SK_REAP.cooldown, () => skReapBlow(player))
}

function skReapBlow(player) {
  const hit = skTargets(player, SK_REAP.range).filter(mob => skInFront(player, mob, -0.2))
  let taken = 0
  let full = false
  hit.forEach(mob => {
    let marks = skMarksOn(mob)
    delete skMarks[String(mob.getStringUuid())]
    taken += marks
    if (marks >= SK_MARKS.most) full = true
    if (marks > 0) skReapSparks(player, mob, marks)
    skReapHit(player, mob, SK_REAP.damage + SK_REAP.perMark * marks)
  })
  const heal = Math.min(SK_REAP.healMost, taken * SK_REAP.heal)
  if (heal > 0) {
    player.heal(heal)
    bospCommand(player.level, player.getX(), player.getY() + 1, player.getZ(), 'particle minecraft:heart ~ ~0.6 ~ 0.4 0.3 0.4 0 3 force')
  }
  bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound bettercombat:scythe_slash player @a[distance=..24] ~ ~ ~ 1.2 0.7')
  if (full) skSetCharge(player, skCharge(player) + 1)
  vfShowCharge(player, taken > 0 ? `收割 ${taken} 個印記，回復 ${heal / 2} 顆心` : hit.length > 0 ? '收割（沒有印記）' : '收割落空')
}

// The cut itself must not leave a new mark.
function skReapHit(player, mob, factor) {
  skReaping = true
  try {
    skHit(player, mob, factor)
  } finally {
    skReaping = false
  }
}

function skReapSparks(player, mob, marks) {
  const y = mob.getY() + mob.getBbHeight() / 2
  bospCommand(player.level, mob.getX(), y, mob.getZ(), `particle minecraft:dust ${skColour(player)} 1.4 ~ ~ ~ 0.35 0.45 0.35 0 ${marks * 6} force`)
  bospCommand(player.level, mob.getX(), y, mob.getZ(), `particle minecraft:soul_fire_flame ~ ~ ~ 0.3 0.4 0.3 0.05 ${marks * 4} force`)
  bospCommand(player.level, mob.getX(), y, mob.getZ(), `particle minecraft:soul ~ ~ ~ 0.25 0.3 0.25 0.04 ${marks} force`)
  bospCommand(player.level, mob.getX(), y, mob.getZ(), 'playsound minecraft:particle.soul_escape player @a[distance=..24] ~ ~ ~ 1.5 0.9')
  if (marks >= SK_MARKS.most) bospCommand(player.level, mob.getX(), y, mob.getZ(), 'playsound minecraft:block.amethyst_block.break player @a[distance=..24] ~ ~ ~ 1.2 0.6')
}

function skFadeMarks(server) {
  const now = server.getTickCount()
  Object.keys(skMarks).forEach(key => {
    if (skMarks[key].until <= now) delete skMarks[key]
  })
}

// ---- twin swords
function skDash(player) {
  if (vfStateOf(player).busy > player.getServer().getTickCount() || player.isPassenger()) return
  skCast(player, 'egsf:triform_twin', 'dash', SK_DASH.cooldown, () => skDashBlow(player))
}

function skDashBlow(player) {
  const cut = {}
  bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound minecraft:item.trident.riptide_1 player @a[distance=..24] ~ ~ ~ 0.7 1.5')
  skDashCut(player, cut)
  for (let t = 1; t < SK_DASH.ticks; t++) bospLater(player, t, () => skDashCut(player, cut))
  bospLater(player, SK_DASH.ticks, () => skDashEnd(player, Object.keys(cut).length))
}

// Wherever the player is right now; every mob once for each dash.
function skDashCut(player, cut) {
  if (!player.isAlive()) return
  skDashTrail(player)
  skTargets(player, SK_DASH.width).forEach(mob => {
    let uuid = String(mob.getStringUuid())
    if (cut[uuid]) return
    cut[uuid] = true
    skHit(player, mob, SK_DASH.damage)
    let y = mob.getY() + mob.getBbHeight() / 2
    bospCommand(player.level, mob.getX(), y, mob.getZ(), 'particle minecraft:sweep_attack ~ ~ ~ 0.1 0.1 0.1 0 1 force')
    bospCommand(player.level, mob.getX(), y, mob.getZ(), 'playsound bettercombat:sword_slash player @a[distance=..24] ~ ~ ~ 1 1.3')
  })
}

// Dawn's light on the right, dusk's on the left.
function skDashTrail(player) {
  const yaw = player.getYaw() * 0.017453292
  ;[[1, SK_DAWN_LIGHT], [-1, SK_DUSK_LIGHT]].forEach(side => {
    const x = player.getX() - Math.cos(yaw) * 0.8 * side[0]
    const z = player.getZ() - Math.sin(yaw) * 0.8 * side[0]
    bospCommand(player.level, x, player.getY() + 0.9, z, `particle minecraft:dust ${side[1]} 1.2 ~ ~ ~ 0.15 0.15 0.15 0 10 force`)
  })
}

function skDashEnd(player, count) {
  if (!player.isAlive()) return
  if (count > 0) {
    skSetCharge(player, skCharge(player) + 1)
    if (String(player.getMainHandItem().getId()) === 'egsf:triform_twin') player.getCooldowns().addCooldown(player.getMainHandItem().getItem(), SK_DASH.again)
  }
  vfShowCharge(player, count > 0 ? `穿過 ${count} 隻，很快就能再衝` : '衝刺')
}

// 晨昏絕響 (once 星爆連斬; the key stays starburst): no item cooldown, the dash
// keeps its own. The 3-second lock on the other forms comes from state.cast, as
// an item cooldown would give it.
function skStarburst(player) {
  const state = vfStateOf(player)
  const now = player.getServer().getTickCount()
  if (state.busy > now || player.isPassenger()) return
  if ((state.starEnd || 0) > now) {
    vfShowCharge(player, `晨昏絕響還要 ${Math.ceil((state.starEnd - now) / 20)} 秒`)
    return
  }
  const charge = skCharge(player)
  const world = String(player.level.dimension)
  skSetCharge(player, 0)
  state.starEnd = now + SK_STAR.cooldown
  state.cast = Math.max(state.cast, now)
  state.busy = now + SK_BUSY.starburst
  skTell(player, 'starburst')
  bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound minecraft:item.trident.riptide_2 player @a[distance=..24] ~ ~ ~ 0.6 1.7')
  for (let k = 0; k < global.EG_STAR.hits.length; k++) skStarLater(player, k, charge, world)
}

// A function of its own, so each cut keeps its own k: a let in a Rhino loop is one variable for all.
function skStarLater(player, k, charge, world) {
  bospLater(player, global.EG_STAR.hits[k], () => skStarCut(player, k, charge, world))
}

function skStarCut(player, k, charge, world) {
  if (!player.isAlive() || player.isRemoved() || String(player.level.dimension) !== world) return
  if (String(player.getMainHandItem().getId()) !== 'egsf:triform_twin') return
  const last = k === global.EG_STAR.hits.length - 1
  const hit = skTargets(player, SK_STAR.range).filter(mob => skInFront(player, mob, 0))
  hit.forEach(mob => skStarHit(player, mob, charge, last))
  skStarShow(player, k, hit)
  SK_STAR_SOUNDS.filter(sound => sound.cuts.indexOf(k) >= 0).forEach(sound => {
    bospCommand(player.level, player.getX(), player.getY() + 1, player.getZ(), `playsound ${sound.id} player @a[distance=..24] ~ ~ ~ ${sound.loud} ${(sound.pitch + (k % 2) * 0.08).toFixed(2)}`)
  })
  if (last) vfShowCharge(player, `晨昏絕響：${k + 1} 連斬${charge > 0 ? `，用掉 ${charge} 格充能` : ''}`)
}

// Only the last cut pushes: the player stands still for the move, and the push
// of the first ones would carry the enemy out of reach of the rest.
function skStarHit(player, mob, charge, last) {
  const before = mob.getDeltaMovement()
  skHit(player, mob, SK_STAR.damage * (1 + SK_STAR.perCharge * charge))
  if (last) return
  mob.setDeltaMovement(before)
  mob.hurtMarked = true
}

// The slashes are the clients' own (eg_vanguard_forms_slash.js); they only have
// to hear which mobs were hit.
function skStarShow(player, k, hit) {
  if (hit.length === 0) return
  const light = k % 2 === 0 ? SK_DAWN_LIGHT : SK_DUSK_LIGHT
  const count = k === global.EG_STAR.hits.length - 1 ? 24 : 5
  const at = []
  hit.slice(0, SK_STAR.lines).forEach(mob => {
    let y = mob.getY() + mob.getBbHeight() * 0.6
    at.push(mob.getX().toFixed(2), y.toFixed(2), mob.getZ().toFixed(2))
    bospCommand(player.level, mob.getX(), y, mob.getZ(), `particle minecraft:dust ${light} 1.1 ~ ~ ~ 0.3 0.4 0.3 0 ${count} force`)
  })
  const data = { cut: k, at: at.join(',') }
  player.getServer().getPlayerList().getPlayers().forEach(other => {
    if (String(other.level.dimension) === String(player.level.dimension) && other.distanceToSqr(player) < 4096) other.sendData('egsf_star_hit', data)
  })
}

// ---- fire
// Any hit with the chain blade in hand (the scythe's marks go the same way), Better Combat's swings and the whirl
// alike. The fire damage comes a tick later: this runs before the hit itself
// counts. in_fire respects armor and has no attacker, so it cannot call itself.
function skKindle(mob, source) {
  const player = source.getActual()
  // a blast or starflame is no hit with the weapon in hand
  if (enMuted || !player || !player.isPlayer() || String(source.getType()) !== 'player' || mob.isPlayer()) return
  const id = String(player.getMainHandItem().getId())
  if (id === 'egsf:triform_scythe' && !skReaping) skMark(player, mob)
  if (id.indexOf('egsf:triform_') === 0) lpHit(player)
  if (id !== 'egsf:triform_chain' || !lpFire(player)) return
  lpKindle(player, mob, SK_FIRE.seconds)
  bospLater(player, 1, () => skBurn(player, mob, SK_FIRE.share))
}

function skBurn(player, mob, share) {
  if (!mob.isAlive()) return
  const wait = mob.invulnerableTime
  mob.invulnerableTime = 0
  mob.attack(player.damageSources().inFire(), player.getAttributeTotalValue('minecraft:generic.attack_damage') * share)
  mob.invulnerableTime = wait
  bospCommand(player.level, mob.getX(), mob.getY() + mob.getBbHeight() / 2, mob.getZ(), `particle minecraft:${lpFlame(lpAir(player))} ~ ~ ~ 0.25 0.35 0.25 0.02 6 force`)
}

function skBurst(player, mob) {
  skBurn(player, mob, SK_FIRE.burst)
  const y = mob.getY() + mob.getBbHeight() / 2
  bospCommand(player.level, mob.getX(), y, mob.getZ(), `particle minecraft:${lpFlame(lpAir(player))} ~ ~ ~ 0.3 0.4 0.3 0.12 26 force`)
  bospCommand(player.level, mob.getX(), y, mob.getZ(), `particle minecraft:${lpAir(player) ? 'lava' : 'end_rod'} ~ ~ ~ 0.2 0.2 0.2 0 4 force`)
  bospCommand(player.level, mob.getX(), y, mob.getZ(), 'playsound minecraft:item.firecharge.use player @a[distance=..24] ~ ~ ~ 0.7 0.8')
}

// A fan of flames where the chain sweeps past, when a swing lands.
function skSwingFlames(player) {
  if (!lpFire(player)) return
  const yaw = player.getYaw()
  for (let i = -3; i <= 3; i++) {
    let angle = (yaw + i * 20) * 0.017453292
    bospCommand(player.level, player.getX() - Math.sin(angle) * 4.1, player.getY() + 1, player.getZ() + Math.cos(angle) * 4.1, `particle minecraft:${lpFlame(lpAir(player))} ~ ~ ~ 0.2 0.1 0.2 0.01 4 force`)
  }
}

// ---- events
// A right click on the transform bench or the repair bench is not meant for the
// weapon. The repair bench cancels the item use itself, but handlers for one
// item, like these, run before that one.
function skUse(player, skill) {
  if (!vlAtBench(player) && !rbJustClickedBench(player)) skill(player)
}

// In the off hand the weapon is only waiting to be engraved (eg_engravings.js).
function skClicked(event, skill) {
  if (String(event.getHand()) === 'MAIN_HAND') skUse(event.player, skill)
}

function skGuard(label, action) {
  try {
    action()
  } catch (e) {
    console.error(`[eg_vanguard_forms_skills] ${label}: ${e}`)
  }
}

function skTick(player) {
  if (!player.getServer()) return
  vfBindOffhand(player)
  if (player.getServer().getTickCount() % 4 === 0) skSweepBound(player)
}

function skDropBound(player) {
  if (vfIsBound(vfOffhand(player))) player.setOffHandItem(SK_EMPTY)
}

function skIsBoundEntity(entity) {
  return vfIsBound(entity.getItem())
}

global.EG_FORM_BLOCKED = (entity, source, amount) => skGuard('block', () => skBlocked(entity, source, amount))

// Sneak + right click sweeps; a plain one starts the guard, so the use goes on.
// cancel() ends the handler by throwing, so it stays outside try/catch.
function skGreatswordClick(event) {
  if (!event.player.isShiftKeyDown()) {
    skGuard('guard wait', () => skClicked(event, skGuardWaits))
    return false
  }
  skGuard('sweep', () => skClicked(event, skSweep))
  return true
}
ItemEvents.rightClicked('egsf:triform_greatsword', event => {
  if (skGreatswordClick(event)) event.cancel()
})
ItemEvents.rightClicked('egsf:triform_spear', event => skGuard('thrust', () => skClicked(event, skThrust)))
ItemEvents.rightClicked('egsf:triform_chain', event => skGuard('whirl', () => skClicked(event, skWhirl)))
ItemEvents.rightClicked('egsf:triform_banner', event => skGuard('plant', () => skClicked(event, skPlant)))
ItemEvents.rightClicked('egsf:triform_scythe', event => skGuard('reap', () => skClicked(event, skReap)))
ItemEvents.rightClicked('egsf:triform_twin', event => skGuard('dash', () => skClicked(event, event.player.isShiftKeyDown() ? skStarburst : skDash)))
ServerEvents.tick(event => {
  if (event.server.getTickCount() % 10 === 0) skGuard('banner', () => skBannerAura(event.server))
  if (event.server.getTickCount() % 40 === 0) skGuard('marks', () => skFadeMarks(event.server))
})
PlayerEvents.tick(event => skGuard('tick', () => skTick(event.player)))
// The guard first: a stopped hit is no fight for the charge either.
function skGuardEvent(event) {
  let stopped = false
  skGuard('guard', () => { stopped = skGuardHit(event.getEntity(), event.getSource(), event.getDamage()) })
  return stopped
}
EntityEvents.hurt(event => {
  if (skGuardEvent(event)) event.cancel()
})
EntityEvents.hurt(event => skGuard('charge', () => skFought(event.getEntity(), event.getSource())))
EntityEvents.hurt(event => skGuard('fire', () => skKindle(event.getEntity(), event.getSource())))
EntityEvents.hurt(event => skGuard('bash', () => skBash(event.getEntity(), event.getSource())))
EntityEvents.death('minecraft:player', event => skGuard('death', () => skDropBound(event.entity)))
// cancel() ends the handler by throwing, so it stays outside try/catch
EntityEvents.spawned('minecraft:item_display', event => {
  if (skIsLostBanner(event.entity)) event.cancel()
})
EntityEvents.spawned('minecraft:item', event => {
  if (skIsBoundEntity(event.entity)) event.cancel()
})

// A swing of the chain blade, for the other players' clients.
function skWhip(player, blow) {
  if (String(player.getMainHandItem().getId()) !== 'egsf:triform_chain') return
  const data = { id: player.getId(), blow: Math.max(0, Math.min(2000, blow)) }
  bospLater(player, Math.max(1, Math.round(data.blow / 50)), () => skSwingFlames(player))
  player.getServer().getPlayerList().getPlayers().forEach(other => {
    if (other.getId() !== player.getId() && String(other.level.dimension) === String(player.level.dimension) && other.distanceToSqr(player) < 4096) other.sendData('egsf_triform_whip', data)
  })
}

NetworkEvents.dataReceived('egsf_triform_whip', event => skGuard('whip', () => skWhip(event.player, event.data.getInt('blow'))))

// 永晝's bash swing (client eg_vanguard_forms_pose.js): only the move, for
// everybody close by; Better Combat deals the hit and skBash the knockback.
function skBashMove(player) {
  if (String(player.getMainHandItem().getId()) === 'egsf:triform_sword') skTell(player, 'bash')
}

NetworkEvents.dataReceived('egsf_triform_bash', event => skGuard('bash move', () => skBashMove(event.player)))
