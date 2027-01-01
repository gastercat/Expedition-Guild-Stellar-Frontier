// Expedition Guild: where the Harbinger kneels: the circle of stones on the moon, and the way to it
//
// docs/design/12_EGSF_Chapter_Content.md §3 "先驅者與終章". Once the outpost is grade C and somebody is on the moon, places
// round it are measured as for the outpost (moHeight, eg_moon_outpost.js), HX_A_TICK a tick, and the flattest is taken. Then
// its ground is made level, and the stones are set; whole numbers from the middle, y 0 is the first layer of air.
//
// - Eight stones, HX_STONES, on a ring of HX_RING; on their tops are the lights of the shield (eg_harbinger.js).
// - Behind them, away from the outpost, an empty gate: it went one way, and not any more.
// - The steps of six people from the outpost to it: no wind in seven years. Laid bit by bit where somebody is near, because the
//   way is long and not loaded. One pair ends before the Harbinger.
// - Nobody takes the stones away: the chunks belong to the outpost's team (mgTeam, eg_moon_outpost_repair.js).
//
// Store, apart from the outpost's: egsfHarbinger { step: 'ground' | 'done', x, y, z, way: [x, z] from the outpost, laid,
// woken, won }.

const HX_STORE = 'egsfHarbinger'
const HX_FAR = [150, 175, 200, 230]
const HX_AROUND = 20
const HX_A_TICK = 1
const HX_WIDE = 24                      // measured round the middle
const HX_FLOOR = 19                     // level up to here, then a slope of HX_SLOPE
const HX_SLOPE = 9
const HX_RING = 16
const HX_STONES = [[16, 0], [11, 11], [0, 16], [-11, 11], [-16, 0], [-11, -11], [0, -16], [11, -11]]
const HX_TALL = 7
const HX_GATE = 23
const HX_STEP = 1.7                     // blocks between two steps
const HX_START = 50                     // from the middle of the outpost
const HX_A_BIT = 12                     // steps at once
const HX_TRACKS = [-2.6, -1.5, -0.5, 0.6, 1.6, 2.7]
const HX_SAND = ['ad_astra:moon_sand', 'ad_astra:moon_stone', 'ad_astra:moon_cobblestone']
let hxSearch = null
let hxSaid = {}

function hxGuard(label, run) {
  try { return run() } catch (e) {
    if (!hxSaid[label]) console.error(`[eg_harbinger_site] ${label}: ${e}`)
    hxSaid[label] = true
    return null
  }
}

function hxRead(server) {
  const text = String(server.persistentData.getString(HX_STORE))
  return text ? JSON.parse(text) : null
}

function hxWrite(server, site) { server.persistentData.putString(HX_STORE, JSON.stringify(site)) }

// A number of 0 to 1 that is always the same for the same place.
function hxChance(a, b) {
  const n = Math.sin(a * 127.1 + b * 311.7) * 43758.5453
  return n - Math.floor(n)
}

// ---- where
function hxStart(place) {
  const places = []
  HX_FAR.forEach(far => { for (let k = 0; k < HX_AROUND; k++) places.push([far, (k + far * 0.01) * 6.2831853 / HX_AROUND]) })
  hxSearch = { places: places, found: [], cx: place.cx * 16 + 48, cz: place.cz * 16 + 48 }
}

function hxMeasure(level, one) {
  const x = Math.round(hxSearch.cx + one[0] * Math.cos(one[1])), z = Math.round(hxSearch.cz + one[0] * Math.sin(one[1]))
  const all = []
  for (let a = -HX_WIDE; a <= HX_WIDE; a += 8) for (let b = -HX_WIDE; b <= HX_WIDE; b += 8) if (a * a + b * b <= HX_WIDE * HX_WIDE) all.push(moHeight(level, x + a, z + b))
  all.sort((a, b) => a - b)
  return { x: x, z: z, far: one[0], span: all[all.length - 1] - all[0], y: all[Math.floor(all.length / 2)], way: [Math.cos(one[1]), Math.sin(one[1])] }
}

function hxLook(server, level) {
  hxSearch.places.splice(0, HX_A_TICK).forEach(one => { hxSearch.found.push(hxMeasure(level, one)) })
  if (hxSearch.places.length > 0) return
  const best = hxSearch.found.sort((a, b) => a.span - b.span || a.far - b.far)[0]
  hxSearch = null
  hxWrite(server, { step: 'ground', x: best.x, y: best.y, z: best.z, way: best.way, laid: 0 })
  hxLoad(server, best, 'add')
  console.info(`[eg_harbinger_site] goes to ${best.x} ${best.y} ${best.z}, uneven by ${best.span}`)
}

function hxLoad(server, site, how) {
  server.runCommandSilent(`execute in ${MO_MOON} run forceload ${how} ${site.x - 40} ${site.z - 40} ${site.x + 40} ${site.z + 40}`)
}

function hxReady(level, site) {
  for (let x = -32; x <= 32; x += 16) for (let z = -32; z <= 32; z += 16) if (!level.hasChunk((site.x + x) >> 4, (site.z + z) >> 4)) return false
  return true
}

// ---- building
function hxState(level, text) { return MG_PARSER.parseForBlock(level.registryAccess().lookupOrThrow(MG_REGISTRIES.BLOCK), text, false).blockState() }

function hxColumn(level, x, z, want, sand, stone) {
  const top = level.getHeight(MO_MAP.WORLD_SURFACE, x, z)
  for (let y = top - 1; y >= want; y--) level.setBlock(new MO_POS(x, y, z), MO_AIR, 2)
  for (let y = Math.min(top, want - 1); y < want; y++) level.setBlock(new MO_POS(x, y, z), y === want - 1 ? sand : stone, 2)
}

function hxGround(level, site) {
  const sand = hxState(level, 'ad_astra:moon_sand'), stone = hxState(level, 'ad_astra:moon_stone')
  const wide = HX_FLOOR + HX_SLOPE
  for (let a = -wide; a <= wide; a++) for (let b = -wide; b <= wide; b++) hxPlain(level, site, a, b, sand, stone)
}

function hxPlain(level, site, a, b, sand, stone) {
  const far = Math.sqrt(a * a + b * b)
  if (far > HX_FLOOR + HX_SLOPE) return
  const own = level.getHeight(MO_MAP.WORLD_SURFACE, site.x + a, site.z + b)
  const k = Math.max(0, (far - HX_FLOOR) / HX_SLOPE)
  hxColumn(level, site.x + a, site.z + b, Math.round(site.y + (own - site.y) * k), sand, stone)
}

function hxPut(level, site, at, text) { level.setBlock(new MO_POS(site.x + at[0], site.y + at[1], site.z + at[2]), hxState(level, text), 2) }

// The floor: a ring of stones between the eight, and a star to the middle, half under the dust.
function hxPaving(level, site) {
  for (let a = -18; a <= 18; a++) for (let b = -18; b <= 18; b++) {
    let far = Math.sqrt(a * a + b * b)
    let ray = Math.min(Math.abs(a), Math.abs(b), Math.abs(Math.abs(a) - Math.abs(b)))
    let text = Math.abs(far - HX_RING) < 0.8 || Math.abs(far - 5) < 0.6 ? 'ad_astra:chiseled_moon_stone_bricks' : Math.abs(far - HX_RING) < 1.7 || far < 4.4 ? 'ad_astra:moon_stone_bricks' : far < HX_RING && ray < 1 ? 'ad_astra:polished_moon_stone' : ''
    if (text && hxChance(a + site.x, b + site.z) < 0.78) hxPut(level, site, [a, -1, b], hxChance(a, b) < 0.2 && text !== 'ad_astra:chiseled_moon_stone_bricks' ? 'ad_astra:cracked_moon_stone_bricks' : text)
  }
}

function hxStones(level, site) {
  HX_STONES.forEach((spot, i) => {
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
      hxPut(level, site, [spot[0] + a, 0, spot[1] + b], 'ad_astra:chiseled_moon_stone_bricks')
      if (Math.abs(a) + Math.abs(b) < 2) hxPut(level, site, [spot[0] + a, 1, spot[1] + b], 'ad_astra:moon_stone_bricks')
      if (Math.abs(a) + Math.abs(b) < 2) hxPut(level, site, [spot[0] + a, HX_TALL - 1, spot[1] + b], 'ad_astra:moon_stone_bricks')
    }
    for (let y = 1; y < HX_TALL; y++) hxPut(level, site, [spot[0], y, spot[1]], y === 3 || y === HX_TALL - 2 ? 'minecraft:polished_blackstone_bricks' : 'ad_astra:moon_pillar[axis=y]')
    hxPut(level, site, [spot[0], HX_TALL, spot[1]], i % 2 ? 'minecraft:gilded_blackstone' : 'minecraft:crying_obsidian')
  })
}

// Upright, across the way from the outpost.
function hxGate(level, site) {
  const along = Math.abs(site.way[0]) > Math.abs(site.way[1])
  const sign = (along ? site.way[0] : site.way[1]) < 0 ? -1 : 1
  for (let a = -5; a <= 5; a++) for (let y = 0; y <= 10; y++) {
    let far = Math.sqrt(a * a + (y - 5) * (y - 5))
    let at = along ? [sign * HX_GATE, y, a] : [a, y, sign * HX_GATE]
    if (far >= 4.4 && far < 5.5 && hxChance(a + 3, y) < 0.93) hxPut(level, site, at, (a + y) % 4 === 0 ? 'minecraft:gilded_blackstone' : 'minecraft:polished_blackstone_bricks')
  }
  for (let a = -6; a <= 6; a++) for (let b = -1; b <= 1; b++) hxPut(level, site, along ? [sign * HX_GATE + b, -1, a] : [a, -1, sign * HX_GATE + b], 'minecraft:polished_blackstone')
}

function hxBuild(server, level, site) {
  if (!hxReady(level, site)) return hxLoad(server, site, 'add')
  hxGround(level, site)
  hxPaving(level, site)
  hxStones(level, site)
  hxGate(level, site)
  hxOwn(server, level, site)
  site.step = 'done'
  hxWrite(server, site)
  hxLoad(server, site, 'remove')
  console.info(`[eg_harbinger_site] stands at ${site.x} ${site.y} ${site.z}`)
}

function hxOwn(server, level, site) {
  const data = MG_CHUNKS.api().getManager().getOrCreateData(mgTeam(server))
  const results = {}
  for (let x = -2; x <= 2; x++) for (let z = -2; z <= 2; z++) mgClaim(server, data, new MG_CHUNK(level.dimensionKey, (site.x >> 4) + x, (site.z >> 4) + z), results)
  console.info(`[eg_harbinger_site] chunks ${JSON.stringify(results)}`)
}

// ---- the steps
function hxLong(site, place) {
  const dx = site.x - place.cx * 16 - 48, dz = site.z - place.cz * 16 - 48
  return Math.floor((Math.sqrt(dx * dx + dz * dz) - HX_START - 3) / HX_STEP)
}

// All but one go round the middle and on to the gate; one ends before it.
function hxTrack(site, i, track, left) {
  const side = [-site.way[1], site.way[0]]
  const back = left * HX_STEP + 3
  const wave = Math.sin(i * 0.11) * 1.4
  const out = HX_TRACKS[track] + wave + (track === 2 ? 0 : Math.sign(HX_TRACKS[track] || 1) * Math.max(0, 9 - back) * 0.5)
  return [site.x + 0.5 - site.way[0] * back + side[0] * out, site.z + 0.5 - site.way[1] * back + side[1] * out]
}

function hxFoot(level, x, z, name, facing) {
  const y = level.getHeight(MO_MAP.WORLD_SURFACE, x, z)
  const under = String(level.getBlock(new MO_POS(x, y - 1, z)).id)
  if (HX_SAND.indexOf(under) < 0 && under.indexOf('moon_stone') < 0) return
  const spot = level.getBlock(new MO_POS(x, y, z))
  if (String(spot.id) === 'minecraft:air') spot.set('egsf:old_footprints_' + name, { facing: facing })
}

function hxLay(server, level, site, place) {
  const long = hxLong(site, place)
  if (site.laid >= long) return
  const near = hxTrack(site, site.laid, 2, long - site.laid), far = hxTrack(site, site.laid + HX_A_BIT, 2, Math.max(0, long - site.laid - HX_A_BIT))
  if (![near, far].every(p => level.hasChunk(Math.floor(p[0]) >> 4, Math.floor(p[1]) >> 4))) return
  const facing = Math.abs(site.way[0]) > Math.abs(site.way[1]) ? site.way[0] > 0 ? 'east' : 'west' : site.way[1] > 0 ? 'south' : 'north'
  for (let i = site.laid; i < Math.min(long, site.laid + HX_A_BIT); i++) hxRow(level, site, i, long, facing)
  site.laid = Math.min(long, site.laid + HX_A_BIT)
  hxWrite(server, site)
}

function hxRow(level, site, i, long, facing) {
  HX_TRACKS.forEach((off, track) => {
    if ((i + track) % 2 || hxChance(i, track) < 0.1) return
    const p = hxTrack(site, i, track, long - i)
    hxFoot(level, Math.floor(p[0]), Math.floor(p[1]), i % 4 < 2 ? 'a' : 'b', facing)
  })
}

// ---- once a second
function hxEvery(server) {
  const level = server.getLevel(MO_MOON)
  const place = level ? moRead(server) : null
  if (!mtHas(place, 'c')) return
  const site = hxRead(server)
  if (!site) return !hxSearch && level.getPlayers().length > 0 ? hxStart(place) : null
  if (site.step === 'ground') return hxBuild(server, level, site)
  hxLay(server, level, site, place)
}

ServerEvents.tick(event => {
  const server = event.server
  if (hxSearch) return hxGuard('search', () => hxLook(server, server.getLevel(MO_MOON)))
  if (server.getTickCount() % 20 === 3) hxGuard('site', () => hxEvery(server))
})
