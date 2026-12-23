// Expedition Guild: what 徘徊者砲台 does
//
// docs/design/11_EGSF_Guild_Arsenal.md §6; numbers: global.EG_TURRET in
// startup_scripts/eg_prowler_turret.js.
// - Right-click the top of a block: it stands there for a minute. One for each
//   player; putting it down again moves it. Sneaking takes it back.
// - It only ever aims at monsters it can see, so friends, pets and villagers are
//   safe in its way. Its damage is its owner's (kills count for them) and grows
//   with their spell power.
// - A spellbook cast by any Arcanist near it lights a lamp: two Arcanists load it
//   twice as fast. All eight lit, it fires as soon as there is something to hit.
// - It goes when its time is up, or its owner dies, leaves, goes far away or
//   into another dimension.
//
// The wrong class or a chapter too early weakens it like a guild spell:
// global.egSpellChapter (eg_weapon_penalty.js, WP_SPELL_CHAPTER).
//
// Sources: ISSEvents.spellOnCast: eg_frost_staff.js. event.cancel() outside of
// try: VERIFIED_FORMATS.md. Entity#rayTrace(distance) and its block: KubeJS
// EntityKJS / RayTraceResultJS (kubejs-forge-2001.6.5). Level#clip(ClipContext),
// ClipContext$Block / $Fluid, ItemCooldowns#addCooldown: Minecraft 1.20.1.

const TU = global.EG_TURRET
const TU_HOSTILE = ['iceandfire:fire_dragon', 'iceandfire:ice_dragon', 'iceandfire:lightning_dragon']
const TU_CLIP = Java.loadClass('net.minecraft.world.level.ClipContext')
const TU_VEC = Java.loadClass('net.minecraft.world.phys.Vec3')
const TU_BOX = Java.loadClass('net.minecraft.world.phys.AABB')
const TU_VIEW = 96 * 96
const tuStanding = {}     // owner uuid -> { owner, level, x, y, z, yaw, until, shot, lamps, aim }
const tuLoaded = {}       // caster uuid -> Date.now() of their last lamp

function tuTell(turret, data) {
  data.id = turret.owner.getId()
  turret.level.getPlayers().forEach(player => { if (player.distanceToSqr(new TU_VEC(turret.x, turret.y, turret.z)) < TU_VIEW) player.sendData('egsf_turret', data) })
}

function tuShow(turret) {
  tuTell(turret, { op: 'here', x: turret.x, y: turret.y, z: turret.z, yaw: turret.yaw, lamps: turret.lamps, aim: turret.aim })
}

function tuSound(turret, name, volume, pitch) {
  turret.owner.getServer().runCommandSilent(`execute in ${turret.level.dimension} run playsound ${name} player @a[x=${turret.x.toFixed(1)},y=${turret.y.toFixed(1)},z=${turret.z.toFixed(1)},distance=..32] ${turret.x.toFixed(1)} ${turret.y.toFixed(1)} ${turret.z.toFixed(1)} ${volume} ${pitch}`)
}

// ---- putting it down
function tuFold(key) {
  const turret = tuStanding[key]
  if (!turret) return
  delete tuStanding[key]
  tuTell(turret, { op: 'gone' })
  tuSound(turret, 'minecraft:block.iron_trapdoor.close', 0.8, 0.7)
}

function tuPlace(player) {
  const key = String(player.getStringUuid())
  if (player.isCrouching()) {
    if (tuStanding[key]) player.getCooldowns().addCooldown(TU.id, TU.restTicks)
    return tuFold(key)
  }
  if (player.getCooldowns().isOnCooldown(TU.id)) return
  const ray = player.rayTrace(5)
  const block = ray.block
  if (!block || String(ray.facing) !== 'up') return player.setStatusMessage(Text.gray('要放在平坦的地面上'))
  if (!block.up.blockState.canBeReplaced() || !block.up.up.blockState.canBeReplaced()) return player.setStatusMessage(Text.gray('這裡太擠了，需要兩格高'))
  tuFold(key)
  const now = player.getServer().getTickCount()
  tuStanding[key] = { owner: player, level: player.level, x: block.x + 0.5, y: ray.hitY, z: block.z + 0.5, yaw: player.getYaw(), until: now + TU.lasts, shot: now + TU.every, lamps: 0, aim: -1 }
  player.getCooldowns().addCooldown(TU.id, TU.restTicks)
  tuShow(tuStanding[key])
  tuSound(tuStanding[key], 'minecraft:block.anvil.place', 0.5, 1.3)
  tuSound(tuStanding[key], 'minecraft:block.beacon.activate', 0.6, 1.8)
}

ItemEvents.rightClicked(TU.id, event => {
  try {
    tuPlace(event.player)
  } catch (e) {
    console.error('[eg_prowler_turret] place: ' + e)
  }
  event.cancel()
})

// ---- aiming
function tuEye(turret) {
  return new TU_VEC(turret.x, turret.y + TU.headY + TU.muzzle[1], turret.z)
}

function tuMiddle(mob) {
  return new TU_VEC(mob.getX(), mob.getY() + mob.getBbHeight() * 0.6, mob.getZ())
}

function tuSees(turret, eye, mob) {
  return String(turret.level.clip(new TU_CLIP(eye, tuMiddle(mob), 'collider', 'none', turret.owner)).getType()) === 'MISS'
}

// Monsters within range that it can see, the nearest first.
function tuTargets(turret, range) {
  const eye = tuEye(turret)
  const found = []
  turret.level.getEntitiesWithin(new TU_BOX(turret.x - range, turret.y - range, turret.z - range, turret.x + range, turret.y + range, turret.z + range)).forEach(mob => {
    if (mob.isPlayer() || !mob.isLiving() || !mob.isAlive() || !(mob.isMonster() || TU_HOSTILE.indexOf(String(mob.getType())) >= 0)) return
    const away = mob.distanceToSqr(eye)
    if (away <= range * range) found.push({ mob: mob, away: away })
  })
  found.sort((a, b) => a.away - b.away)
  return found.filter(one => tuSees(turret, eye, one.mob)).map(one => one.mob)
}

function tuPower(player) {
  return player.getAttributeTotalValue('irons_spellbooks:spell_power') * global.egSpellChapter(player, TU.id)
}

function tuHit(owner, mob, damage) {
  if (!mob.isAlive() || owner.isRemoved()) return
  const wait = mob.invulnerableTime
  mob.invulnerableTime = 0
  mob.attack(owner.damageSources().indirectMagic(owner, owner), damage)
  mob.invulnerableTime = wait
}

function tuSalvo(turret, targets) {
  const damage = TU.missile * tuPower(turret.owner)
  const aims = []
  for (let i = 0; i < TU.lamps; i++) aims.push(targets[i % targets.length])
  turret.lamps = 0
  aims.forEach((mob, i) => turret.owner.getServer().scheduleInTicks(TU.flight + i * TU.apart, () => tuHit(turret.owner, mob, damage)))
  tuTell(turret, { op: 'salvo', at: aims.map(mob => mob.getId()).join(',') })
  tuSound(turret, 'minecraft:entity.firework_rocket.launch', 1.4, 0.7)
  tuSound(turret, 'minecraft:entity.generic.explode', 0.5, 1.6)
}

function tuWork(key, now) {
  const turret = tuStanding[key]
  const owner = turret.owner
  if (now >= turret.until || owner.isRemoved() || !owner.isAlive() || String(owner.level.dimension) !== String(turret.level.dimension)
    || owner.distanceToSqr(new TU_VEC(turret.x, turret.y, turret.z)) > TU.leash * TU.leash) return tuFold(key)
  if (now % 10 === 0) tuShow(turret)
  if (now < turret.shot) return
  const full = turret.lamps >= TU.lamps
  const targets = tuTargets(turret, full ? TU.far : TU.range)
  turret.shot = now + (targets.length === 0 ? 5 : TU.every)
  turret.aim = targets.length === 0 ? -1 : targets[0].getId()
  if (targets.length === 0) return
  tuShow(turret)
  if (full) return tuSalvo(turret, targets)
  tuTell(turret, { op: 'laser', at: targets[0].getId() })
  tuHit(owner, targets[0], TU.laser * tuPower(owner))
  tuSound(turret, 'minecraft:block.beacon.deactivate', 0.35, 2)
}

ServerEvents.tick(event => {
  const now = event.server.getTickCount()
  Object.keys(tuStanding).forEach(key => {
    try {
      tuWork(key, now)
    } catch (e) {
      delete tuStanding[key]
      console.error('[eg_prowler_turret] ' + e)
    }
  })
})

// ---- loading
function tuLoad(turret, caster) {
  if (turret.lamps >= TU.lamps || String(turret.level.dimension) !== String(caster.level.dimension)) return false
  if (caster.distanceToSqr(new TU_VEC(turret.x, turret.y, turret.z)) > TU.load * TU.load) return false
  turret.lamps++
  tuShow(turret)
  tuSound(turret, 'minecraft:block.note_block.bit', 0.6, (0.7 + turret.lamps * 0.13).toFixed(2))
  return true
}

function tuOnCast(event) {
  const caster = event.getEntity()
  if (!caster || !caster.isPlayer() || String(event.getCastSource()) !== 'SPELLBOOK' || !caster.stages.has('eg.class.arcanist')) return
  const key = String(caster.getStringUuid())
  const now = Date.now()
  if (tuLoaded[key] && now - tuLoaded[key] < TU.loadMs) return
  let any = false
  Object.keys(tuStanding).forEach(owner => { if (tuLoad(tuStanding[owner], caster)) any = true })
  if (any) tuLoaded[key] = now
}

ISSEvents.spellOnCast(event => {
  try {
    tuOnCast(event)
  } catch (e) {
    console.error('[eg_prowler_turret] load: ' + e)
  }
})
