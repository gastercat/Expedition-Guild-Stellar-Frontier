// Expedition Guild: the Fire Dragonsteel Star-Forged casts Flaming Strike
//
// docs/design/04 §13.3: fire dragonsteel goes to the Vanguard, for burst damage
// and boss fights. The Ch6 Fire Dragonsteel Star-Forged (celestisynth:solaris
// with EgGear:"fire_dragonsteel_starforged", function egsf:forge/
// ch6_fire_dragonsteel_starforged) keeps every Solaris skill and adds one:
// when the player holding it hits a mob, Iron's Spells' Flaming Strike goes
// off in front of them, at most once every STRIKE_COOLDOWN_MS.
//
// Project Maintainer, 2026-12-09: a spell instead of a flat boss damage bonus,
// and Flaming Strike rather than Heat Surge (Heat Surge is the Arcanist's
// Elemental Surge fire element). Flaming Strike is a sword arc: its damage is
// spell power + the holder's weapon damage + Fire Aspect (FlamingStrikeSpell
// #getDamage), so it grows with the sword's 29 attack and with the wrong-class
// penalty of eg_weapon_penalty.js. The spell's max level is 5, and anyone who
// can trade for the sword has finished Ch5, so it always casts at level 5.
//
// Arcanist spell penalty: eg_weapon_penalty.js cuts every Iron's spell damage
// to 25% for non-Arcanists. global.EG_SPELL_EXEMPT is set around the cast so
// this one is skipped. onCast runs the whole spell, damage included, before it
// returns (no cast time when called directly, /irons-spell step 3), so the
// flag covers exactly this cast.
//
// The cooldown is written before the cast: the strike's own hits fire
// EntityEvents.hurt again with the same player as attacker, and must not cast
// another strike.
//
// Sources (server script, Mojang names work, VERIFIED_FORMATS.md):
// - EntityEvents.hurt: getEntity(), getSource(); DamageSource#getActual is the
//   real attacker (KubeJS rename), as in eg_gunner_threat.js.
// - SpellRegistry getSpell(String), MagicData.getPlayerMagicData,
//   AbstractSpell.onCast, CastSource.COMMAND: as surgeIronCast in
//   eg_elemental_surge.js (tried in game 2026-12-08).
// - FlamingStrikeSpell (irons_spellbooks-1.20.1-3.16.4.jar, javap): LONG cast,
//   max level 5, onCast reads no AdditionalCastData (it hits a box in front
//   of where the caster looks), getDamage as above.
// - The EgGear tag is read from String(nbt) with a regex, as in
//   eg_weapon_penalty.js.
// Not yet tried in game: Flaming Strike called this way.
// Names are prefixed with strike because server scripts share one scope.

const STRIKE_GEAR = 'fire_dragonsteel_starforged'
const STRIKE_GEAR_TAG = /EgGear:"([^"]+)"/
const STRIKE_SPELL = 'irons_spellbooks:flaming_strike'
const STRIKE_LEVEL = 5
const STRIKE_COOLDOWN_MS = 8000
const STRIKE_SPELLS = Java.loadClass('io.redspace.ironsspellbooks.api.registry.SpellRegistry')
const STRIKE_MAGIC = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
const STRIKE_SOURCE = Java.loadClass('io.redspace.ironsspellbooks.api.spells.CastSource')

// player uuid -> Date.now() of the last strike
const strikeLastCast = {}

function strikeHoldsGear(player) {
  const nbt = player.getMainHandItem().nbt
  if (!nbt) return false
  const match = STRIKE_GEAR_TAG.exec(String(nbt))
  return !!match && match[1] === STRIKE_GEAR
}

function strikeCast(player) {
  const spell = STRIKE_SPELLS['getSpell(java.lang.String)'](STRIKE_SPELL)
  const magic = STRIKE_MAGIC.getPlayerMagicData(player)
  global.EG_SPELL_EXEMPT = true
  try {
    spell.onCast(player.level, STRIKE_LEVEL, player, STRIKE_SOURCE.COMMAND, magic)
  } finally {
    global.EG_SPELL_EXEMPT = false
  }
}

function strikeOnHurt(event) {
  const attacker = event.getSource().getActual()
  if (!attacker || !attacker.isPlayer()) return
  if (event.getEntity() === attacker) return
  if (!strikeHoldsGear(attacker)) return
  // A 星紋 replaces the weapon's own effect (eg_engravings.js).
  if (global.EG_ENGRAVING.of(attacker.getMainHandItem())) return
  const key = String(attacker.getStringUuid())
  const now = Date.now()
  if (strikeLastCast[key] && now - strikeLastCast[key] < STRIKE_COOLDOWN_MS) return
  strikeLastCast[key] = now
  strikeCast(attacker)
}

EntityEvents.hurt(event => {
  try {
    strikeOnHurt(event)
  } catch (e) {
    global.EG_SPELL_EXEMPT = false
    console.error(`[Expedition Guild] Star-Forged strike failed: ${e}`)
  }
})
