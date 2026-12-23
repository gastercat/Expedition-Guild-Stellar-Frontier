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
const soLit = {}          // player uuid -> { player, souls, lit, cast, away }
const soSpared = {}       // player uuid -> when a soul last took a hit for them
let soTicks = 0

function soHolds(player) {
  return String(player.getMainHandItem().id) === SO.id
}

function soTell(player, data) {
  data.id = player.getId()
  player.level.getPlayers().forEach(other => { if (other.distanceToSqr(player) < SO_VIEW) other.sendData('egsf_lantern', data) })
}

function soShow(state) {
  soTell(state.player, { op: 'souls', souls: state.souls })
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
  const state = soLit[key] || { player: player, souls: 0, lit: 0, cast: 0, away: 0 }
  soLit[key] = state
  state.player = player
  state.cast = now
  if (state.souls >= SO.souls || now - state.lit < SO.lightMs) return
  state.lit = now
  state.souls++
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
  event.setAmount(Math.max(0, amount - SO.guard))
  soTell(state.player, { op: 'guard', to: victim.getId(), souls: state.souls })
  soSound(victim, 'minecraft:block.glass.break', 0.5, 1.7)
}

// ---- letting them go
function soTargets(player) {
  const look = player.getLookAngle()
  const found = []
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(SO.reach)).forEach(mob => {
    if (mob.isPlayer() || !mob.isLiving() || !mob.isAlive() || !(mob.isMonster() || SO_HOSTILE.indexOf(String(mob.getType())) >= 0)) return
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

function soRelease(player) {
  const state = soLit[String(player.getStringUuid())]
  if (!state || state.souls < 1) return player.setStatusMessage(Text.gray('燈裡沒有魂，先施法點亮'))
  const targets = soTargets(player)
  if (targets.length === 0) return player.setStatusMessage(Text.gray('前面沒有敵人，魂不肯走'))
  const damage = SO.damage * player.getAttributeTotalValue('irons_spellbooks:spell_power')
  const aims = []
  for (let i = 0; i < state.souls; i++) aims.push(targets[i % targets.length])
  state.souls = 0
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
  }
  soShow(state)                                 // again and again, for whoever has just come
  if (state.souls === 0 && now - state.cast > SO.idleMs) delete soLit[key]
}

ServerEvents.tick(event => {
  if (soTicks++ % 10 !== 0) return
  const now = Date.now()
  Object.keys(soLit).forEach(key => soWatch(key, now))
})
