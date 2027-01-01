// Expedition Guild: repairing the outpost on the moon, its air, and who may touch it
//
// docs/design/12_EGSF_Chapter_Content.md §3 "前哨站". Where it stands: eg_moon_outpost.js.
// What it looks like: kubejs/data/egsf/outpost/grade_<grade>.json (scripts/build_moon_outpost.py),
// with the ruin, grade E and the cells that have air, each as [number, how often, ...] over
// 96 x 32 x 96 places, x first, then z, then y. grade_p.json has only what changes from grade
// E on, grade_c.json (the sphere) and grade_l.json (its light) what changes after that, under the same names: what was there as ruin, what comes as e, and the air where rubble lay.
//
// - The outpost belongs to a server team of FTB Teams: everybody may open doors, use machines
//   and chests, nobody may break or place. Server teams have no limit of claims.
// - A repair looks at every place. What is the ruin's own, or nothing, or the ground, becomes
//   what the grade has there. What a player put there stays, unless something has to stand in
//   that place: then it drops.
// - Air and warmth first, or lanterns, crops and water would not last (Ad Astra removes what
//   is in the tag destroyed_in_space and freezes water).
//
// Sources: OxygenApi, TemperatureApi (ad_astra 1.15.20, javap), TeamManager#createServerTeam,
// ChunkTeamData#claim, FTBChunksProperties (ftb-teams 2001.3.2, ftb-chunks 2001.3.7, javap),
// BlockStateParser (Minecraft 1.20.1), first use.

const MG_DATA = 'kubejs/data/egsf/outpost/grade_'
const MG_A_TICK = 260
const MG_WARM = 20
const MG_OXYGEN = Java.loadClass('earth.terrarium.adastra.api.systems.OxygenApi').API
const MG_HEAT = Java.loadClass('earth.terrarium.adastra.api.systems.TemperatureApi').API
// By their signatures: there is one of each for a single place as well.
const MG_MANY = {
  set: 'setOxygen(net.minecraft.world.level.Level,java.util.Collection,boolean)', remove: 'removeOxygen(net.minecraft.world.level.Level,java.util.Collection)',
  heat: 'setTemperature(net.minecraft.world.level.Level,java.util.Collection,short)', cool: 'removeTemperature(net.minecraft.world.level.Level,java.util.Collection)'
}
const MG_PARSER = Java.loadClass('net.minecraft.commands.arguments.blocks.BlockStateParser')
const MG_REGISTRIES = Java.loadClass('net.minecraft.core.registries.Registries')
const MG_LIST = Java.loadClass('java.util.ArrayList')
const MG_CHUNKS = Java.loadClass('dev.ftb.mods.ftbchunks.api.FTBChunksAPI')
const MG_RULES = Java.loadClass('dev.ftb.mods.ftbchunks.api.FTBChunksProperties')
const MG_MODES = Java.loadClass('dev.ftb.mods.ftbteams.api.property.PrivacyMode')
const MG_COLOUR = Java.loadClass('dev.ftb.mods.ftblibrary.icon.Color4I')
const MG_CHUNK = Java.loadClass('dev.ftb.mods.ftblibrary.math.ChunkDimPos')
const MG_TEAM = 'egsf_moon_outpost'
const MG_GROUND = ['ad_astra:moon_sand', 'ad_astra:moon_stone']
const mgPlans = {}
let mgJob = null

// ---- the plan
function mgUnroll(runs, each) {
  let at = 0
  for (let i = 0; i < runs.length; i += 2) {
    if (runs[i] >= 0) for (let k = 0; k < runs[i + 1]; k++) each(at + k, runs[i])
    at += runs[i + 1]
  }
}

function mgRead(level, grade) {
  if (mgPlans[grade]) return mgPlans[grade]
  const file = JsonIO.read(MG_DATA + grade + '.json')
  const lookup = level.registryAccess().lookupOrThrow(MG_REGISTRIES.BLOCK)
  const states = file.states.map(text => MG_PARSER.parseForBlock(lookup, String(text), false).blockState())
  const cells = {}
  mgUnroll(file.ruin, (at, n) => { cells[at] = [n, -1] })
  mgUnroll(file.e, (at, n) => { if (cells[at]) cells[at][1] = n; else cells[at] = [-1, n] })
  const air = []
  mgUnroll(file.air, at => { air.push(at) })
  mgPlans[grade] = { states: states, flag: String(file.flag), cells: Object.keys(cells).map(at => [Number(at), cells[at][0], cells[at][1]]).sort((a, b) => a[0] - b[0]), air: air }
  return mgPlans[grade]
}

function mgSpot(place, at) {
  return new MO_POS(place.cx * 16 + at % 96, place.y - MO_DEEP + Math.floor(at / 9216), place.cz * 16 + Math.floor(at / 96) % 96)
}

// ---- air
function mgAir(level, place, on) {
  const cells = new MG_LIST()
  mgRead(level, 'e').air.forEach(at => { cells.add(mgSpot(place, at)) })
  if (place.next === 'p' || mtHas(place, 'p')) mgRead(level, 'p').air.forEach(at => { cells.add(mgSpot(place, at)) })
  if (place.next === 'c' || place.sphere) mgRead(level, 'c').air.forEach(at => { cells.add(mgSpot(place, at)) })
  if (on) {
    MG_OXYGEN[MG_MANY.set](level, cells, true)
    MG_HEAT[MG_MANY.heat](level, cells, MG_WARM)
  } else {
    MG_OXYGEN[MG_MANY.remove](level, cells)
    MG_HEAT[MG_MANY.cool](level, cells)
  }
  return cells.size()
}

// ---- whose it is
function mgTeam(server) {
  const manager = FTBTeamsAPI.api().getManager()
  let team = null
  manager.getTeams().forEach(one => { if (one.isServerTeam() && String(one.getExtraData().getString('egsf')) === MG_TEAM) team = one })
  if (team) return team
  team = manager.createServerTeam(server.createCommandSourceStack(), MG_TEAM, '遠征公會的月球前哨站', MG_COLOUR.rgb(0x5CE1E6))
  team.getExtraData().putString('egsf', MG_TEAM)
  team.markDirty()
  return team
}

function mgProtect(server, level, place) {
  const team = mgTeam(server)
  team.setProperty(MG_RULES.BLOCK_EDIT_MODE, MG_MODES.PRIVATE)
  team.setProperty(MG_RULES.BLOCK_INTERACT_MODE, MG_MODES.PUBLIC)
  team.setProperty(MG_RULES.ENTITY_INTERACT_MODE, MG_MODES.PUBLIC)
  team.setProperty(MG_RULES.NONLIVING_ENTITY_ATTACK_MODE, MG_MODES.PRIVATE)
  team.setProperty(MG_RULES.ALLOW_EXPLOSIONS, false)
  team.setProperty(MG_RULES.ALLOW_MOB_GRIEFING, false)
  const data = MG_CHUNKS.api().getManager().getOrCreateData(team)
  const results = {}
  for (let x = 0; x < 6; x++) for (let z = 0; z < 6; z++) mgClaim(server, data, new MG_CHUNK(level.dimensionKey, place.cx + x, place.cz + z), results)
  return results
}

function mgClaim(server, data, spot, results) {
  const result = data.claim(server.createCommandSourceStack(), spot, false)
  const word = result.isSuccess() ? 'ok' : String(result.getResultId())
  results[word] = (results[word] || 0) + 1
}

// ---- building
function mgStart(server, level, place, grade) {
  mgJob = { place: place, grade: grade, plan: mgRead(level, grade), at: 0, set: 0, kept: 0, dropped: 0 }
  moLoad(server, place, 'add')
}

function mgCell(server, level, job, cell) {
  const pos = mgSpot(job.place, cell[0])
  const now = level.getBlockState(pos)
  const want = cell[2] < 0 ? null : job.plan.states[cell[2]]
  if (want ? now.getBlock() === want.getBlock() : now.isAir()) return
  const own = now.isAir() || cell[1] >= 0 && now.getBlock() === job.plan.states[cell[1]].getBlock() || MG_GROUND.indexOf(String(now.getBlock().getId())) >= 0
  if (!own && (!want || want.isAir())) { job.kept++; return }
  if (!own) { level.destroyBlock(pos, true); job.dropped++ }
  if (!want) level.setBlock(pos, MO_AIR, 18)
  else if (String(want.getBlock().getId()).indexOf('_wall_banner') > 0) mgFlag(server, pos, want, job.plan.flag)
  else level.setBlock(pos, want, 18)
  job.set++
}

function mgFlag(server, pos, want, flag) {
  const facing = want.getValue(Java.loadClass('net.minecraft.world.level.block.state.properties.BlockStateProperties').HORIZONTAL_FACING)
  server.runCommandSilent(`execute in ${MO_MOON} run setblock ${pos.getX()} ${pos.getY()} ${pos.getZ()} ${want.getBlock().getId()}[facing=${facing}]${flag}`)
}

function mgWork(server) {
  const level = server.getLevel(MO_MOON)
  const job = mgJob
  if (!moReady(level, job.place)) return
  const upto = Math.min(job.plan.cells.length, job.at + MG_A_TICK)
  for (let i = job.at; i < upto; i++) mgCell(server, level, job, job.plan.cells[i])
  job.at = upto
  if (upto < job.plan.cells.length) return
  mgJob = null
  moLoad(server, job.place, 'remove')
  mtStands(server, level, job.grade)                       // eg_moon_outpost_terminal.js
  console.info(`[eg_moon_outpost_repair] grade ${job.grade} stands: ${job.set} blocks set, ${job.dropped} of the players' dropped, ${job.kept} left alone`)
}

ServerEvents.tick(event => { if (mgJob) moGuard('repair', () => mgWork(event.server)) })
