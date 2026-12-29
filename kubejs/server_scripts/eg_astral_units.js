// Expedition Guild: 星界當量, who reads damage in it
//
// The first landing on the moon gives eg.system.astral_units and nothing takes it
// back: from then on this player's damage numbers are in the astral unit, on Earth
// too (docs/design/12_EGSF_Chapter_Content.md §3 "大數字"). Only the display changes,
// in client_scripts/eg_astral_units.js; GameStages sends the stage to the client.
//
// Sources: PlayerEvents.tick, player.age: eg_gear_durability_warning.js.
// player.stages.has / add: eg_clockwork_core.js. ad_astra:moon:
// data/ad_astra/dimension/moon.json in the jar.

const AU_STAGE = 'eg.system.astral_units'
const AU_MOON = 'ad_astra:moon'
const AU_CHECK_TICKS = 20

function auLanding(player) {
  if (player.age % AU_CHECK_TICKS !== 0) return
  if (String(player.level.dimension) !== AU_MOON || player.stages.has(AU_STAGE)) return
  player.stages.add(AU_STAGE)
  console.info('[eg_astral_units] ' + player.getStringUuid() + ' now reads damage in the astral unit')
}

PlayerEvents.tick(event => {
  try {
    auLanding(event.player)
  } catch (e) {
    console.error('[eg_astral_units] ' + e)
  }
})
