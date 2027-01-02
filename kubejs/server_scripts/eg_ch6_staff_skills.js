// Expedition Guild: what 星殞 and 月祈 do of themselves
//
// The three staffs of Ch6 have one skill each (docs/design/11 §14). That of 凜冬 is
// the frostwave in eg_frost_staff.js. The Project Maintainer chose these two on
// 2026-12-28; 接力星 is rena's idea.
//
// - 星殞, 星墜: a spell that finds five stars on a monster, or brings the fifth,
//   calls a star down on it. The stars stay for the thread or the blade.
// - 月祈, 接力星: the first star a thread eats leaves a silver one on the monster.
//   Whoever strikes it next takes it: extra damage, and a heart back. That is meant
//   for somebody else in the party; its owner can take it too, with a spell or with
//   元素刃, but not with the thread itself.
//
// All three staffs share one cooldown for each player (frostLastCast), so that
// carrying several and changing between them gains nothing. An engraving takes the
// place of the skill, as with 凜冬. What a skill does lays no stars and sets off no
// skill: it is a script's damage, not a spell's.
//
// Numbers: EG_STARMARK.staffs in startup_scripts/eg_star_mark.js. Helpers (st...):
// eg_star_mark.js, which calls c6Full, c6Eaten and c6Take. Looks:
// client_scripts/eg_ch6_staff_skills.js.
//
// Sources: EntityEvents.hurt with source.getActual as in eg_engravings.js;
// source.getType is DamageSource#getMsgId (KubeJS 2001.6.5).

const C6 = global.EG_STARMARK.staffs
const c6Falls = []          // { player, mob, level, x, y, z, at, damage }
const c6Silver = {}         // mob id -> { owner, mob, until }
let c6Ticks = 0

// Whether the player's staff has this skill (玉衡 has the one whose light is in it) and may do it now.
function c6Ready(player, light) {
  const staff = player.getMainHandItem()
  if (global.EG_STAFF_LIGHT(staff) !== light || !stStaff(player) || global.EG_ENGRAVING.of(staff)) return false
  const last = frostLastCast[String(player.getStringUuid())]
  return !last || Date.now() - last >= FROST_COOLDOWN_MS
}

function c6Used(player) {
  frostLastCast[String(player.getStringUuid())] = Date.now()
  stTell(player, { op: 'cool', ms: FROST_COOLDOWN_MS })
}

// ---- 星墜
function c6Full(player, mob) {
  if (!c6Ready(player, 'starfall')) return
  c6Used(player)
  const damage = C6.meteor * player.getAttributeTotalValue('irons_spellbooks:spell_power')
  c6Falls.push({ player: player, mob: mob, level: mob.level, x: mob.getX(), y: mob.getY(), z: mob.getZ(), at: c6Ticks + C6.fall, damage: damage })
  stTell(player, { op: 'meteor', to: mob.getId() })
  stSound(mob, 'minecraft:entity.firework_rocket.launch', 1, 0.6)
}

// True while it is still falling.
function c6Fall(one) {
  const mob = one.mob
  const there = mob.isAlive()
  if (there) {
    one.x = mob.getX()
    one.y = mob.getY()
    one.z = mob.getZ()
  }
  if (c6Ticks < one.at) return true
  const player = one.player
  if (player.isRemoved() || String(player.level.dimension) !== String(one.level.dimension)) return false
  stTell(player, { op: 'landed', x: one.x, y: one.y, z: one.z, high: mob.getBbHeight() })
  stSound(mob, 'minecraft:entity.generic.explode', 0.6, 1.5)
  stSound(mob, 'minecraft:block.amethyst_cluster.break', 1.3, 0.6)
  player.level.getEntitiesWithin(mob.getBoundingBox().inflate(C6.reach)).forEach(other => {
    if (other.getId() !== mob.getId() && stIsPrey(other) && other.distanceToSqr(mob) < C6.reach * C6.reach) stHurt(player, other, one.damage * C6.splash)
  })
  if (there) stHurt(player, mob, one.damage)
  return false
}

// ---- 接力星
function c6Eaten(player, mob) {
  const id = String(mob.getId())
  if (c6Silver[id] || !c6Ready(player, 'moonprayer')) return
  c6Used(player)
  c6Silver[id] = { owner: player, mob: mob, until: c6Ticks + C6.silver }
  stTell(player, { op: 'silver', to: mob.getId() })
  stSound(mob, 'minecraft:block.note_block.bell', 1, 1.6)
}

// Gone, taken or not.
function c6Drop(id) {
  const star = c6Silver[id]
  delete c6Silver[id]
  if (star && !star.owner.isRemoved()) stTell(star.owner, { op: 'nosilver', to: Number(id) })
}

function c6Take(player, mob) {
  const id = String(mob.getId())
  const star = c6Silver[id]
  if (!star || !player.isAlive()) return
  c6Drop(id)
  stTell(player, { op: 'taken', to: mob.getId() })
  stSound(mob, 'minecraft:block.amethyst_cluster.break', 1.2, 1.4)
  stSound(player, 'minecraft:entity.experience_orb.pickup', 0.6, 1.4)
  player.heal(C6.heal)
  // after the blow that took it: this may run in the middle of it
  player.getServer().scheduleInTicks(1, () => stTry('silver', () => { if (mob.isAlive()) stHurt(player, mob, C6.relay) }))
}

// A blow by somebody else: a blade, an arrow, a bullet, a spell. Not a thread, which
// is indirect magic, and nothing that only burns on.
function c6Hurt(event) {
  const star = c6Silver[String(event.entity.getId())]
  if (!star) return
  const player = event.source.getActual()
  if (!player || !player.isPlayer() || player.getId() === star.owner.getId()) return
  if (String(event.source.getType()) === 'indirectMagic') return
  c6Take(player, event.entity)
}

function c6Tick() {
  c6Ticks++
  for (let i = c6Falls.length - 1; i >= 0; i--) {
    if (!c6Fall(c6Falls[i])) c6Falls.splice(i, 1)
  }
  Object.keys(c6Silver).forEach(id => { if (c6Ticks > c6Silver[id].until || !c6Silver[id].mob.isAlive()) c6Drop(id) })
}

EntityEvents.hurt(event => stTry('silver hit', () => c6Hurt(event)))
ServerEvents.tick(event => stTry('staff skills', () => c6Tick()))
