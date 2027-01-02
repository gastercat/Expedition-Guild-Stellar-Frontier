// Expedition Guild: the star cores of 璇璣 and the small black holes they become
//
// docs/design/12 §3; the numbers are global.EG_CODEX in startup_scripts/eg_star_codex.js.
// - A spell cast from the spellbook sends one, every restMs at most, towards the monster nearest to the crosshair.
//   Scrolls, the thread (引星) and 元素刃 send none.
// - It only strikes monsters, and flies past everybody else. What it strikes gets a 星痕, as from a spell.
// - The hole draws in monsters that are no bosses (bospIsBoss), never players, villagers or animals, and then bursts;
//   the burst hurts bosses as well. What it does is a script's damage: it sends no cores and sets off no skill.
//
// On the moon it works as on the Earth: whoever was drawn in is let down softly, or would drift away.
// Sources: soStrike, SO_HOSTILE (eg_soul_lantern.js), bospIsBoss (eg_boss_spells.js). Probed on the Earth and on the
// moon with one player 2027-01-02.

const CX = global.EG_CODEX
const CX_BOX = Java.loadClass('net.minecraft.world.phys.AABB')
const CX_VEC = Java.loadClass('net.minecraft.world.phys.Vec3')
const cxRested = {}                     // player uuid -> when the last core went
const cxCores = []                      // { key, by, to, level, x, y, z, vx, vy, vz, age }
const cxHoles = []                      // { key, by, level, x, y, z, age }
let cxKey = 0
let cxSaid = 0

function cxTry(what, run) {
  try {
    run()
  } catch (e) {
    if (cxSaid++ < 10) console.error(`[eg_star_codex] ${what}: ${e}`)
  }
}

function cxTell(one, data) {
  data.key = one.key
  one.level.getPlayers().forEach(player => { if (npcFar(player, one.x, one.y, one.z) < 4096) player.sendData('egsf_codex', data) })
}

function cxSound(one, name, volume, pitch) {
  one.by.getServer().runCommandSilent(`execute in ${one.level.dimension} positioned ${one.x.toFixed(1)} ${one.y.toFixed(1)} ${one.z.toFixed(1)} run playsound ${name} player @a[distance=..32] ~ ~ ~ ${volume} ${pitch}`)
}

function cxPrey(mob) {
  return mob.isLiving() && mob.isAlive() && !mob.isPlayer() && (mob.isMonster() || SO_HOSTILE.indexOf(String(mob.getType())) >= 0)
}

function cxNear(one, reach) {
  const found = []
  one.level.getEntitiesWithin(new CX_BOX(one.x - reach, one.y - reach, one.z - reach, one.x + reach, one.y + reach, one.z + reach)).forEach(mob => { if (cxPrey(mob)) found.push(mob) })
  return found
}

// ---- sending
// Whom the player means: a monster in sight, the one with the smallest angle to where they look.
function cxAim(player) {
  const look = player.getLookAngle()
  let best = null
  let most = 0.6
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(CX.reach)).forEach(mob => {
    if (!cxPrey(mob)) return
    const x = mob.getX() - player.getX()
    const y = mob.getY() + mob.getBbHeight() / 2 - player.getEyeY()
    const z = mob.getZ() - player.getZ()
    const straight = (x * look.x() + y * look.y() + z * look.z()) / Math.max(0.01, Math.sqrt(x * x + y * y + z * z))
    if (straight <= most || !player.hasLineOfSight(mob)) return
    most = straight
    best = mob
  })
  return best
}

function cxOnCast(event) {
  const player = event.getEntity()
  if (!player || !player.isPlayer() || String(event.getCastSource()) !== 'SPELLBOOK') return
  if (!player.stages.has('eg.class.arcanist') || !CX.is(player.getOffhandItem())) return
  const id = String(player.getStringUuid())
  const now = Date.now()
  if (cxRested[id] && now - cxRested[id] < CX.restMs) return
  const mob = cxAim(player)
  if (!mob) return
  cxRested[id] = now
  cxSend(player, mob)
}

function cxSend(player, mob) {
  const a = player.yaw * 0.0174533                         // forwards is (-sin, cos), to the left (cos, sin)
  const look = player.getLookAngle()
  const core = {
    key: ++cxKey, by: player, to: mob, level: player.level, age: 0, light: global.EG_STAFF_LIGHT(player.getMainHandItem()) || 'starfall',
    x: player.getX() + Math.cos(a) * 0.8, y: player.getEyeY() + 0.15, z: player.getZ() + Math.sin(a) * 0.8,
    vx: look.x() * CX.speed, vy: look.y() * CX.speed, vz: look.z() * CX.speed
  }
  cxCores.push(core)
  cxTell(core, { op: 'core', light: core.light, by: player.getId(), x: core.x, y: core.y, z: core.z })
  cxSound(core, 'minecraft:block.amethyst_block.resonate', 1, 1.5)
}

// ---- flying
function cxSteer(core) {
  const x = core.to.getX() - core.x
  const y = core.to.getY() + core.to.getBbHeight() * 0.5 - core.y
  const z = core.to.getZ() - core.z
  const k = CX.speed / Math.max(0.01, Math.sqrt(x * x + y * y + z * z))
  const turn = Math.min(1, CX.turn + core.age * 0.01)                // sharper as it goes on, or it would circle
  core.vx += (x * k - core.vx) * turn
  core.vy += (y * k - core.vy) * turn
  core.vz += (z * k - core.vz) * turn
}

// True while it flies.
function cxFly(core) {
  core.age++
  if (core.to.isAlive()) cxSteer(core)
  core.x += core.vx
  core.y += core.vy
  core.z += core.vz
  const struck = cxNear(core, 0.45)[0]
  const wall = !struck && core.level.getBlock(Math.floor(core.x), Math.floor(core.y), Math.floor(core.z)).blockState.isSolid()
  if (!struck && !wall && core.age < CX.life) {
    cxTell(core, { op: 'move', x: core.x, y: core.y, z: core.z })
    return true
  }
  cxTell(core, { op: 'gone' })
  if (core.by.isRemoved() || !struck && !wall) return false
  if (struck) {
    cxHurt(core.by, struck, CX.hit)
    global.EG_STARMARK_HIT(core.by, struck)
  }
  cxOpen(core)
  return false
}

function cxHurt(player, mob, damage) {
  if (String(player.level.dimension) === String(mob.level.dimension)) soStrike(player, mob, damage * player.getAttributeTotalValue('irons_spellbooks:spell_power'))
}

// ---- the hole
function cxOpen(core) {
  const hole = { key: ++cxKey, by: core.by, level: core.level, x: core.x, y: core.y, z: core.z, age: 0 }
  cxHoles.push(hole)
  cxTell(hole, { op: 'hole', light: core.light, x: hole.x, y: hole.y, z: hole.z })
  cxSound(hole, 'minecraft:block.beacon.deactivate', 0.9, 1.7)
}

function cxDraw(hole, mob) {
  const x = hole.x - mob.getX()
  const y = hole.y - mob.getY() - mob.getBbHeight() * 0.5
  const z = hole.z - mob.getZ()
  const far = Math.max(0.05, Math.sqrt(x * x + y * y + z * z))
  const k = Math.min(0.55, far * 0.28) / far
  mob.setDeltaMovement(new CX_VEC(x * k, y * k * 0.8 + 0.02, z * k))
  mob.hurtMarked = true
  mob.fallDistance = 0
}

// True while it is open.
function cxHold(hole) {
  hole.age++
  if (hole.by.isRemoved()) { cxTell(hole, { op: 'burst' }); return false }
  if (hole.age <= CX.hold) {
    cxNear(hole, CX.pull).forEach(mob => { if (!bospIsBoss(mob)) cxDraw(hole, mob) })
    return true
  }
  cxTell(hole, { op: 'burst' })
  cxSound(hole, 'minecraft:entity.generic.explode', 0.5, 1.6)
  cxSound(hole, 'minecraft:block.amethyst_cluster.break', 1.2, 0.7)
  cxNear(hole, CX.boom).forEach(mob => {
    cxHurt(hole.by, mob, CX.burst)
    if (bospIsBoss(mob)) return
    mob.setDeltaMovement(mob.getDeltaMovement().scale(0.2))
    mob.hurtMarked = true
  })
  return false
}

function cxTick() {
  for (let i = cxCores.length - 1; i >= 0; i--) if (!cxFly(cxCores[i])) cxCores.splice(i, 1)
  for (let i = cxHoles.length - 1; i >= 0; i--) if (!cxHold(cxHoles[i])) cxHoles.splice(i, 1)
}

ISSEvents.spellOnCast(event => { cxTry('cast', () => cxOnCast(event)) })
ServerEvents.tick(event => { cxTry('tick', () => cxTick()) })
