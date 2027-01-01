// Expedition Guild: no signal on the moon until the outpost there is grade C
//
// docs/design/12_EGSF_Chapter_Content.md §3: on the first day on the moon the way home by
// waystone, Recall or Warp Whistle is gone, and only a rocket goes. Grade C gives it back. The
// events are in startup_scripts/eg_dimension_gates.js; this says who is held.
//
// A rocket is not seen any more when its pilot travels: Ad Astra takes it away first, and puts the
// pilot at the place of landing, high in the sky, before the worlds change (ModUtils#land). So
// somebody above SG_HIGH comes by rocket. To and from an orbit there is no other way at all.
// Players in creative and spectators are never held.
//
// Sources: EntityTravelToDimensionEvent as in eg_dimension_gates.js; ServerboundLandPacket lands at
// atmosphereLeave, 600 (ad_astra 1.15.20, javap); Waystones 14.1.20 (javap).

const SG_HIGH = 500
const SG_REST = 5000
const sgTold = {}

function sgOpen(server) { return mtHas(moRead(server), 'c') }

function sgHolds(player, to) {
  const from = String(player.level.dimension)
  if (from === to || from !== MO_MOON && to !== MO_MOON) return false
  if (from.indexOf('_orbit') > 0 || to.indexOf('_orbit') > 0 || player.getY() > SG_HIGH) return false
  if (player.isCreative() || player.isSpectator() || sgOpen(player.getServer())) return false
  sgTell(player, from === MO_MOON)
  return true
}

function sgTell(player, here) {
  const id = String(player.getStringUuid())
  const now = Date.now()
  if (sgTold[id] && now - sgTold[id] < SG_REST) return
  sgTold[id] = now
  if (here) asSay(player, '', '傳送？……訊號只進得來，出不去。現在能帶你們回家的，只有火箭。')
  else player.tell('§e[公會] 月球那邊收不到傳送的訊號。要過去，只能搭火箭。')
}

global.EG_MOON_HOLDS = function (player, to) { return sgHolds(player, String(to)) }
