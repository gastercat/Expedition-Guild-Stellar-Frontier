// Expedition Guild: the souls of 守靈燈
//
// docs/design/11_EGSF_Guild_Arsenal.md §6; the numbers are global.EG_LANTERN in
// startup_scripts/eg_soul_lantern.js.
// - A spell from the spellbook, cast by an Arcanist with the lantern in the main
//   hand, lights a soul.
// - A player within range is hit: one soul takes up to `guard` of it and is gone.
//   Whoever is hit, first come, first served: no shield is handed out, so it
//   does not stand in the way of the Absorption of the Vanguard's banner, which
//   does not add up. The holder's own souls come first, then the nearest
//   lantern; never two souls for one hit.
// - Sneak and right-click: all of them fly at the monsters ahead. With none
//   there they stay.
// - The lantern out of the hand for two seconds, or no spell for 30: they go out.
//
// The cat, an easter egg:
// - One soul in thirty has ears. That is the clue.
// - Late at night, all six lit, the lantern in the main hand and a fish in the
//   other: right-click a cat. It gets the fish, the souls dance round it, and from
//   then on sneak + F changes the lantern for this player (a stage, so a new
//   lantern knows it too). Nobody is told how, and a player who does not know it
//   only swaps hands as always.
// - Let go, the souls are one big cat that floats ahead, slowly, a little towards
//   the next monster, through everything, and stops to eat. It bites what it touches twice a second,
//   and all its bites together are what the six souls would have dealt: many
//   monsters fill it sooner, they do not make it stronger.
//
// Spell power carries the penalty for the wrong class or a later chapter
// (eg_weapon_penalty.js), so the souls that fly do as well.
//
// Sources: ISSEvents.spellOnCast and the SPELLBOOK rule: eg_frost_staff.js.
// event.cancel() outside of try, invulnerableTime, indirectMagic:
// eg_rare_engravings.js, eg_boss_spells.js. sendData: eg_vanguard_forms_skills.js.
// First use of LivingDamageEvent in this repo.

const SO = global.EG_LANTERN
const SO_HOSTILE = ['iceandfire:fire_dragon', 'iceandfire:ice_dragon', 'iceandfire:lightning_dragon']
const SO_UNSTOPPABLE = ['outOfWorld', 'genericKill', 'starve']
const SO_VIEW = 64 * 64
const SO_FISH = ['minecraft:cod', 'minecraft:salmon', 'minecraft:tropical_fish']
const SO_BOX = Java.loadClass('net.minecraft.world.phys.AABB')
const soSwitched = {}     // player uuid -> when
const soLit = {}          // player uuid -> { player, souls, lit, cast, away }
const soSpared = {}       // player uuid -> when a soul last took a hit for them
const soCats = []         // { owner, level, x, y, z, dx, dz, food, bite, until, key }
let soTicks = 0
let soCatCount = 0

function soHolds(player) {
  return String(player.getMainHandItem().id) === SO.id
}

function soTell(player, data) {
  data.id = player.getId()
  player.level.getPlayers().forEach(other => { if (other.distanceToSqr(player) < SO_VIEW) other.sendData('egsf_lantern', data) })
}

function soShow(state) {
  soTell(state.player, { op: 'souls', souls: state.souls, odd: state.odd, cat: soIsCat(state.player.getMainHandItem()) })
}

function soIsCat(stack) {
  return !!stack.nbt && String(stack.id) === SO.id && stack.nbt.getBoolean('EgCat')
}

function soSound(player, name, volume, pitch) {
  player.getServer().runCommandSilent(`execute in ${player.level.dimension} positioned ${player.getX().toFixed(2)} ${player.getY().toFixed(2)} ${player.getZ().toFixed(2)} run playsound ${name} player @a[distance=..24] ~ ~ ~ ${volume} ${pitch}`)
}

// ---- lighting
function soOnCast(event) {
  const player = event.getEntity()
  if (!player || !player.isPlayer() || !soHolds(player)) return
  if (!player.stages.has('eg.class.arcanist') || String(event.getCastSource()) !== 'SPELLBOOK') return
  const key = String(player.getStringUuid())
  const now = Date.now()
  const state = soLit[key] || { player: player, souls: 0, odd: -1, lit: 0, cast: 0, away: 0 }
  soLit[key] = state
  state.player = player
  state.cast = now
  if (state.souls >= SO.souls || now - state.lit < SO.lightMs) return
  state.lit = now
  state.souls++
  if (state.odd < 0 && Math.random() * SO.oddOne < 1) {
    state.odd = state.souls - 1
    soSound(player, 'minecraft:entity.cat.ambient', 0.25, 1.7)
  }
  soShow(state)
  soSound(player, 'minecraft:block.amethyst_block.chime', 0.7, (0.8 + state.souls * 0.1).toFixed(2))
}

// ---- guarding
// The lantern whose soul goes, or null.
function soGuardian(victim) {
  const own = soLit[String(victim.getStringUuid())]
  if (own && own.souls > 0 && soHolds(victim)) return own
  let best = null
  let near = SO.range * SO.range
  Object.keys(soLit).forEach(key => {
    const state = soLit[key]
    if (state.souls < 1 || !state.player.isAlive() || String(state.player.level.dimension) !== String(victim.level.dimension) || !soHolds(state.player)) return
    const away = state.player.distanceToSqr(victim)
    if (away > near) return
    near = away
    best = state
  })
  return best
}

global.EG_LANTERN_GUARD = event => {
  const victim = event.getEntity()
  const amount = event.getAmount()
  if (!victim.getServer() || amount < SO.least || SO_UNSTOPPABLE.indexOf(String(event.getSource().getType())) >= 0) return
  const attacker = event.getSource().getPlayer()
  if (attacker && attacker.isPlayer()) return                        // a duel is a duel
  const key = String(victim.getStringUuid())
  const now = Date.now()
  if (soSpared[key] && now - soSpared[key] < SO.waitMs) return
  const state = soGuardian(victim)
  if (!state) return
  soSpared[key] = now
  state.souls--
  if (state.odd >= state.souls) state.odd = -1
  event.setAmount(Math.max(0, amount - SO.guard))
  soTell(state.player, { op: 'guard', to: victim.getId(), souls: state.souls })
  if (soIsCat(state.player.getMainHandItem())) soSound(victim, 'minecraft:entity.cat.ambient', 0.6, 1.5)
  else soSound(victim, 'minecraft:block.glass.break', 0.5, 1.7)
}

// ---- letting them go
function soTargets(player) {
  const look = player.getLookAngle()
  const found = []
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(SO.reach)).forEach(mob => {
    if (!soIsPrey(mob)) return
    const x = mob.getX() - player.getX()
    const y = mob.getY() + mob.getBbHeight() / 2 - player.getEyeY()
    const z = mob.getZ() - player.getZ()
    const away = Math.sqrt(x * x + y * y + z * z)
    if (away > SO.reach || (x * look.x() + y * look.y() + z * look.z()) < 0.5 * away || !player.hasLineOfSight(mob)) return
    found.push({ mob: mob, away: away })
  })
  found.sort((a, b) => a.away - b.away)
  return found.map(one => one.mob)
}

function soStrike(player, mob, damage) {
  if (!mob.isAlive() || !player.isAlive()) return
  const wait = mob.invulnerableTime
  mob.invulnerableTime = 0
  mob.attack(player.damageSources().indirectMagic(player, player), damage)
  mob.invulnerableTime = wait
}

// ---- the cat
// It eats what `souls` souls would have dealt.
function soLetCatOut(player, state) {
  const look = player.getLookAngle()
  const flat = Math.max(0.01, Math.sqrt(look.x() * look.x() + look.z() * look.z()))
  const food = SO.damage * state.souls * player.getAttributeTotalValue('irons_spellbooks:spell_power')
  state.souls = 0
  state.odd = -1
  soCatCount++
  const cat = {
    owner: player, level: player.level, dx: look.x() / flat, dz: look.z() / flat, food: food, bite: food / SO.bites, key: soCatCount,
    until: player.getServer().getTickCount() + SO.catTicks
  }
  cat.x = player.getX() + cat.dx
  cat.y = player.getY() + 1.1
  cat.z = player.getZ() + cat.dz
  soCats.push(cat)
  soShow(state)
  soTellCat(cat, 'cat')
  soSound(player, 'minecraft:entity.cat.purreow', 1.2, 0.6)
  soSound(player, 'minecraft:block.piston.extend', 0.4, 1.8)
}

function soTellCat(cat, op) {
  soTell(cat.owner, { op: op, key: cat.key, x: cat.x, y: cat.y, z: cat.z, full: cat.food <= 0.01 })
}

function soSoundCat(cat, name, volume, pitch) {
  cat.owner.getServer().runCommandSilent(`execute in ${cat.level.dimension} run playsound ${name} player @a[x=${cat.x.toFixed(1)},y=${cat.y.toFixed(1)},z=${cat.z.toFixed(1)},distance=..24] ${cat.x.toFixed(1)} ${cat.y.toFixed(1)} ${cat.z.toFixed(1)} ${volume} ${pitch}`)
}

function soIsPrey(mob) {
  return !mob.isPlayer() && mob.isLiving() && mob.isAlive() && (mob.isMonster() || SO_HOSTILE.indexOf(String(mob.getType())) >= 0)
}

// Prey within reach of the cat, the nearest first.
function soPrey(cat, reach) {
  const found = []
  cat.level.getEntitiesWithin(new SO_BOX(cat.x - reach, cat.y - reach, cat.z - reach, cat.x + reach, cat.y + reach, cat.z + reach)).forEach(mob => {
    if (soIsPrey(mob)) found.push(mob)
  })
  found.sort((a, b) => soAway(cat, a) - soAway(cat, b))
  return found
}

function soAway(cat, mob) {
  const x = mob.getX() - cat.x
  const z = mob.getZ() - cat.z
  return x * x + z * z
}

// Up to six degrees a tick towards the next one, and up or down to it.
function soSteer(cat) {
  const next = soPrey(cat, 7)[0]
  if (!next) return
  const x = next.getX() - cat.x
  const z = next.getZ() - cat.z
  const away = Math.sqrt(x * x + z * z)
  cat.y += Math.max(-0.06, Math.min(0.06, next.getY() + Math.min(1.1, next.getBbHeight() * 0.6) - cat.y))
  if (away < 0.4) return
  const dx = cat.dx + x / away * 0.1
  const dz = cat.dz + z / away * 0.1
  const long = Math.max(0.01, Math.sqrt(dx * dx + dz * dz))
  cat.dx = dx / long
  cat.dz = dz / long
}

function soBite(cat, mob) {
  if (cat.food <= 0.01) return
  const bite = Math.min(cat.bite, cat.food)
  cat.food -= bite
  soStrike(cat.owner, mob, bite)
}

// False when it is gone.
function soCatStep(cat, now) {
  if (cat.owner.isRemoved() || String(cat.owner.level.dimension) !== String(cat.level.dimension)) return false
  soSteer(cat)
  const prey = soPrey(cat, SO.catReach)
  const step = SO.catStep * (prey.length > 0 ? SO.catEats : 1)      // it takes its time over a meal
  cat.x += cat.dx * step
  cat.z += cat.dz * step
  const left = cat.until - now
  const bites = left % SO.biteEvery === 0 && prey.length > 0
  if (bites) prey.forEach(mob => soBite(cat, mob))
  if (bites) soSoundCat(cat, 'minecraft:entity.cat.eat', 0.6, 0.8)
  if (left % 4 === 0) soTellCat(cat, 'cat')
  return left > 0 && cat.food > 0.01
}

function soCatsStep(now) {
  for (let i = soCats.length - 1; i >= 0; i--) {
    let stays = false
    try {
      stays = soCatStep(soCats[i], now)
    } catch (e) {
      console.error('[eg_soul_lantern] cat: ' + e)
    }
    if (!stays) soCatLeaves(soCats.splice(i, 1)[0])
  }
}

function soCatLeaves(cat) {
  soTellCat(cat, 'catgone')
  if (cat.food <= 0.01) soSoundCat(cat, 'minecraft:entity.player.burp', 0.8, 1.6)
  else soSoundCat(cat, 'minecraft:entity.cat.ambient', 0.7, 0.8)
}

// Sneak + F. True when it was ours: the hands are not swapped then.
global.EG_LANTERN_SWITCH = player => {
  if (!player.isPlayer() || !player.isCrouching() || !soHolds(player) || !player.stages.has(SO.stage)) return false
  const key = String(player.getStringUuid())
  if (soSwitched[key] && Date.now() - soSwitched[key] < SO.switchMs) return true
  soSwitched[key] = Date.now()
  soChange(player, !soIsCat(player.getMainHandItem()))
  return true
}

function soChange(player, cat) {
  const tag = player.getMainHandItem().getOrCreateTag()
  if (cat) tag.putBoolean('EgCat', true)
  else tag.remove('EgCat')
  if (soLit[String(player.getStringUuid())]) soShow(soLit[String(player.getStringUuid())])
  soTell(player, { op: 'change', cat: cat })
  soSound(player, cat ? 'minecraft:entity.cat.ambient' : 'minecraft:block.amethyst_block.chime', 0.9, cat ? 1.2 : 0.8)
}

// Whether feeding this cat now is the roll call of the night watch.
function soRollCall(player, cat) {
  if (String(cat.getType()) !== 'minecraft:cat' || !soHolds(player) || player.stages.has(SO.stage)) return false
  const state = soLit[String(player.getStringUuid())]
  const hour = player.level.getDayTime() % 24000
  const fish = player.getOffHandItem()
  if (!state || state.souls < SO.souls || hour < 15000 || hour > 21000 || SO_FISH.indexOf(String(fish.id)) < 0) return false
  if (!player.isCreative()) fish.shrink(1)
  player.stages.add(SO.stage)
  state.cast = Date.now()
  soTell(player, { op: 'dance', to: cat.getId() })
  soSoundCat({ owner: player, level: player.level, x: cat.getX(), y: cat.getY(), z: cat.getZ() }, 'minecraft:entity.cat.eat', 1, 1)
  soSound(player, 'minecraft:entity.cat.purr', 1, 1)
  player.getServer().scheduleInTicks(50, () => soAllHere(player))
  return true
}

function soAllHere(player) {
  if (player.isRemoved()) return
  if (soHolds(player)) soChange(player, true)
  player.tell(Text.gold('[守夜班] ').append(Text.aqua('點名：原本少一位，現在到齊了。')))
  player.tell(Text.gray('（蹲下＋F，牠想出來就出來。）'))
}

ItemEvents.entityInteracted(SO.id, event => {
  let ours = false
  try {
    ours = String(event.hand) === 'MAIN_HAND' && soRollCall(event.player, event.target)
  } catch (e) {
    console.error('[eg_soul_lantern] roll call: ' + e)
  }
  if (ours) event.cancel()
})

function soRelease(player) {
  const state = soLit[String(player.getStringUuid())]
  if (!state || state.souls < 1) return player.setStatusMessage(Text.gray('燈裡沒有魂，先施法點亮'))
  const targets = soTargets(player)
  if (soIsCat(player.getMainHandItem())) return soLetCatOut(player, state)
  if (targets.length === 0) return player.setStatusMessage(Text.gray('前面沒有敵人，魂不肯走'))
  const damage = SO.damage * player.getAttributeTotalValue('irons_spellbooks:spell_power')
  const aims = []
  for (let i = 0; i < state.souls; i++) aims.push(targets[i % targets.length])
  state.souls = 0
  state.odd = -1
  aims.forEach((mob, i) => player.getServer().scheduleInTicks(SO.flight + i * SO.apart, () => soStrike(player, mob, damage)))
  soTell(player, { op: 'release', at: aims.map(mob => mob.getId()).join(',') })
  soSound(player, 'minecraft:particle.soul_escape', 1.5, 1.1)
}

ItemEvents.rightClicked(SO.id, event => {
  if (!event.player.isCrouching()) return
  try {
    soRelease(event.player)
  } catch (e) {
    console.error('[eg_soul_lantern] release: ' + e)
  }
  event.cancel()
})

ISSEvents.spellOnCast(event => {
  try {
    soOnCast(event)
  } catch (e) {
    console.error('[eg_soul_lantern] cast: ' + e)
  }
})

// ---- going out
function soWatch(key, now) {
  const state = soLit[key]
  if (state.player.isRemoved() || !state.player.isAlive()) return delete soLit[key]
  state.away = soHolds(state.player) ? 0 : state.away + 1
  if (state.souls > 0 && state.away >= 4) state.souls = 0
  else if (state.souls > 0 && now - state.cast > SO.idleMs) {
    state.souls--
    state.cast = now - SO.idleMs + 3000
    if (state.odd >= state.souls) state.odd = -1
  }
  soShow(state)                                 // again and again, for whoever has just come
  if (state.souls === 0 && now - state.cast > SO.idleMs) delete soLit[key]
}

ServerEvents.tick(event => {
  if (soCats.length > 0) soCatsStep(event.server.getTickCount())
  if (soTicks++ % 10 !== 0) return
  const now = Date.now()
  Object.keys(soLit).forEach(key => soWatch(key, now))
})
