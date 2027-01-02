// Expedition Guild: 霜淵聖諭 · 凜冬 casts Frostwave
//
// docs/design/12 §2: ice dragonsteel goes to the Arcanist, for crowd
// control and slows. The Ch6 staff (egsf:ice_dragonsteel_staff, registered in
// kubejs/startup_scripts/eg_frost_staff.js) adds one skill: when an Arcanist
// holding it casts a spell, Iron's Spells' Frostwave goes off around them, at
// most once every FROST_COOLDOWN_MS (Project Maintainer, 2026-12-10, chosen
// over a shield on hit or +1 ice spell level). Like the Vanguard's Flaming
// Strike and the Gunner's Chain Lightning, it is a spell cast for the player.
//
// Frostwave's max level is 8, and anyone who can trade for the staff has
// finished Ch5, so it always casts at level 8.
//
// Frostwave itself deals no damage: it only puts Iron's Chilled on every
// living thing in its radius that is not an ally and is in line of sight
// (FrostwaveSpell#onCast, javap). The Project Maintainer (2026-12-10) wanted
// damage too, base 8 scaled by spell power, so frostDamage hits the same
// targets, with the same tests, for FROST_DAMAGE x getEntityPowerMultiplier
// (config power multiplier x spell power x ice spell power), as Iron's own
// ice spell damage: about 11 with this staff alone, more in an ice robe.
// DamageSources.applyDamage with the spell's damage source applies the
// target's ice resistance and counts as the player's spell.
//
// Our own Frostwave is cast with CastSource.COMMAND through onCast, which
// does not post SpellOnCastEvent (the player's own cast does), so it should
// never reach ISSEvents.spellOnCast; frostShouldTrigger is where any cast
// source is let through or not.
// The cast runs a tick later, outside the event of the spell that set it off.
//
// Sources:
// - ISSEvents.spellOnCast (irons_spells_js-1.20.1-6.5-3.16-r3, javap): a
//   server event, SpellOnCastEventJS getEntity / getSpellId / getSchoolType /
//   getCastSource, wrapping Iron's SpellOnCastEvent.
// - SpellRegistry getSpell(String), MagicData.getPlayerMagicData,
//   AbstractSpell.onCast, CastSource: as surgeIronCast in eg_elemental_surge.js
//   (Frostwave cast this way, confirmed in game 2026-12-08).
// - FrostwaveSpell (irons_spellbooks-1.20.1-3.16.4, javap): max level 8,
//   getRadius(int, LivingEntity), targets filtered by
//   DamageSources.isFriendlyFireBetween and Utils.hasLineOfSight(level,
//   caster, target, true), then distanceToSqr < radius^2.
// - AbstractSpell getEntityPowerMultiplier(LivingEntity), getDamageSource(Entity);
//   DamageSources.applyDamage(Entity, float, DamageSource) (javap).
// - level.getEntitiesWithin(AABB) (KubeJS LevelKJS); AABB#inflate(double).
// Confirmed in game by the Project Maintainer (2026-12-10, #218): a spellbook
// cast sets off the Frostwave, which chills and damages nearby mobs.
// Names are prefixed with frost because server scripts share one scope.
// Every const sits at the top of its function: Rhino throws "redeclaration
// of var" for a const inside a block of a function holding an arrow function
// (VERIFIED_FORMATS.md, 2026-12-10).

const FROST_SPELL = 'irons_spellbooks:frostwave'
const FROST_LEVEL = 8
const FROST_COOLDOWN_MS = 8000
const FROST_DAMAGE = 8
const FROST_DAMAGE_SOURCES = Java.loadClass('io.redspace.ironsspellbooks.damage.DamageSources')
const FROST_UTILS = Java.loadClass('io.redspace.ironsspellbooks.api.util.Utils')
// Utils.hasLineOfSight has an (Entity, Entity) and a (Vec3, Vec3) form, and
// Rhino calls entities ambiguous between the two (local server probe,
// 2026-12-10), so frostDamage names it by signature, called on the class like
// SpellRegistry['getSpell(java.lang.String)'] (VERIFIED_FORMATS.md).
const FROST_LOS_SIG = 'hasLineOfSight(net.minecraft.world.level.Level,net.minecraft.world.entity.Entity,net.minecraft.world.entity.Entity,boolean)'
const FROST_SPELLS = Java.loadClass('io.redspace.ironsspellbooks.api.registry.SpellRegistry')
const FROST_MAGIC = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
const FROST_SOURCE = Java.loadClass('io.redspace.ironsspellbooks.api.spells.CastSource')

// player uuid -> Date.now() of the last Frostwave, or of the last skill of the two
// other staffs of Ch6 (eg_ch6_staff_skills.js): they share it
const frostLastCast = {}

// Which of the player's casts set off a Frostwave. The player is already
// known to be an Arcanist holding the staff. Only spellbook casts count
// (Project Maintainer, 2026-12-10): a scroll is used up in one cast, so a
// cheap scroll would buy a free Frostwave, and COMMAND is our own cast and
// /cast. A Frostwave the player casts from the book also counts.
function frostShouldTrigger(event) {
  const source = String(event.getCastSource())
  return source === 'SPELLBOOK'
}

function frostDamage(player, spell, multiplier) {
  const level = player.level
  const radius = spell.getRadius(FROST_LEVEL, player)
  const amount = FROST_DAMAGE * multiplier * spell.getEntityPowerMultiplier(player)
  const source = spell.getDamageSource(player)
  const box = player.getBoundingBox().inflate(radius)
  let hits = 0
  level.getEntitiesWithin(box).forEach(target => {
    if (target === player || !target.isLiving() || !target.isAlive()) return
    if (target.distanceToSqr(player) >= radius * radius) return
    if (FROST_DAMAGE_SOURCES.isFriendlyFireBetween(target, player)) return
    if (!FROST_UTILS[FROST_LOS_SIG](level, player, target, true)) return
    FROST_DAMAGE_SOURCES.applyDamage(target, amount, source)
    hits++
  })
  return hits
}

// multiplier: on the damage only; the 三重奏 engraving (eg_engravings.js) uses 2.
function frostCast(player, multiplier) {
  const spell = FROST_SPELLS['getSpell(java.lang.String)'](FROST_SPELL)
  const magic = FROST_MAGIC.getPlayerMagicData(player)
  spell.onCast(player.level, FROST_LEVEL, player, FROST_SOURCE.COMMAND, magic)
  return frostDamage(player, spell, multiplier)
}

function frostOnCast(event) {
  const player = event.getEntity()
  if (!player || !player.isPlayer()) return
  yhTurn(player, event)                                      // eg_yuheng.js: an ice spell lights the ice first
  if (global.EG_STAFF_LIGHT(player.getMainHandItem()) !== 'winter') return
  if (!player.stages.has('eg.class.arcanist')) return
  if (!frostShouldTrigger(event)) return
  // A 星紋 replaces the staff's own effect (eg_engravings.js).
  if (global.EG_ENGRAVING.of(player.getMainHandItem())) return
  const key = String(player.getStringUuid())
  const now = Date.now()
  if (frostLastCast[key] && now - frostLastCast[key] < FROST_COOLDOWN_MS) return
  frostLastCast[key] = now
  stTell(player, { op: 'cool', ms: FROST_COOLDOWN_MS })      // eg_star_mark.js; 月祈 shows it
  player.getServer().scheduleInTicks(1, () => {
    try {
      if (player.isAlive()) frostCast(player, 1)
    } catch (e) {
      console.error(`[Expedition Guild] frost staff cast failed: ${e}`)
    }
  })
}

ISSEvents.spellOnCast(event => {
  try {
    frostOnCast(event)
  } catch (e) {
    console.error(`[Expedition Guild] frost staff failed: ${e}`)
  }
})
