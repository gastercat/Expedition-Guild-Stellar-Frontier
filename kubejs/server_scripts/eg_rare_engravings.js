// Expedition Guild: the three rare 星紋 (彼岸, 齊射, 月蝕)
//
// Project Maintainer, 2026-12-13: one per class, a very rare drop without a
// pity exchange, each mixing several effects. A probe of all three was tried in
// game the same day: approved, with more damage asked for (about +40%).
// Items, texts and shared tables: kubejs/startup_scripts/eg_engravings.js.
// Every number to balance is in RARE_FX.
//
// - higan: a melee hit plants a cursed blade that slashes 6 times while mobs
//   are pulled to it, then blood bursts around it. Half of the slash damage
//   heals the holder (the addon's own HiganbanaLifestealEvent). Every 12 s.
// - volley: reloading an empty gun, or the third arrow that hits, lines up 10
//   muskets that fire one after another, then the rifle's Chain Lightning
//   (thunderChain, eg_thunder_guns.js). Every 10 s, not spent without a target.
// - eclipse: every 300 mana spent from the spellbook sends out a crescent moon;
//   where it bursts, a giant fist comes down. Gives 60 mana back. At most every
//   10 s. Damage x spell power.
//
// The blade, muskets, moon and fist are entities of Apprentice's Codex
// (apprentice_codex-1.0.1.1+mc1.20.1; source: GitHub hexqua/apprentice_codex,
// branch 1.20.1-main), made here instead of casting its spells: Tiro Volley is
// a held spell and gives one musket per cast, and all its spells are switched
// off (startup_scripts/eg_apprentice_codex.js).
// - HiganbanaKatanaEntity(type, level, owner), setDamage, setRemainingSlashCount,
//   setFirstSlashStandby; one slash every 5 ticks, removed 10 ticks after.
// - TiroVolleyMusketEntity.setup(damage, spellLevel, fireDelay, target); level 0
//   keeps the damage given.
// - UniteLunaMoonEntity.setDamage, shoot(Vec3), getBurstKind() 2 = exploded.
// - HeavenlyFistFistEntity(type, level, owner, center, damage, radius, 0).
// They would also hit animals, villagers and players, so hits on anything that
// is not hostile are cancelled below.
//
// The black hole is Iron's (BlackHole, damage 0) and only for looks: alone it
// moved a mob 0.3 blocks in 30 ticks (local probe), so rarePull does the work.
// Bosses are not moved.
//
// TimelessGunEvents.gunReload (tacz 1.2.0, javap) fires when a reload starts;
// GunCurrentAmmoCount and HasBulletInBarrel are the gun's tags. It also runs on
// the client side in single player, hence the getServer() check.
// SpellOnCastEventJS.getManaCost (irons_spells_js 6.5, javap).
// Shared: en* (eg_engravings.js), bosp* (eg_boss_spells.js), surgeIsHostile.

const RARE_FX = {
  higan: { cooldownMs: 12000, slashes: 6, damage: 11, firstTick: 8, pullRadius: 6, pullTicks: 36, pull: 0.32, burst: 20, burstRadius: 4 },
  volley: { cooldownMs: 10000, muskets: 10, damage: 20, firstTick: 12, gapTicks: 3, range: 32, targets: 4, bowHits: 3 },
  eclipse: { cooldownMs: 10000, mana: 300, moon: 44, fist: 30, fistRadius: 4.5, refund: 60 }
}
const RARE_TAG = 'egsf_rare_engraving'
const RARE_PASS_MS = 12000
const RARE_TYPES = Java.loadClass('jp.aquafactory.apprenticecodex.registry.EntityRegistry')
const RARE_BLADE = Java.loadClass('jp.aquafactory.apprenticecodex.spell.higanbana.HiganbanaKatanaEntity')
const RARE_MUSKET = Java.loadClass('jp.aquafactory.apprenticecodex.spell.tirovolley.TiroVolleyMusketEntity')
const RARE_MOON = Java.loadClass('jp.aquafactory.apprenticecodex.spell.uniteluna.UniteLunaMoonEntity')
const RARE_FIST = Java.loadClass('jp.aquafactory.apprenticecodex.spell.heavenlyfist.HeavenlyFistFistEntity')
const RARE_GUNS = Java.loadClass('com.tacz.guns.api.TimelessAPI')
const RARE_ID = Java.loadClass('net.minecraft.resources.ResourceLocation')
const RARE_HOLE = Java.loadClass('io.redspace.ironsspellbooks.entity.spells.black_hole.BlackHole')

const rareMana = {}     // player uuid -> mana spent since the last moon
const rareArrows = {}   // player uuid -> arrows that hit since the last volley

// Adds one of the addon's entities and lets its spell damage through the
// Arcanist rule of eg_weapon_penalty.js.
function rareSpawn(player, level, entity, spell) {
  global.EG_ENGRAVING.allowSpell(player, 'apprenticecodex:' + spell, RARE_PASS_MS)
  entity.addTag(RARE_TAG)
  level.addFreshEntity(entity)
}

function rareHostiles(level, x, y, z, range) {
  const found = []
  level.getEntitiesWithin(AABB.of(x - range, y - range, z - range, x + range, y + range, z + range)).forEach(mob => {
    if (surgeIsHostile(mob) && mob.isAlive()) found.push(mob)
  })
  return found
}

// ---- 彼岸
function rareHigan(player) {
  const fx = RARE_FX.higan
  const level = player.level
  const look = player.getLookAngle()
  const blade = new RARE_BLADE(RARE_TYPES.HIGANBANA_KATANA.get(), level, player)
  blade.setDamage(fx.damage)
  blade.setRemainingSlashCount(fx.slashes)
  blade.setFirstSlashStandby(fx.firstTick)
  rareSpawn(player, level, blade, 'higanbana')
  // the middle of the slashes
  const x = blade.getX() + look.x() * 1.3
  const y = blade.getY() - 0.5
  const z = blade.getZ() + look.z() * 1.3
  const hole = new RARE_HOLE(level, player)
  hole.setRadius(4)
  hole.setDamage(0)
  hole.setDuration(fx.pullTicks)
  hole.setPos(new EN_VEC3(x, y, z))
  level.addFreshEntity(hole)
  for (let t = 2; t < fx.pullTicks; t += 3) rarePullLater(player, level, x, y, z, t)
  bospLater(player, fx.firstTick + fx.slashes * 5 + 4, () => rareBloodBurst(player, level, x, y, z))
}

function rarePullLater(player, level, x, y, z, ticks) {
  bospLater(player, ticks, () => rarePull(level, x, y, z))
}

function rarePull(level, x, y, z) {
  rareHostiles(level, x, y, z, RARE_FX.higan.pullRadius).forEach(mob => {
    const dx = x - mob.getX()
    const dz = z - mob.getZ()
    const distance = Math.sqrt(dx * dx + dz * dz)
    if (bospIsBoss(mob) || distance < 0.7) return
    const speed = Math.min(RARE_FX.higan.pull, distance / 4)
    mob.setDeltaMovement(new EN_VEC3(dx / distance * speed, 0.08, dz / distance * speed))
    mob.hurtMarked = true
  })
}

function rareBloodBurst(player, level, x, y, z) {
  bospCommand(level, x, y + 0.8, z, 'particle minecraft:dust 0.75 0.02 0.08 2.2 ~ ~ ~ 1.8 0.8 1.8 0 160 force')
  bospCommand(level, x, y + 0.8, z, 'particle minecraft:sweep_attack ~ ~ ~ 1.6 0.4 1.6 0 14 force')
  bospCommand(level, x, y, z, 'playsound irons_spellbooks:cast.generic.blood player @a[distance=..32] ~ ~ ~ 1.2 0.7')
  rareHostiles(level, x, y, z, RARE_FX.higan.burstRadius).forEach(mob => {
    mob.invulnerableTime = 0
    mob.attack(player.damageSources().indirectMagic(player, player), RARE_FX.higan.burst)
  })
}

// ---- 齊射
// Hostile mobs in sight, the ones in front of the player first, then near ones.
function rareTargets(player) {
  const look = player.getLookAngle()
  const score = {}
  const seen = rareHostiles(player.level, player.getX(), player.getY(), player.getZ(), RARE_FX.volley.range).filter(mob => player.hasLineOfSight(mob))
  seen.forEach(mob => {
    const dx = mob.getX() - player.getX()
    const dy = mob.getY() - player.getY()
    const dz = mob.getZ() - player.getZ()
    const distance = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1
    score[String(mob.getStringUuid())] = (dx * look.x() + dy * look.y() + dz * look.z()) / distance - distance / 40
  })
  return seen.sort((a, b) => score[String(b.getStringUuid())] - score[String(a.getStringUuid())])
}

// The muskets hang in an arc, left and right of the player by turns.
function rareMusket(player, index, target) {
  const fx = RARE_FX.volley
  const look = player.getLookAngle()
  const flat = Math.sqrt(look.x() * look.x() + look.z() * look.z()) || 1
  const pair = Math.floor(index / 2)
  const side = (index % 2 === 0 ? 1 : -1) * (0.8 + pair * 0.55)
  const gun = new RARE_MUSKET(RARE_TYPES.TIRO_VOLLEY_MUSKET.get(), player.level, player)
  gun.setPos(new EN_VEC3(
    player.getX() - look.z() / flat * side - look.x() / flat * 0.4,
    player.getY() + 2.3 - pair * 0.3,
    player.getZ() + look.x() / flat * side - look.z() / flat * 0.4))
  gun.setup(fx.damage, 0, fx.firstTick + index * fx.gapTicks, target)
  rareSpawn(player, player.level, gun, 'tiro_volley')
}

// Returns false when there is nothing to shoot at.
function rareVolley(player) {
  const fx = RARE_FX.volley
  const targets = rareTargets(player)
  if (targets.length === 0) return false
  for (let i = 0; i < fx.muskets; i++) rareMusket(player, i, targets[i % Math.min(targets.length, fx.targets)])
  bospLater(player, fx.firstTick + fx.muskets * fx.gapTicks + 3, () => rareVolleyEnd(player))
  return true
}

function rareVolleyEnd(player) {
  const left = player.isAlive() ? rareTargets(player) : []
  if (left.length > 0) thunderChain(player, left[0])
}

// ---- 月蝕
function rareEclipse(player) {
  const fx = RARE_FX.eclipse
  const level = player.level
  const look = player.getLookAngle()
  const power = enSpell('irons_spellbooks:magic_missile').getEntityPowerMultiplier(player)
  const moon = new RARE_MOON(RARE_TYPES.UNITE_LUNA_MOON.get(), level, player)
  moon.setDamage(fx.moon * power)
  moon.setPos(new EN_VEC3(player.getX() + look.x() * 0.9, player.getEyeY() - 0.5 + look.y() * 0.9, player.getZ() + look.z() * 0.9))
  moon.shoot(look)
  rareSpawn(player, level, moon, 'unite_luna')
  bospCommand(level, player.getX(), player.getY(), player.getZ(), 'playsound apprenticecodex:stellar_fire player @a[distance=..32] ~ ~ ~ 1 1')
  player.getServer().runCommandSilent(`mana add ${player.getName().getString()} ${fx.refund}`)
  rareWatchMoon(player, level, moon, fx.fist * power, 0)
}

function rareFist(player, level, moon, damage) {
  const center = new EN_VEC3(moon.getX(), moon.getY(), moon.getZ())
  const fist = new RARE_FIST(RARE_TYPES.HEAVENLY_FIST_FIST.get(), level, player, center, damage, RARE_FX.eclipse.fistRadius, 0)
  rareSpawn(player, level, fist, 'heavenly_fist')
}

// The moon flies for 135 ticks at most.
function rareWatchMoon(player, level, moon, damage, checks) {
  if (moon.getBurstKind() === 2) return rareFist(player, level, moon, damage)
  if (moon.isRemoved() || checks > 80) return
  bospLater(player, 2, () => rareWatchMoon(player, level, moon, damage, checks + 1))
}

// ---- triggers
function rareReady(uuid, key) {
  return !enLast[uuid + key] || Date.now() - enLast[uuid + key] >= RARE_FX[key].cooldownMs
}

function rareIsClass(player, key) {
  return player.stages.has('eg.class.' + global.EG_ENGRAVING.list[key].cls)
}

function rareStartVolley(player) {
  const uuid = String(player.getStringUuid())
  if (!rareReady(uuid, 'volley') || !rareVolley(player)) return
  enLast[uuid + 'volley'] = Date.now()
  rareArrows[uuid] = 0
}

function rareOnHurt(event) {
  const source = event.getSource()
  const player = source.getActual()
  const direct = source.getImmediate()
  if (!player || !direct || !player.isPlayer() || event.getEntity().isPlayer()) return
  const uuid = String(player.getStringUuid())
  const hit = enHitWith(player, direct)
  if (!hit || !hit.key || !RARE_FX[hit.key] || !rareIsClass(player, hit.key)) return
  if (hit.key === 'higan' && hit.weapon === 'melee' && rareReady(uuid, 'higan')) {
    enLater(player, 'higan', () => rareHigan(player))
  }
  if (hit.key === 'volley' && hit.weapon === 'bow') {
    rareArrows[uuid] = Math.min((rareArrows[uuid] || 0) + 1, RARE_FX.volley.bowHits)
    if (rareArrows[uuid] >= RARE_FX.volley.bowHits) bospLater(player, 1, () => rareStartVolley(player))
  }
}

// Open-bolt guns (Dual MAC10, MG3) have no chamber, but TaCZ can leave
// HasBulletInBarrel set on them for good and skips it for an empty reload
// (LivingEntityReload#reload, javap). Found in game, 2026-12-15.
function rareGunEmpty(gun) {
  const nbt = String(gun.nbt)
  const left = /GunCurrentAmmoCount:(\d+)/.exec(nbt)
  if (left && Number(left[1]) > 0) return false
  if (nbt.indexOf('HasBulletInBarrel:1b') < 0) return true
  const id = /GunId:"([^"]+)"/.exec(nbt)
  const index = id ? RARE_GUNS.getCommonGunIndex(new RARE_ID(id[1])) : null
  return !!index && index.isPresent() && String(index.get().getGunData().getBolt()) === 'OPEN_BOLT'
}

function rareOnReload(event) {
  const player = event.getEntity()
  if (!player.isPlayer() || !player.getServer()) return
  const gun = event.getGunItemStack()
  if (global.EG_ENGRAVING.of(gun) !== 'volley' || !rareIsClass(player, 'volley')) return
  if (rareGunEmpty(gun)) rareStartVolley(player)
}

function rareOnCast(event) {
  const player = event.getEntity()
  if (!player || !player.isPlayer() || String(event.getCastSource()) !== 'SPELLBOOK') return
  if (global.EG_ENGRAVING.of(player.getMainHandItem()) !== 'eclipse' || !rareIsClass(player, 'eclipse')) return
  const uuid = String(player.getStringUuid())
  const need = RARE_FX.eclipse.mana
  rareMana[uuid] = Math.min((rareMana[uuid] || 0) + event.getManaCost(), need)
  player.setStatusMessage(Text.lightPurple(`月蝕 ${rareMana[uuid]}／${need}`))
  if (rareMana[uuid] < need || !rareReady(uuid, 'eclipse')) return
  rareMana[uuid] = 0
  enLater(player, 'eclipse', () => rareEclipse(player))
}

EntityEvents.hurt(event => {
  try {
    rareOnHurt(event)
  } catch (e) {
    console.error(`[Expedition Guild] rare engravings (hit) failed: ${e}`)
  }
})

TimelessGunEvents.gunReload(event => {
  try {
    rareOnReload(event)
  } catch (e) {
    console.error(`[Expedition Guild] rare engravings (reload) failed: ${e}`)
  }
})

ISSEvents.spellOnCast(event => {
  try {
    rareOnCast(event)
  } catch (e) {
    console.error(`[Expedition Guild] rare engravings (cast) failed: ${e}`)
  }
})

// Only hostile mobs. event.cancel() throws EventExit, so it stays outside try.
EntityEvents.hurt(event => {
  const direct = event.source.immediate
  if (direct && direct.getTags().contains(RARE_TAG) && !surgeIsHostile(event.entity)) event.cancel()
})

// ---- the find is told to the whole server
// The loot table marks a new drop with EgNewFind. The mark goes away here, so
// dropping the item again tells nobody, and it stacks with traded ones.
function rareOnDrop(entity) {
  const stack = entity.getItem()
  const match = /^egsf:engraving_([a-z]+)$/.exec(String(stack.getId()))
  if (!match || !stack.nbt || String(stack.nbt).indexOf('EgNewFind') < 0) return
  const server = entity.getServer()
  const engraving = global.EG_ENGRAVING.list[match[1]]
  stack.setNbt(null)
  entity.setItem(stack)
  console.info(`[Expedition Guild] rare engraving dropped: ${match[1]}`)
  server.players.forEach(player => {
    player.tell(Text.of({ text: '', extra: [
      { text: '[公會快報] ', color: 'gold' },
      { text: '討伐現場掉出一枚稀有星紋「', color: 'yellow' },
      { text: engraving.name, color: 'light_purple', bold: true },
      { text: `」，${engraving.who}專用。鍛造部的師傅已經在路上了，說只是想看一眼。`, color: 'yellow' }
    ] }))
  })
  server.runCommandSilent('execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.2')
}

EntityEvents.spawned('minecraft:item', event => {
  try {
    rareOnDrop(event.entity)
  } catch (e) {
    console.error(`[Expedition Guild] rare engraving notice failed: ${e}`)
  }
})
