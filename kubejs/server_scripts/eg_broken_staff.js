// Expedition Guild: 蒼穹聖扉 · 緘默之翼, the 斷杖 (docs/design/11 §13). PROTOTYPE, test branch only.
//
// The item: startup_scripts/eg_broken_staff_item.js; how it looks and moves:
// client_scripts/eg_broken_staff_model.js. Sneak and right-click at an enemy: God Wand's
// Silent Gate opens, cast by the player, so its camera takes over.
//
//   tick 0-480    the gate comes down and opens; the caster cannot move
//   tick 492-592  beams, a volley every 4 ticks (gateBarrageTicks in the config)
//   tick 662      the gate falls shut: the real hit, in BS.parts parts
//                 and the camera is given back, so that they see it land. For
//                 the second and a half before it there is no sound at all
//                 (client_scripts/eg_broken_staff.js)
//   tick 845      the gate has gone up again
//
// The caster takes a fifth of all damage and is not pushed until a moment after
// the gate has shut, or until they do something themselves then. It is not
// invulnerability: God Wand only gives that to its own wand.
//
// God Wand's own wand is not drawn: wandSkin FIST in config/godwand-client.json.
//
// Not a word is said (Project Maintainer, 2026-12-26): no chat line, no title,
// and the music stops. Only refusals are written, over the hotbar.
//
// Sources:
// - GodWandApi.castAsEntity, called by signature, isEntityCasting,
//   cancelEntityCast; the ticks above: SilentGateSequence (BUILD_TICKS 480,
//   ACTIVATE_TICKS 12, END_CLOSE 70, ENDING_TICKS 238, RETURN_TICKS 15) and
//   EntitySkillRunner$EntitySilentGateTask (God Wand 1.10.6, javap). Confirmed
//   in game with the probe of #386 (2026-12-24).
// - The gate aims within 64 blocks (32 up and down) of where the target stood
//   when it was cast: the same task. The last hit uses the same box.
// - indirectMagic, invulnerableTime, SO_UNSTOPPABLE: eg_soul_lantern.js. Parts,
//   because Cataclysm's bosses cap a single hit.

const BS = {
  staff: 'egsf:broken_staff',
  range: 48,
  beam: 35,           // must be gateBeamDamage in config/godwand-server.json
  strike: 11000,      // on the main target, times spell power
  others: 0.4,        // of that on everyone else
  parts: 10,
  apart: 1,           // ticks between two parts: they should feel like one
  hush: 30,           // ticks of silence before it
  steady: 30,         // ticks after it that the caster is still guarded
  push: 1.4,          // how hard the others are thrown back
  taken: 0.2,         // of the damage, after armor
  across: 64,
  upDown: 32,
  open: 480,
  shut: 662,          // 480 + 12 + gateBarrageTicks + 70
  over: 845,
  coolMs: 300000,
  brokenMs: 60000,    // when the caster falls, or lets go, before it is open
  creativeMs: 5000
}
const BS_API = Java.loadClass('net.godwand.api.GodWandApi')
const BS_SKILL = Java.loadClass('net.godwand.api.GodWandSkill')
const BS_OPTIONS = Java.loadClass('net.godwand.api.CastOptions')
const BS_CAST = 'castAsEntity(net.minecraft.world.entity.LivingEntity,net.godwand.api.GodWandSkill,net.minecraft.world.entity.LivingEntity,net.godwand.api.CastOptions)'
const BS_BOX = Java.loadClass('net.minecraft.world.phys.AABB')
const BS_HOSTILE = ['iceandfire:fire_dragon', 'iceandfire:ice_dragon', 'iceandfire:lightning_dragon']
const BS_UNSTOPPABLE = ['outOfWorld', 'genericKill', 'starve']
const bsGates = {}    // caster uuid -> { player, level, target, x, y, z, at, guarded, stood, power }
const bsReady = {}    // caster uuid -> Date.now() from which it can be cast again
let bsStriking = false

function bsIsPrey(mob) {
  return !mob.isPlayer() && mob.isLiving() && mob.isAlive() && (mob.isMonster() || BS_HOSTILE.indexOf(String(mob.getType())) >= 0)
}

function bsKnows(player) {
  return player.stages.has('eg.class.arcanist')
}

function bsPower(player) {
  return player.getAttributeTotalValue('irons_spellbooks:spell_power') * global.egSpellChapter(player, 'egsf:broken_staff')
}

function bsAge(gate) {
  return gate.level.getServer().getTickCount() - gate.at
}

// ---- opening
// What the crosshair is on, or else the nearest one in front.
function bsTarget(player) {
  const ray = player.rayTrace(BS.range, false)
  if (ray && ray.entity && bsIsPrey(ray.entity)) return ray.entity
  const look = player.getLookAngle()
  let best = null
  let near = BS.range
  player.level.getEntitiesWithin(player.getBoundingBox().inflate(BS.range)).forEach(mob => {
    if (!bsIsPrey(mob)) return
    const x = mob.getX() - player.getX()
    const y = mob.getY() + mob.getBbHeight() / 2 - player.getEyeY()
    const z = mob.getZ() - player.getZ()
    const away = Math.sqrt(x * x + y * y + z * z)
    if (away >= near || x * look.x() + y * look.y() + z * look.z() < 0.7 * away || !player.hasLineOfSight(mob)) return
    best = mob
    near = away
  })
  return best
}

function bsTaken(player) {
  return Object.keys(bsGates).some(key => bsGates[key].level === player.level && bsGates[key].player.distanceToSqr(player) < 256 * 256)
}

// What to tell the player instead, or null when the gate is opening.
function bsOpen(player) {
  const key = String(player.getStringUuid())
  if (!bsKnows(player)) return '它沒有反應'
  if (bsTaken(player)) return '天上已經有一扇門了'
  const wait = (bsReady[key] || 0) - Date.now()
  if (wait > 0) return `它還在休息：${Math.ceil(wait / 1000)} 秒`
  if (!player.level.canSeeSky(player.blockPosition())) return '要看得到天空'
  const target = bsTarget(player)
  if (!target) return '前面 48 格內沒有敵人'
  if (!BS_API[BS_CAST](player, BS_SKILL.SILENT_GATE, target, BS_OPTIONS.safeDefaults())) return '它沒有反應'
  bsGates[key] = {
    player: player, level: player.level, target: target, x: target.getX(), y: target.getY(), z: target.getZ(),
    at: player.getServer().getTickCount(), guarded: true, stood: false,
    power: bsPower(player)     // as it was when the gate was called, whatever is in the hand when it shuts
  }
  bsCool(key, player, BS.coolMs)
  return null
}

function bsCool(key, player, ms) {
  bsReady[key] = Date.now() + (player.isCreative() ? BS.creativeMs : ms)
}

ItemEvents.rightClicked(BS.staff, event => {
  if (!event.player.isCrouching()) return
  let answer = '它沒有反應'
  try {
    answer = bsOpen(event.player)
  } catch (e) {
    console.error('[eg_broken_staff] open: ' + e)
  }
  if (answer) event.player.setStatusMessage(Text.gray(answer))
  event.cancel()
})

// ---- the caster
function bsGateOf(entity) {
  return entity.isPlayer() ? bsGates[String(entity.getStringUuid())] : undefined
}

global.EG_BROKEN_STAFF_GUARD = event => {
  const gate = bsGateOf(event.getEntity())
  if (!gate || !gate.guarded || BS_UNSTOPPABLE.indexOf(String(event.getSource().getType())) >= 0) return
  const attacker = event.getSource().getPlayer()
  if (attacker && attacker.isPlayer()) return                        // a duel is a duel
  event.setAmount(event.getAmount() * BS.taken)
}

global.EG_BROKEN_STAFF_STAND = event => {
  const gate = bsGateOf(event.getEntity())
  return !!gate && gate.guarded
}

// The gate's beams are plain magic of one fixed size; that is how they are told
// from anything else the caster has standing about, such as 獸鳴哨衛. Apotheosis'
// critical hits come before this event reaches us (local server, 2026-12-26).
function bsIsBeam(caster, amount) {
  return Math.abs(amount - BS.beam) < 0.01 || Math.abs(amount - BS.beam * caster.getAttributeTotalValue('attributeslib:crit_damage')) < 0.01
}

global.EG_BROKEN_STAFF_BEAM = event => {
  if (bsStriking) return
  const caster = event.getSource().getPlayer()
  const gate = caster ? bsGateOf(caster) : undefined
  if (!gate) return
  const age = bsAge(gate)
  if (age >= BS.open && age < BS.shut && bsIsBeam(caster, event.getAmount())) event.setAmount(event.getAmount() * gate.power)
  else if (age > BS.shut + BS.parts * BS.apart) gate.guarded = false
}

// The lanterns answer every spell: client_scripts/eg_broken_staff_model.js.
function bsAnswer(player) {
  if (!player || !player.isPlayer() || String(player.getMainHandItem().id) !== BS.staff) return
  player.level.getPlayers().forEach(other => { if (other.distanceToSqr(player) < 64 * 64) other.sendData('egsf_staff_spell', { id: player.getId() }) })
  player.getServer().runCommandSilent(`execute in ${player.level.dimension} positioned ${player.getX().toFixed(2)} ${player.getY().toFixed(2)} ${player.getZ().toFixed(2)} run playsound egsf:broken_staff.release player @a[distance=..24] ~ ~ ~ 0.6 1`)
}

ISSEvents.spellOnCast(event => {
  try {
    bsAnswer(event.getEntity())
  } catch (e) {
    console.error('[eg_broken_staff] answer: ' + e)
  }
  const gate = bsGateOf(event.getEntity())
  if (gate && bsAge(gate) > BS.shut) gate.guarded = false
})

// ---- the gate falls shut
function bsPrey(gate) {
  const found = []
  gate.level.getEntitiesWithin(new BS_BOX(
    gate.x - BS.across, gate.y - BS.upDown, gate.z - BS.across, gate.x + BS.across, gate.y + BS.upDown, gate.z + BS.across
  )).forEach(mob => { if (bsIsPrey(mob)) found.push(mob) })
  return found
}

// The one it was cast at, or the toughest one left.
function bsMain(gate, prey) {
  const same = prey.filter(mob => mob === gate.target)
  if (same.length > 0) return same[0]
  return prey.reduce((best, mob) => !best || mob.getHealth() > best.getHealth() ? mob : best, null)
}

function bsPart(gate, main, damage, part) {
  if (!gate.player.isAlive() || gate.player.isRemoved()) return
  const source = gate.player.damageSources().indirectMagic(gate.player, gate.player)
  bsStriking = true
  try {
    bsPrey(gate).forEach(mob => {
      mob.invulnerableTime = 0
      mob.attack(source, mob === main ? damage : damage * BS.others)
    })
  } finally {
    bsStriking = false
  }
  if (part === 0) bsThrow(gate, main)
}

function bsThrow(gate, main) {
  if (!main) return
  bsPrey(gate).forEach(mob => {
    if (mob === main) return
    const x = main.getX() - mob.getX()
    const z = main.getZ() - mob.getZ()
    const away = Math.sqrt(x * x + z * z)
    if (away < 24) mob.knockback(BS.push * (1 - away / 32), x, z)
  })
}

// Everyone near sees and feels it; only the caster gets the camera back.
function bsTell(gate, data) {
  gate.level.getPlayers().forEach(player => {
    if (player.distanceToSqr(gate.player) > 192 * 192) return
    data.own = player === gate.player
    player.sendData('egsf_staff', data)
  })
}

function bsPlace(mob) {
  return `${mob.getX().toFixed(2)},${mob.getY().toFixed(2)},${mob.getZ().toFixed(2)},${mob.getBbHeight().toFixed(2)}`
}

function bsSlam(gate) {
  // our own: scripts/art/staff_sounds.py
  bsRun(gate, 'execute as @a[distance=..192] at @s run playsound egsf:broken_staff.shut player @s ~ ~ ~ 1 1')
  bsRun(gate, 'particle minecraft:explosion_emitter ~ ~1 ~ 3 0.5 3 0 6 force')
}

function bsShut(gate) {
  const prey = bsPrey(gate)
  const main = bsMain(gate, prey)
  const damage = BS.strike / BS.parts * gate.power
  console.info(`[eg_broken_staff] shut: ${prey.length} within reach, ${damage.toFixed(0)} x ${BS.parts} on ${main ? main.getType() : 'nobody'}`)
  bsTell(gate, {
    op: 'slam', main: main ? bsPlace(main) : `${gate.x.toFixed(2)},${gate.y.toFixed(2)},${gate.z.toFixed(2)},0`, hit: main !== null,
    others: prey.filter(mob => mob !== main).slice(0, 24).map(mob => bsPlace(mob)).join(';')
  })
  gate.level.getServer().scheduleInTicks(1, () => bsSlam(gate))      // the sound is back by then
  for (let i = 0; i < BS.parts; i++) bsLater(gate, main, damage, i)
}

function bsLater(gate, main, damage, part) {
  gate.level.getServer().scheduleInTicks(1 + part * BS.apart, () => bsPart(gate, main, damage, part))
}

function bsRun(gate, command) {
  gate.level.getServer().runCommandSilent(`execute in ${gate.level.dimension} positioned ${gate.x.toFixed(2)} ${gate.y.toFixed(2)} ${gate.z.toFixed(2)} run ${command}`)
}

// ---- taken in the hand, and put away
// Heard by everyone near. Only once it has been held for a moment, so that
// scrolling past it is silent; and nothing for one that was held on joining.
const bsHeld = {}      // player uuid -> ticks it has been in the hand, 0 when it is not
const BS_WAKE = 3
const BS_NEAR = 24

function bsHear(player, name, volume) {
  player.getServer().runCommandSilent(`execute in ${player.level.dimension} positioned ${player.getX().toFixed(2)} ${player.getY().toFixed(2)} ${player.getZ().toFixed(2)} run playsound egsf:broken_staff.${name} player @a[distance=..${BS_NEAR}] ~ ~ ~ ${volume} 1`)
}

function bsWatchHand(player) {
  const key = String(player.getStringUuid())
  const holds = String(player.getMainHandItem().id) === BS.staff
  if (bsHeld[key] === undefined) bsHeld[key] = holds ? BS_WAKE + 1 : 0
  if (holds) {
    if (bsHeld[key] <= BS_WAKE && ++bsHeld[key] === BS_WAKE) bsHear(player, 'wake', 0.8)
    return
  }
  if (bsHeld[key] >= BS_WAKE && player.isAlive()) {
    player.getServer().runCommandSilent(`execute as ${key} at @s run stopsound @a[distance=..${BS_NEAR}] player egsf:broken_staff.wake`)
    bsHear(player, 'sleep', 0.7)
  }
  bsHeld[key] = 0
}

ServerEvents.tick(event => {
  event.server.getPlayerList().getPlayers().forEach(player => {
    try {
      bsWatchHand(player)
    } catch (e) {
      console.error('[eg_broken_staff] hand: ' + e)
    }
  })
})

PlayerEvents.loggedOut(event => { delete bsHeld[String(event.player.getStringUuid())] })

// ---- every tick while a gate is up
function bsLost(gate) {
  const player = gate.player
  return !player.isAlive() || player.isRemoved() || String(player.level.dimension) !== String(gate.level.dimension)
}

function bsEnd(key, gate) {
  delete bsGates[key]
  if (bsAge(gate) < BS.open) bsCool(key, gate.player, BS.brokenMs)
}

function bsStep(key, gate) {
  const age = bsAge(gate)
  if (age % 40 === 0) bsRun(gate, 'stopsound @a[distance=..96] music')
  if (bsLost(gate)) return bsEnd(key, gate)
  // God Wand's own hint says that sneaking stops it, so it does here as well.
  if (!gate.player.isCrouching()) gate.stood = true
  else if (gate.stood && age < BS.open) BS_API.cancelEntityCast(gate.player)
  if (age > 1 && age < BS.open && !BS_API.isEntityCasting(gate.player)) return bsEnd(key, gate)
  if (age === BS.shut - BS.hush) bsTell(gate, { op: 'hush', ticks: BS.hush })
  if (age === BS.shut) bsShut(gate)
  if (age === BS.shut + BS.steady) gate.guarded = false
  if (age >= BS.over) bsEnd(key, gate)
}

ServerEvents.tick(event => {
  Object.keys(bsGates).forEach(key => {
    try {
      bsStep(key, bsGates[key])
    } catch (e) {
      console.error('[eg_broken_staff] step: ' + e)
      delete bsGates[key]
    }
  })
})

PlayerEvents.loggedOut(event => {
  const gate = bsGateOf(event.player)
  if (gate) bsEnd(String(event.player.getStringUuid()), gate)
})

// The wand itself is not for anyone.
ServerEvents.recipes(event => {
  event.remove({ mod: 'godwand' })
})
