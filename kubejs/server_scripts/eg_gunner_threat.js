// Expedition Guild: Gunner threat hand-off
//
// Class passive (decided 2026-12-04 by the Project Maintainer): when a Gunner
// hits a hostile mob and a Vanguard stands within THREAT_HANDOFF_RADIUS of that
// mob, there is a THREAT_HANDOFF_CHANCE that the mob turns on the Vanguard
// instead. Without a Vanguard nearby nothing changes, so a solo Gunner still
// draws aggro. Pairs with kubejs/startup_scripts/eg_gunner_stealth.js, which
// only covers mobs noticing a player, not mobs that were just shot.
//
// Vanilla has no threat table: HurtByTargetGoal switches a mob to its last
// attacker. Setting the target once is undone on the mob's next goal tick
// (seen with the war cry, 2026-12-02), so a hand-off is held like a taunt: the
// target is set back to the Vanguard every tick for THREAT_HOLD_TICKS.
//
// Rapid fire: an SMG lands many hits per second, and rolling on every hit would
// make 50% close to 100%. Each mob gets one roll, success or not, per
// THREAT_ROLL_COOLDOWN_TICKS.
//
// War cry: a mob that already targets a Vanguard is left alone, so this never
// fights eg_vanguard_war_cry.js over a taunted mob, even with two Vanguards.
// Names here are prefixed with threat because server scripts share one scope.
//
// Sources (server script, Mojang names work, VERIFIED_FORMATS.md):
// - EntityEvents.hurt -> entity/LivingEntityHurtEventJS: getEntity(),
//   getSource() (kubejs-forge-2001.6.5, javap).
// - DamageSource#getActual: KubeJS renames vanilla getEntity to getActual
//   (@RemapForJS in core/mixin/common/DamageSourceMixin). It returns the
//   shooter for projectiles; getImmediate is the arrow or bullet. The vanilla
//   name does not exist in scripts: until 2026-12-06 this script called
//   getSource().getEntity() and threw "Cannot find function getEntity" on
//   every hurt event (seen in /smoke), so no hand-off ever happened.
// - level.getEntitiesWithin, getBoundingBox().inflate, setTarget / getTarget,
//   isMonster: same calls as eg_vanguard_war_cry.js, confirmed in game there.
// - distanceToSqr is vanilla Entity.
// Not yet confirmed in game: that TaCZ bullets report the Gunner as
// DamageSource#getEntity (they are projectiles with the shooter as owner).

const THREAT_GUNNER_STAGE = 'eg.class.gunner'
const THREAT_VANGUARD_STAGE = 'eg.class.vanguard'
const THREAT_HANDOFF_CHANCE = 0.5
const THREAT_HANDOFF_RADIUS = 8          // blocks around the mob
const THREAT_HOLD_TICKS = 3 * 20
const THREAT_ROLL_COOLDOWN_TICKS = 3 * 20
// Same extra list as the war cry: hostile mobs whose category may not be MONSTER.
const THREAT_EXTRA_TYPES = ['iceandfire:fire_dragon', 'iceandfire:ice_dragon', 'iceandfire:lightning_dragon']

// { mob, mobUuid, vanguard, ticksLeft } per handed-off mob. Memory only.
let threatHandoffs = []
// mob UUID -> threatTick of its last roll.
let threatLastRoll = {}
let threatTick = 0
let threatLogged = false

function threatIsHostile(mob) {
  if (mob.isPlayer() || !mob.isAlive()) return false
  if (typeof mob.setTarget !== 'function') return false
  if (mob.isMonster()) return true
  return THREAT_EXTRA_TYPES.includes(String(mob.getType()))
}

function threatIsVanguard(entity) {
  return !!entity && entity.isPlayer() && entity.isAlive() && entity.stages.has(THREAT_VANGUARD_STAGE)
}

function threatNearestVanguard(mob) {
  let best = null
  let bestDistance = 0
  mob.level.getEntitiesWithin(mob.getBoundingBox().inflate(THREAT_HANDOFF_RADIUS)).forEach(entity => {
    if (!threatIsVanguard(entity)) return
    const distance = mob.distanceToSqr(entity)
    if (best === null || distance < bestDistance) {
      best = entity
      bestDistance = distance
    }
  })
  return best
}

function threatOnHurt(event) {
  const mob = event.getEntity()
  if (!threatIsHostile(mob)) return
  const attacker = event.getSource().getActual()
  if (!attacker || !attacker.isPlayer() || !attacker.stages.has(THREAT_GUNNER_STAGE)) return

  const mobUuid = String(mob.getStringUuid())
  const lastRoll = threatLastRoll[mobUuid]
  if (lastRoll !== undefined && threatTick - lastRoll < THREAT_ROLL_COOLDOWN_TICKS) return
  threatLastRoll[mobUuid] = threatTick
  if (Math.random() >= THREAT_HANDOFF_CHANCE) return

  const vanguard = threatNearestVanguard(mob)
  if (!vanguard) return

  threatHandoffs = threatHandoffs.filter(h => h.mobUuid !== mobUuid)
  threatHandoffs.push({ mob: mob, mobUuid: mobUuid, vanguard: vanguard, ticksLeft: THREAT_HOLD_TICKS })
  if (!threatLogged) {
    threatLogged = true
    console.info(`[Expedition Guild] Gunner threat handed to ${vanguard.getProfile().getName()}: ${mob.getType()}`)
  }
}

// Returns true while the hand-off should keep running.
function threatHold(handoff) {
  if (handoff.ticksLeft <= 0 || !handoff.mob.isAlive() || !threatIsVanguard(handoff.vanguard)) return false
  handoff.ticksLeft--
  // Already on a Vanguard (this one, or a war cry): leave it.
  if (threatIsVanguard(handoff.mob.getTarget())) return true
  handoff.mob.setTarget(handoff.vanguard)
  return true
}

function threatTickAll() {
  threatTick++
  if (threatHandoffs.length > 0) threatHandoffs = threatHandoffs.filter(threatHold)
  // Forget old rolls once a minute so the map does not grow forever.
  if (threatTick % 1200 === 0) threatPruneRolls()
}

// Its own function on purpose: Rhino threw "redeclaration of var kept" every
// minute (server log, 2026-12-06) when this const sat inside the if block
// above and the forEach arrow captured it. The catch in threatHandleTick then
// cleared every running hand-off.
function threatPruneRolls() {
  const kept = {}
  Object.keys(threatLastRoll).forEach(uuid => {
    if (threatTick - threatLastRoll[uuid] < THREAT_ROLL_COOLDOWN_TICKS) kept[uuid] = threatLastRoll[uuid]
  })
  threatLastRoll = kept
}

// Rhino pitfall (VERIFIED_FORMATS.md): no const inside the try block.
function threatHandleHurt(event) {
  try {
    threatOnHurt(event)
  } catch (e) {
    console.error(`[Expedition Guild] Gunner threat hand-off failed: ${e}`)
  }
}

function threatHandleTick() {
  try {
    threatTickAll()
  } catch (e) {
    threatHandoffs = []
    console.error(`[Expedition Guild] Gunner threat hold failed, hand-offs cleared: ${e}`)
  }
}

EntityEvents.hurt(event => threatHandleHurt(event))
ServerEvents.tick(event => threatHandleTick())
