// Expedition Guild: the outpost of the first expedition, put on the moon
//
// docs/design/12_EGSF_Chapter_Content.md §3 "前哨站". One for the whole server, built when the
// first player sets foot on the moon, near to where that is: a rocket lands at the place it
// left from, so a fixed spot could be thousands of blocks away. Not a structure of world
// generation, because those come in numbers and at places nobody chose.
//
// - MO_SITES places in rings round the player, whole chunks (the guild will claim it by the
//   chunk), are measured with the generator's own height function, a few a tick, without
//   generating anything. The flattest wins; of equals the nearest.
// - Then its chunks are loaded, the ground under the footprint is made level, and
//   data/egsf/structures/moon_outpost_ruin.nbt (scripts/build_moon_outpost.py) is placed.
// - The store says how far it got: { step: 'ground', cx, cz, y } or { step: 'done', ... }. A
//   server that stopped in between goes on from there. Never a second one.
// - Whoever comes to the moon is told the way; near it they get the tag MO_FOUND, which
//   completes the quest (gamestage tasks read tags).
//
// The crate in the store (egsf:return_fuel_crate) holds the fuel for the way home. Everybody
// may take a pack, and another when they have none: nobody is to be stranded. It only works
// on the moon, so it is no fuel for other flights.
//
// Sources: ChunkGenerator#getBaseHeight and ServerChunkCache#randomState (Minecraft 1.20.1),
// probed 2026-12-29: 60 places in 1.2 s. place template, forceload: vanilla commands. The
// store: eg_guild_npc.js. The rocket's tank: eg_rocket_fuel.js, whose RF_* this uses.

const MO_STORE = 'egsfMoonOutpost'
const MO_MOON = 'ad_astra:moon'
const MO_FOUND = 'eg.found.outpost'
const MO_TAKEN = 'eg.found.return_fuel'
const MO_CRATE = 'egsf:return_fuel_crate'
const MO_PACK = 'egsf:return_fuel_pack'
const MO_FUEL = 'egsf:aerozine'
const MO_TANK = 3000
const MO_RINGS = [8, 11, 14, 17, 20]    // chunks from the player to the middle of the place
const MO_AROUND = 12
const MO_A_TICK = 2
const MO_DEEP = 8                       // the floor of the hall in the file: build_moon_outpost.py
const MO_NEAR = 55
const MO_POS = Java.loadClass('net.minecraft.core.BlockPos')
const MO_MAP = Java.loadClass('net.minecraft.world.level.levelgen.Heightmap$Types')
const MO_WAYS = ['南', '西南', '西', '西北', '北', '東北', '東', '東南']
const MO_AIR = Java.loadClass('net.minecraft.world.level.block.Blocks').AIR.defaultBlockState()
let moSearch = null                     // { sites: [[cx, cz, ring]], found: [] }
const moTold = {}                       // player uuid -> told on this visit
let moLogged = {}

function moGuard(label, action) {
  try {
    return action()
  } catch (e) {
    if (!moLogged[label]) console.error(`[eg_moon_outpost] ${label}: ${e}`)
    moLogged[label] = true
    return null
  }
}

function moRead(server) {
  const text = String(server.persistentData.getString(MO_STORE))
  return text ? JSON.parse(text) : null
}

function moWrite(server, place) { server.persistentData.putString(MO_STORE, JSON.stringify(place)) }

// ---- where
function moHeight(level, x, z) {
  const source = level.getChunkSource()
  return source.getGenerator().getBaseHeight(x, z, MO_MAP.WORLD_SURFACE_WG, level, source.randomState())
}

function moSite(player, ring, angle) {
  return [Math.floor(player.getX() / 16 + ring * Math.cos(angle)) - 3, Math.floor(player.getZ() / 16 + ring * Math.sin(angle)) - 3, ring]
}

function moStart(player) {
  const sites = []
  MO_RINGS.forEach(ring => { for (let k = 0; k < MO_AROUND; k++) sites.push(moSite(player, ring, (k + ring * 0.3) * 6.2831853 / MO_AROUND)) })
  moSearch = { sites: sites, found: [] }
}

function moMeasure(level, site) {
  const all = []
  for (let x = 0; x <= 96; x += 24) for (let z = 0; z <= 96; z += 24) all.push(moHeight(level, site[0] * 16 + x, site[1] * 16 + z))
  all.sort((a, b) => a - b)
  return { cx: site[0], cz: site[1], ring: site[2], span: all[24] - all[0], y: all[12] }
}

function moLook(server, level) {
  moSearch.sites.splice(0, MO_A_TICK).forEach(site => moSearch.found.push(moMeasure(level, site)))
  if (moSearch.sites.length > 0) return
  const best = moSearch.found.sort((a, b) => a.span - b.span || a.ring - b.ring)[0]
  moSearch = null
  moWrite(server, { step: 'ground', cx: best.cx, cz: best.cz, y: best.y })
  moLoad(server, best, 'add')
  console.info(`[eg_moon_outpost] goes to chunk ${best.cx} ${best.cz}, y ${best.y}, uneven by ${best.span}`)
}

function moLoad(server, place, how) {
  server.runCommandSilent(`execute in ${MO_MOON} run forceload ${how} ${place.cx * 16} ${place.cz * 16} ${place.cx * 16 + 95} ${place.cz * 16 + 95}`)
}

// ---- building it
// The floor of the outpost, from its middle; as hall, corridor, room, gatehouse and plaza in the generator.
function moFloor(x, z) {
  const far = Math.max(Math.abs(x), Math.abs(z))
  const near = Math.min(Math.abs(x), Math.abs(z))
  if (Math.max(far, (far + near) * 0.70711) < 15.5) return true
  if (far < 22) return near <= 5
  if (far <= 42 && near <= 14) return true
  return z > 38 && Math.abs(x) < 17
}

function moLevelGround(level, place) {
  const x0 = place.cx * 16
  const z0 = place.cz * 16
  const sand = Block.getBlock('ad_astra:moon_sand').defaultBlockState()
  const stone = Block.getBlock('ad_astra:moon_stone').defaultBlockState()
  const air = Block.getBlock('minecraft:air').defaultBlockState()
  for (let x = 0; x < 96; x++) for (let z = 0; z < 96; z++) if (moFloor(x - 48, z - 48)) moColumn(level, x0 + x, z0 + z, place.y, sand, stone, air)
}

function moColumn(level, x, z, y, sand, stone, air) {
  const top = level.getHeight(MO_MAP.WORLD_SURFACE, x, z)
  for (let i = top - 1; i >= y; i--) level.setBlock(new MO_POS(x, i, z), air, 2)
  for (let i = Math.min(top, y - 1); i < y; i++) level.setBlock(new MO_POS(x, i, z), i === y - 1 ? sand : stone, 2)
}

function moReady(level, place) {
  for (let x = 0; x < 6; x++) for (let z = 0; z < 6; z++) if (!level.hasChunk(place.cx + x, place.cz + z)) return false
  return true
}

function moBuild(server, level, place) {
  if (!moReady(level, place)) return moLoad(server, place, 'add')
  moLevelGround(level, place)
  const placed = server.runCommandSilent(`execute in ${MO_MOON} run place template egsf:moon_outpost_ruin ${place.cx * 16} ${place.y - MO_DEEP} ${place.cz * 16}`)
  if (!placed) return console.error('[eg_moon_outpost] the template was not placed')
  place.step = 'done'
  moWrite(server, place)
  mgProtect(server, level, place)                // eg_moon_outpost_repair.js: from the first day nobody takes it apart
  moLoad(server, place, 'remove')
  console.info(`[eg_moon_outpost] stands at ${place.cx * 16 + 48} ${place.y} ${place.cz * 16 + 48}`)
}

// ---- the players on the moon
function moTell(player, place) {
  if (hrTell(player, place)) return                     // eg_harbinger_story.js
  const dx = place.cx * 16 + 48 - player.getX()
  const dz = place.cz * 16 + 48 - player.getZ()
  const far = Math.sqrt(dx * dx + dz * dz)
  if (far < MO_NEAR) {
    if (!player.getTags().contains(MO_FOUND)) {
      player.addTag(MO_FOUND)
      asSay(player, 'heard', '……你站著的地方，跟紙帶上的一樣。訊號就是從這裡出來的。')   // eg_astral_comms.js
    }
    return
  }
  const id = String(player.getStringUuid())
  if (moTold[id] || far < MO_NEAR * 2) return
  moTold[id] = true
  const way = MO_WAYS[(Math.round(Math.atan2(-dx, dz) / 0.7853982) + 8) % 8]
  asSay(player, '', `聽得很清楚。訊號在你的${way}邊，大概 ${Math.round(far / 10) * 10} 格。座標 X ${place.cx * 16 + 48}、Z ${place.cz * 16 + 48}，我唸兩次。……還是抄下來比較好。`)
}

function moTick(server) {
  const level = server.getLevel(MO_MOON)
  if (!level) return
  if (moSearch) return moLook(server, level)
  if (server.getTickCount() % 20 !== 0) return
  const here = server.getPlayers().filter(player => String(player.level.dimension) === MO_MOON)
  const place = moRead(server)
  if (!place) return here.length > 0 ? moStart(here[0]) : null
  if (place.step === 'ground') return moBuild(server, level, place)
  server.getPlayers().forEach(player => { if (String(player.level.dimension) !== MO_MOON) delete moTold[String(player.getStringUuid())] })
  here.forEach(player => moTell(player, place))
}

ServerEvents.tick(event => { moGuard('tick', () => moTick(event.server)) })

// ---- the fuel for the way home
function moHasPack(player) {
  const bag = player.getInventory()
  for (let i = 0; i < bag.getContainerSize(); i++) if (String(bag.getItem(i).id) === MO_PACK) return true
  return false
}

function moOpen(player) {
  if (oySpare(player)) return                // eg_orrery.js
  if (moHasPack(player)) return player.setStatusMessage(Text.gray('你已經有一組了。封條別急著撕。'))
  const first = !player.getTags().contains(MO_TAKEN)
  player.addTag(MO_TAKEN)
  player.give(MO_PACK)
  if (first) player.tell('§7箱子裡排得很整齊，每一組的封條都是完整的。封條上的日期，是七年前。')
}

BlockEvents.rightClicked(MO_CRATE, event => {
  if (event.hand !== 'MAIN_HAND') return
  moGuard('crate', () => moOpen(event.player))
  event.cancel()
})

function moFill(player, rocket) {
  if (String(player.level.dimension) !== MO_MOON) return player.setStatusMessage(Text.gold('這是給月球回程用的，留著。'))
  if (Number(rocket.fluid().getFluidAmount()) > 0) return player.setStatusMessage(Text.gold('油箱裡還有東西，兩種燃料不能混。先把它抽乾淨。'))
  rocket.fluidContainer().internalInsert(RF_HOLDER.ofMillibuckets(RF_FLUIDS.get(new RF_ID(MO_FUEL)), MO_TANK), false)
  if (!player.isCreative()) player.getMainHandItem().shrink(1)
  player.tell('§b[工程部] 滿了。這種燃料兩邊一碰就著，不用另外帶液氧。……放了這麼多年，壓力一格都沒掉。做的人很仔細。')
}

ItemEvents.entityInteracted(MO_PACK, event => {
  if (event.hand !== 'MAIN_HAND' || !(event.target instanceof RF_ROCKET)) return
  moGuard('fill', () => moFill(event.player, event.target))
  event.cancel()
})
