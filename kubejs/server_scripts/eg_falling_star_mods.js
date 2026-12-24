// Expedition Guild: what the two attachments of 墜星 do
//
// docs/design/11_EGSF_Guild_Arsenal.md §9 (Project Maintainer, 2026-12-24,
// after trying both). They are TaCZ attachments in tacz/egsf_armory, made by
// scripts/art/build_falling_star_gun.py; TaCZ mounts them, but none of its
// modifiers can do this, so it is done here.
//
// - egsf:supernova_prism, 超新星擴散稜鏡 (muzzle): no beam but a fan in front of
//   the shooter, 50 blocks far. It hurts all it reaches at once, less the
//   further away; walls stop it. The bullets still fly and are made harmless in
//   startup_scripts/eg_falling_star.js. That damage never reaches
//   eg_weapon_penalty.js, so the rule for class and chapter is asked for here.
// - egsf:recoil_wings, 反衝向量噴射翼 (stock): while one fires downwards, the gun
//   pushes the other way, about 80 blocks in one whole beam. Level or upwards it
//   does nothing. The push is given on the shooter's own client
//   (client_scripts/eg_falling_star.js), a player moves himself; here only the
//   landing is made safe, once. A dedicated server needs allow-flight=true, as
//   the guild's server pack has it, or it kicks whoever stays up for 4 seconds.
//
// Sources: getEntitiesWithin, getLookAngle, hasLineOfSight, attack and
// invulnerableTime as in eg_soul_lantern.js and eg_vanguard_forms_skills.js;
// EG_GEAR.gunMultiplier as in eg_vanguard_forms_shoot.js. Called from TaCZ's
// GunFireEvent on the server, once per shot. Seen in game 2026-12-24.

const FM = {
  range: 50, half: 32,             // blocks, and degrees to each side
  every: 4,                        // shots that are dealt as one hit
  near: 0.7, far: 0.25, full: 15,  // of what a shot of the beam deals: up to full blocks away, and at the very end
  damage: 45,                      // as in the gun's data
  shown: 24,                       // numbers at once, at most
  down: -0.2,                      // the wings push when one looks further down than this. FL_PUSH in the client script as well
  safe: 12000                      // milliseconds after a push in which one fall does not hurt
}
const FM_TRUE_DAMAGE = 1.6e22      // only for the creative one, see startup_scripts/eg_falling_star.js
const fmShots = {}                 // uuid -> { count, last }
const fmFlown = {}                 // uuid -> when it last pushed

function fmDamage(shooter) {
  if (!shooter.isPlayer()) return FM.damage * FM.every
  if (global.EG_FALLING_STAR.trueForce(shooter, global.EG_FALLING_STAR.gun)) return FM_TRUE_DAMAGE
  return FM.damage * FM.every * global.EG_GEAR.gunMultiplier(shooter, global.EG_FALLING_STAR.gun)
}

function fmFan(shooter) {
  const look = shooter.getLookAngle()
  const eye = shooter.getEyePosition()
  const least = Math.cos(FM.half * 0.0174533)
  const damage = fmDamage(shooter)
  const source = shooter.isPlayer() ? shooter.damageSources().playerAttack(shooter) : shooter.damageSources().mobAttack(shooter)
  const hit = []
  shooter.level.getEntitiesWithin(shooter.getBoundingBox().inflate(FM.range)).forEach(mob => {
    if (mob === shooter || !mob.isLiving() || !mob.isAlive() || global.EG_FALLING_STAR.spared(mob)) return
    const x = mob.x - eye.x()
    const y = mob.y + mob.getBbHeight() / 2 - eye.y()
    const z = mob.z - eye.z()
    const away = Math.sqrt(x * x + y * y + z * z)
    if (away > FM.range || (away > 2.5 && x * look.x() + y * look.y() + z * look.z() < least * away) || !shooter.hasLineOfSight(mob)) return
    const weak = Math.min(1, Math.max(0, (away - FM.full) / (FM.range - FM.full)))
    mob.invulnerableTime = 0
    mob.attack(source, damage * (FM.near + (FM.far - FM.near) * weak))
    if (hit.length < FM.shown) hit.push(mob.getId())
  })
  if (hit.length > 0 && shooter.isPlayer()) shooter.sendData('egsf_fs_fan', { ids: hit.join(',') })
}

global.EG_FSM_SHOT = (shooter, mods) => {
  const id = String(shooter.getStringUuid())
  const now = Date.now()
  if (mods.thrust && shooter.isPlayer() && shooter.getLookAngle().y() < FM.down) fmFlown[id] = now
  if (!mods.prism) return
  const before = fmShots[id]
  const count = before && now - before.last < 400 ? before.count + 1 : 0
  fmShots[id] = { count: count, last: now }
  if (count % FM.every === 0) fmFan(shooter)
}

EntityEvents.hurt('minecraft:player', event => {
  const id = String(event.entity.getStringUuid())
  if (!fmFlown[id] || String(event.source.getType()) !== 'fall') return
  const since = Date.now() - fmFlown[id]
  delete fmFlown[id]
  if (since < FM.safe) event.cancel()
})

PlayerEvents.loggedOut(event => {
  const id = String(event.player.getStringUuid())
  delete fmShots[id]
  delete fmFlown[id]
})
