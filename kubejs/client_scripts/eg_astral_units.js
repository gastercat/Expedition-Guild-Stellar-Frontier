// Expedition Guild: 星界當量, the damage numbers after the moon
//
// Up to Ch6 a hit of 125 reads "125". A player who has landed on the moon
// (eg.system.astral_units, server_scripts/eg_astral_units.js) reads it a thousand
// times larger, with a star: "125,000 ✦" (Project Maintainer, 2026-12-29). Damage,
// health and damage caps stay as they are.
//
// Each client formats its own numbers when they pop up, so two players side by side
// can read different units.
//
// Sources: dummmmmmy-1.20-2.0.12-forge.jar, DamageNumberParticle: a hit on a mob is
// written with Dummmmmmy.DF2 ("#.#"). DF1 is only for a critical hit on a target
// dummy, and writes the "1.5x" as well, so it is left alone: that one number stays in
// the old unit. TargetDummyEntity#showDpsMessageTo (server side) uses DF2 too, so the
// dummy's DPS line follows in single player but not on a dedicated server.
// DecimalFormat: java.text, Java 17. Seen in game 2026-12-29, single player on the
// local server: Earth, moon, back on Earth, and without the stage.

const AU_CLIENT_STAGE = 'eg.system.astral_units'
const AU_CHECK_EVERY = 20            // ticks
const AU_NUMBERS = Java.loadClass('net.mehvahdjukaar.dummmmmmy.Dummmmmmy').DF2
const AU_EARTH = AU_NUMBERS.toPattern()
let auClock = 0
let auAstral = false
let auOff = false

// Called once, when the player starts to read astral units. `format` is a
// java.text.DecimalFormat that still writes 125 as "125".
function auWriteAstral(format) {
  format.applyPattern('#,##0')
  format.setMultiplier(1000)          // after applyPattern, which sets it back to 1
  format.setPositiveSuffix(' ✦')
}

function auWriteEarth(format) {
  format.applyPattern(AU_EARTH)
  format.setMultiplier(1)
}

function auTick(player) {
  if (auClock++ % AU_CHECK_EVERY !== 0) return
  const astral = player.stages.has(AU_CLIENT_STAGE)
  if (astral === auAstral) return
  auAstral = astral
  auWriteEarth(AU_NUMBERS)
  if (astral) auWriteAstral(AU_NUMBERS)
  console.info('[eg_astral_units] 125 damage reads ' + AU_NUMBERS.format(125))
}

ClientEvents.tick(event => {
  if (auOff || !event.player) return
  try {
    auTick(event.player)
  } catch (e) {
    auOff = true
    console.error('[eg_astral_units] off: ' + e)
  }
})
