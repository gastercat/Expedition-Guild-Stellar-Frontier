// Expedition Guild: the power from the Earth that does not reach out there
//
// docs/design/12_EGSF_Chapter_Content.md §3 "三職業". Not the planet decides but the place
// somebody stands in (Project Maintainer, 2026-12-30):
//
// - Fire needs air: no starflame, no burning chain blade (lpFire, eg_vanguard_forms_skills.js).
// - Powder needs warmth: over LP_COLD (startup_scripts/eg_lost_power.js stops the shot).
// - Mana does not come back by itself on the planets of Ad Astra, but near the beacon in the hall
//   of the outpost while there is air.
// So all of it works inside the outpost from grade E on, and stops when its device is broken in
// a fight.
//
// What gives it back outside, after grade D: the same thing with a star in it (EgStar), made at the
// altar of the Stellar Rites (eg_stellar_rites_list.js).
//
// - A form of the transforming weapon burns without air: starfire, pale blue, as hard as fire on the
//   Earth. A real fire would look wrong there, so lpKindle keeps who burns. The resonance stays too.
// - The bow: LP_STAR_ARROW, and through one more mob. Powder still does not burn in the cold.
// - The battery: mana comes back by itself as long as it is carried, and under the open sky it fills
//   by LP_SKY a second.
//
// What helps until then: for the Vanguard LP_FULL hits where no fire burns, and the next skill
// ends in a burst of starlight; for the Gunner the bow; for the Arcanist the battery.
//
// Sources: MG_OXYGEN, MG_HEAT (eg_moon_outpost_repair.js), stGiveMana (eg_star_mark.js),
// skStarburn, bospCommand; modifyAttribute with multiply_total: probed 2026-12-30.

const LP_COLD = -20
const LP_NO_MANA = 'egsf:far_from_earth'
const LP_FULL = 10
const LP_FADE = 200                     // ticks without a hit
const LP_BURST = 1.2                    // of the attack damage
const LP_RADIUS = 5
const LP_GIVES = 3                      // mana a second
const LP_CHARGE = 50                    // a second, at the beacon
const LP_ARROW = 3.8                    // times the damage of a plain bow's arrow: a full draw is 0.7 of 雷弦 (59 against 41)
const LP_STAR_ARROW = 4.6                // the same bow with a star in it: 0.85 of 雷弦, and through one more mob
const LP_SKY = 10                       // a second, a battery with a star in it, under the sky
const LP_BEACON = 'egsf:mana_beacon'
const LP_AT = [8, 0, 8]                 // BEACON in scripts/build_moon_outpost.py
const LP_SEEN = 48
const LP_TOLD = 'eg.lost.told'
const lpPlaces = {}                     // player uuid -> { body, air, cold, mana }
const lpBurning = {}                    // mob uuid -> { mob, player, until }: starfire
const lpHits = {}                       // player uuid -> { count, at }

function lpAway(level) { return String(level.dimension).indexOf('ad_astra:') === 0 }

// ---- where somebody stands
function lpAtBeacon(player, air) {
  if (!air || String(player.level.dimension) !== MO_MOON) return false
  const place = moRead(player.getServer())
  if (!place || place.grade !== 'e' && place.grade !== 'd') return false
  return Math.abs(player.getX() - place.cx * 16 - 48) < 46 && Math.abs(player.getZ() - place.cz * 16 - 48) < 46
}

function lpSee(player) {
  if (!lpAway(player.level)) return { body: player.getId(), air: true, cold: false, mana: true, beacon: false }
  const air = MG_OXYGEN.hasOxygen(player.level, player.blockPosition())
  const beacon = lpAtBeacon(player, air)
  return { body: player.getId(), air: air, cold: MG_HEAT.getTemperature(player.level, player.blockPosition()) < LP_COLD, mana: beacon || !!lpBattery(player, mana => true, true), beacon: beacon }
}

function lpLook(player) {
  const id = String(player.getStringUuid())
  const old = lpPlaces[id]
  const now = lpSee(player)
  lpPlaces[id] = now
  if (!old || old.cold !== now.cold || old.body !== now.body) player.sendData('egsf_cold', { cold: now.cold })
  if (!old || old.mana !== now.mana || old.body !== now.body) lpMana(player, now.mana)
  if (old && old.air && !now.air) lpTell(player)
}

function lpMana(player, comes) {
  player.removeAttribute('irons_spellbooks:mana_regen', LP_NO_MANA)
  if (!comes) player.modifyAttribute('irons_spellbooks:mana_regen', LP_NO_MANA, -1, 'multiply_total')
}

global.EG_COLD_FOR = shooter => {
  const place = shooter.isPlayer() ? lpPlaces[String(shooter.getStringUuid())] : null
  return !!place && place.cold
}

// Whether there is air where this one stands.
function lpAir(player) {
  const place = lpPlaces[String(player.getStringUuid())]
  return !place || place.air
}

// Whether the weapon in hand burns there.
function lpFire(player) { return lpAir(player) || lpStarred(player.getMainHandItem()) }

function lpFlame(air) { return air ? 'flame' : 'soul_fire_flame' }

// Sets a mob on fire: a real one in air, else starfire.
function lpKindle(player, mob, seconds) {
  if (lpAir(player)) return mob.setSecondsOnFire(seconds)
  lpBurning[String(mob.getStringUuid())] = { mob: mob, player: player, until: player.getServer().getTickCount() + seconds * 20 }
}

function lpBurns(mob) { return mob.isOnFire() || !!lpBurning[String(mob.getStringUuid())] }

// Once a second, one point of damage as from a fire.
function lpStarfire(server) {
  const now = server.getTickCount()
  Object.keys(lpBurning).forEach(id => {
    const one = lpBurning[id]
    if (now > one.until || !one.mob.isAlive() || one.mob.isRemoved()) {
      delete lpBurning[id]
      return
    }
    const wait = one.mob.invulnerableTime
    one.mob.invulnerableTime = 0
    one.mob.attack(one.player.damageSources().onFire(), 1)
    one.mob.invulnerableTime = wait
    bospCommand(one.mob.level, one.mob.getX(), one.mob.getY() + one.mob.getBbHeight() / 2, one.mob.getZ(), 'particle minecraft:soul_fire_flame ~ ~ ~ 0.25 0.45 0.25 0.01 8 force')
  })
}

// Whether there is air at a spot, for a banner.
function lpAirAt(level, x, y, z) { return !lpAway(level) || MG_OXYGEN.hasOxygen(level, new MO_POS(Math.floor(x), Math.floor(y) + 1, Math.floor(z))) }

const LP_WORDS = {
  vanguard: '你的劍……火熄了。這邊聽得很清楚，連劈啪聲都沒有。先別收起來，它碰到東西的時候，有別的聲音。',
  gunner: '軍械部說，出了門槍就別指望了，太冷。弓有帶吧？那邊的箭會飛得很直。',
  arcanist: '奧術院說，離地球太遠，魔力不會自己回來。電池帶著嗎？省一點用。'
}

function lpTell(player) {
  if (player.getTags().contains(LP_TOLD)) return
  const job = Object.keys(LP_WORDS).filter(id => player.stages.has('eg.class.' + id))[0]
  if (!job) return
  player.addTag(LP_TOLD)
  asSay(player, 'heard', LP_WORDS[job])         // eg_astral_comms.js
}

// ---- 星界共鳴
function lpHit(player) {
  if (lpAir(player)) return
  const id = String(player.getStringUuid())
  const now = player.getServer().getTickCount()
  const old = lpHits[id]
  const count = Math.min(LP_FULL, (old && now - old.at < LP_FADE ? old.count : 0) + 1)
  if (old && now === old.at) return             // one swing through several counts once
  lpHits[id] = { count: count, at: now }
  if (count < LP_FULL) return player.setStatusMessage(Text.aqua(`星界共鳴 ${count}/${LP_FULL}`))
  player.setStatusMessage(Text.gold('星界共鳴滿了，下一招會炸開'))
  if (!old || old.count < LP_FULL) bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound minecraft:block.amethyst_block.resonate player @a[distance=..16] ~ ~ ~ 1 1.4')
}

// After a skill of the transforming weapon (skCast).
function lpRelease(player) {
  const id = String(player.getStringUuid())
  const held = lpHits[id]
  if (!held || held.count < LP_FULL || player.getServer().getTickCount() - held.at > LP_FADE) return
  delete lpHits[id]
  const damage = player.getAttributeTotalValue('minecraft:generic.attack_damage') * LP_BURST
  skTargets(player, LP_RADIUS).forEach(mob => { skStarburn(player, mob, damage) })
  for (let i = 0; i < 28; i++) {
    let angle = i * 0.2244
    bospCommand(player.level, player.getX() + Math.cos(angle) * LP_RADIUS * 0.8, player.getY() + 0.6, player.getZ() + Math.sin(angle) * LP_RADIUS * 0.8, 'particle minecraft:end_rod ~ ~ ~ 0.25 0.2 0.25 0.03 2 force')
  }
  bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'particle minecraft:dust 0.36 0.88 0.9 1.6 ~ ~1 ~ 2 0.6 2 0 60 force')
  bospCommand(player.level, player.getX(), player.getY(), player.getZ(), 'playsound minecraft:block.amethyst_cluster.break player @a[distance=..24] ~ ~ ~ 1.4 0.6')
}

// ---- the bow
EntityEvents.spawned('minecraft:arrow', event => { moGuard('lunar bow', () => lpArrow(event.entity)) })

function lpArrow(arrow) {
  const owner = arrow.getOwner()
  const data = arrow.persistentData
  if (!owner || !owner.isPlayer() || data.getBoolean('egLunar') || String(owner.getMainHandItem().id) !== global.EG_LUNAR_BOW) return
  data.putBoolean('egLunar', true)
  arrow.setBaseDamage(arrow.getBaseDamage() * (lpStarred(owner.getMainHandItem()) ? LP_STAR_ARROW : LP_ARROW))
  if (lpStarred(owner.getMainHandItem())) arrow.setPierceLevel(arrow.getPierceLevel() + 1)
}

// Made better at the altar of the Stellar Rites (eg_stellar_rites_list.js).
function lpStarred(stack) { return !!stack.nbt && stack.nbt.getBoolean('EgStar') }

// ---- the battery
function lpBattery(player, wanted, starred) {
  const bag = player.getInventory()
  for (let i = 0; i < bag.getContainerSize(); i++) {
    let stack = bag.getItem(i)
    if (String(stack.id) === global.EG_BATTERY.id && (!starred || lpStarred(stack)) && wanted(global.EG_BATTERY_MANA(stack))) return stack
  }
  return null
}

function lpSetMana(stack, mana) { stack.getOrCreateTag().putInt('EgMana', mana) }

function lpFill(player, by, starred) {
  const empty = lpBattery(player, mana => mana < global.EG_BATTERY.holds, starred)
  if (empty) lpSetMana(empty, Math.min(global.EG_BATTERY.holds, global.EG_BATTERY_MANA(empty) + by))
}

function lpFeed(player, place) {
  if (!place) return
  if (place.beacon) return lpFill(player, LP_CHARGE)
  if (player.level.canSeeSky(player.blockPosition())) lpFill(player, LP_SKY, true)
  if (!player.isAlive() || ST_MAGIC.getPlayerMagicData(player).getMana() >= player.getAttributeTotalValue('irons_spellbooks:max_mana')) return
  const full = lpBattery(player, mana => mana > 0)
  if (!full) return
  const gives = Math.min(LP_GIVES, global.EG_BATTERY_MANA(full))
  lpSetMana(full, global.EG_BATTERY_MANA(full) - gives)
  stGiveMana(player, gives)
}

// ---- the beacon itself: lit while it works
function lpBeacon(server) {
  const level = server.getLevel(MO_MOON)
  const place = level ? moRead(server) : null
  if (!place || place.grade !== 'e' && place.grade !== 'd') return
  const pos = mtSpot(place, LP_AT)
  if (!level.hasChunk(pos.getX() >> 4, pos.getZ() >> 4)) return
  const block = level.getBlock(pos)
  const lit = String(MG_OXYGEN.hasOxygen(level, pos.above()))
  if (String(block.id) !== LP_BEACON) return
  if (String(block.properties.lit) !== lit) block.set(LP_BEACON, { lit: lit })
  level.getPlayers().filter(player => Math.abs(player.getX() - pos.getX()) < LP_SEEN && Math.abs(player.getZ() - pos.getZ()) < LP_SEEN).forEach(player => { player.sendData('egsf_beacon', { x: pos.getX(), y: pos.getY(), z: pos.getZ(), lit: lit === 'true' }) })
}

ServerEvents.tick(event => {
  const tick = event.server.getTickCount()
  if (tick % 10 !== 4) return
  event.server.getPlayers().forEach(player => { moGuard('lost power', () => lpLook(player)) })
  if (tick % 20 !== 4) return
  moGuard('mana beacon', () => lpBeacon(event.server))
  moGuard('starfire', () => lpStarfire(event.server))
  event.server.getPlayers().forEach(player => { moGuard('battery', () => { if (lpAway(player.level)) lpFeed(player, lpPlaces[String(player.getStringUuid())]) }) })
})
PlayerEvents.loggedIn(event => { delete lpPlaces[String(event.player.getStringUuid())] })

// Lost ones can be made again.
ServerEvents.recipes(event => {
  event.shaped(global.EG_LUNAR_BOW, ['CPS', 'P S', 'CPS'], { C: 'create:cogwheel', P: 'ad_astra:steel_plate', S: 'minecraft:string' }).id('egsf:lunar_bow')
  event.shaped(global.EG_BATTERY.id, ['GEG', 'LEL', 'GEG'], { G: 'minecraft:gold_ingot', E: 'irons_spellbooks:arcane_essence', L: 'minecraft:light_blue_stained_glass_pane' }).id('egsf:mana_battery')
})
