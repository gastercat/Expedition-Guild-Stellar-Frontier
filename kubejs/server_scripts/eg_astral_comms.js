// Expedition Guild: 星音 on the radio
//
// docs/design/12_EGSF_Chapter_Content.md §3 "星音的通訊". Whoever is off the Earth hears 星音
// in a small window that slides in from the right (client_scripts/eg_astral_comms.js), and
// everybody has the words in the chat as well, to read again.
//
// The picture is as good as the outpost: AS_NOISE on the first day, AS_WEAK from grade E on,
// AS_CLEAR once the alarm tower stands (grade D). What only listens is the antenna on the
// Earth that is turned to the signal; this is the ordinary radio of the suits.
//
// Faces are those of the figure: '', 'smile', 'heard' (eg_guild_figures.js).

const AS_NOISE = 0
const AS_WEAK = 1
const AS_CLEAR = 3

function asSignal(server) {
  const place = moRead(server)              // eg_moon_outpost.js
  if (!place || !place.grade || place.grade === 'building') return AS_NOISE
  return place.grade === 'd' ? AS_CLEAR : AS_WEAK
}

function asSay(player, face, words) {
  player.tell(`§b[星界局] 星音：「${words}」`)
  if (String(player.level.dimension) !== 'minecraft:overworld') player.sendData('egsf_comms', { face: face, words: words, signal: asSignal(player.getServer()) })
}

function asSayAll(server, face, words) { server.getPlayers().forEach(player => { asSay(player, face, words) }) }
