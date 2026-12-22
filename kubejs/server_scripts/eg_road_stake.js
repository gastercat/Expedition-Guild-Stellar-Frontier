// Expedition Guild: 工程部測路樁, lays a road that follows the ground
//
// Schematics cannot make roads, because every world has different terrain
// (Project Maintainer, 2026-12-22). With egsf:road_stake in the main hand:
//   right-click ground          add a stake (start, corners, end)
//   sneak + right-click ground  build, asked twice
//   right-click air             width 3 -> 5 -> 7
//   sneak + right-click air     remove the last stake
// The off hand holds the paving block; the road is paid from the inventory.
//
// Rules:
// - Only natural ground and plants are replaced (tags egsf:road/ground and
//   egsf:road/plants, unplaced leaves). Any other block, a tree trunk
//   included, leaves its column alone. Nothing dug out is given back.
// - FTB Chunks decides about every chunk, as if the player broke the block.
// - The road ends before water, unloaded chunks and slopes it cannot smooth.
// - There is no undo: undo with a refund is how such tools duplicate items.
//
// How: corners are rounded with a quadratic curve, sampled every half block.
// The ground under each sample is averaged, then limited to one block of
// climb per two blocks of road. Every column within half the width takes the
// height of its nearest sample; a column above a lower neighbour is a stair.
//
// Sources: ItemEvents/BlockEvents.rightClicked, the same-tick item guard and
// event.cancel() outside try: eg_guild_repair.js. Inventory slot 40 is the
// off hand: VERIFIED_FORMATS.md. FTBChunksAPI, ClaimedChunkManager
// #shouldPreventInteraction and Protection.EDIT_BLOCK: ftb-chunks-forge-2001.3.7
// (javap). Level, BlockState, ServerLevel#sendParticles: Mojang names. Tags go
// through BlockContainerJS#hasTag: BlockState#is(tag) is an ambiguous overload in
// this Rhino (server probe, 2026-12-22).

const RS_ITEM = 'egsf:road_stake'
const RS_WIDTHS = [3, 5, 7]
const RS_MAX_STAKES = 12
const RS_MAX_LENGTH = 96
const RS_STEP = 0.5                 // distance between samples
const RS_CORNER = 8                 // blocks before and after a corner that are rounded
const RS_CLIMB = 0.5                // blocks up per block of road
const RS_MAX_SHIFT = 4              // deepest cut or fill on the centre line
const RS_FILL = 3                   // support blocks under the surface
const RS_HEADROOM = 3
const RS_CONFIRM_TICKS = 100
const RS_PREVIEW_TICKS = 10

const RsPos = Java.loadClass('net.minecraft.core.BlockPos')
const RsBuiltIn = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
const RsLocation = Java.loadClass('net.minecraft.resources.ResourceLocation')
const RsBlocks = Java.loadClass('net.minecraft.world.level.block.Blocks')
const RsProperties = Java.loadClass('net.minecraft.world.level.block.state.properties.BlockStateProperties')
const RsDirection = Java.loadClass('net.minecraft.core.Direction')
const RsDust = Java.loadClass('net.minecraft.core.particles.DustParticleOptions')
const RsVector3f = Java.loadClass('org.joml.Vector3f')
const RsChunks = Java.loadClass('dev.ftb.mods.ftbchunks.api.FTBChunksAPI')
const RsProtection = Java.loadClass('dev.ftb.mods.ftbchunks.api.Protection')

const RS_BLUE = new RsDust(new RsVector3f(0.35, 0.6, 1.0), 1.2)
const RS_GOLD = new RsDust(new RsVector3f(1.0, 0.8, 0.2), 1.5)
const RS_RED = new RsDust(new RsVector3f(1.0, 0.2, 0.2), 1.5)

const rsJobs = {}                   // player uuid -> { dim, stakes, width, plan, planKey, planned, confirm }
const rsClickTick = {}

// ------------------------------------------------------------- reading the world

const RS_AIR = 0
const RS_NATURAL = 1
const RS_WET = 2
const RS_TREE = 3
const RS_OTHER = 4

// Which tag group a block belongs to, remembered per block id (a /reload clears it).
const rsGroups = {}

function rsGroup(level, state, x, y, z) {
  const id = String(state.getBlock().getId())
  if (rsGroups[id] === undefined) {
    let block = level.getBlock(x, y, z)
    rsGroups[id] = block.hasTag('egsf:road/ground') ? 'ground'
      : block.hasTag('egsf:road/plants') ? 'plant'
      : block.hasTag('minecraft:leaves') ? 'leaf'
      : block.hasTag('minecraft:logs') ? 'log' : 'none'
  }
  return rsGroups[id]
}

function rsKind(level, x, y, z) {
  const state = level.getBlockState(new RsPos(x, y, z))
  if (state.isAir()) return RS_AIR
  if (!state.getFluidState().isEmpty()) return RS_WET
  const group = rsGroup(level, state, x, y, z)
  if (group === 'ground') return RS_NATURAL
  if (group === 'plant') return RS_AIR
  if (group === 'log') return RS_TREE
  if (group === 'leaf') {
    return state.hasProperty(RsProperties.PERSISTENT) && state.getValue(RsProperties.PERSISTENT) ? RS_OTHER : RS_AIR
  }
  return state.canBeReplaced() ? RS_AIR : RS_OTHER
}

// Ground level near a known height: up out of the hill, then down to it.
function rsGround(level, x, z, near) {
  let y = near
  let top = near + 24
  while (y < top) {
    let kind = rsKind(level, x, y, z)
    if (kind === RS_AIR || kind === RS_TREE) break
    y++
  }
  for (let bottom = y - 32; y > bottom; y--) {
    let kind = rsKind(level, x, y, z)
    if (kind === RS_AIR || kind === RS_TREE) continue
    return { y: y, kind: kind }
  }
  return null
}

// ------------------------------------------------------------- the line

function rsSegment(out, ax, az, bx, bz) {
  const length = Math.sqrt((bx - ax) * (bx - ax) + (bz - az) * (bz - az))
  const steps = Math.max(1, Math.ceil(length / RS_STEP))
  for (let i = 1; i <= steps; i++) out.push({ x: ax + (bx - ax) * i / steps, z: az + (bz - az) * i / steps })
}

function rsCurve(stakes) {
  const out = [{ x: stakes[0].x, z: stakes[0].z }]
  let fromX = stakes[0].x
  let fromZ = stakes[0].z
  for (let i = 1; i < stakes.length; i++) {
    let p = stakes[i]
    if (i === stakes.length - 1) {
      rsSegment(out, fromX, fromZ, p.x, p.z)
      break
    }
    let a = stakes[i - 1]
    let b = stakes[i + 1]
    let la = Math.sqrt((a.x - p.x) * (a.x - p.x) + (a.z - p.z) * (a.z - p.z))
    let lb = Math.sqrt((b.x - p.x) * (b.x - p.x) + (b.z - p.z) * (b.z - p.z))
    let cut = Math.min(RS_CORNER, la / 2, lb / 2)
    let sx = p.x + (a.x - p.x) * cut / la
    let sz = p.z + (a.z - p.z) * cut / la
    let ex = p.x + (b.x - p.x) * cut / lb
    let ez = p.z + (b.z - p.z) * cut / lb
    rsSegment(out, fromX, fromZ, sx, sz)
    let steps = Math.max(2, Math.ceil(cut * 2 / RS_STEP))
    for (let k = 1; k <= steps; k++) {
      let t = k / steps
      let u = 1 - t
      out.push({ x: u * u * sx + 2 * u * t * p.x + t * t * ex, z: u * u * sz + 2 * u * t * p.z + t * t * ez })
    }
    fromX = ex
    fromZ = ez
  }
  return out
}

// Smoothed road height for each sample. Climbing limit from above and below,
// then the middle of the two, so hills are cut and dips are filled equally.
function rsProfile(ground) {
  const n = ground.length
  const window = 6
  const flat = []
  for (let i = 0; i < n; i++) {
    let sum = 0
    let count = 0
    for (let j = Math.max(0, i - window); j <= Math.min(n - 1, i + window); j++) {
      sum += ground[j]
      count++
    }
    flat.push(sum / count)
  }
  const slope = RS_CLIMB * RS_STEP
  const high = flat.slice()
  const low = flat.slice()
  for (let i = 1; i < n; i++) {
    high[i] = Math.max(high[i], high[i - 1] - slope)
    low[i] = Math.min(low[i], low[i - 1] + slope)
  }
  for (let i = n - 2; i >= 0; i--) {
    high[i] = Math.max(high[i], high[i + 1] - slope)
    low[i] = Math.min(low[i], low[i + 1] + slope)
  }
  const out = []
  for (let i = 0; i < n; i++) out.push(Math.round((high[i] + low[i]) / 2))
  return out
}

// ------------------------------------------------------------- the plan

function rsStairsOf(blockId) {
  const base = blockId.replace(/_planks$/, '').replace(/_block$/, '').replace(/(brick|tile)s$/, '$1')
  const tries = [`${base}_stairs`, `${blockId}_stairs`]
  for (let i = 0; i < tries.length; i++) {
    if (RsBuiltIn.BLOCK.containsKey(new RsLocation(tries[i]))) return tries[i]
  }
  return null
}

function rsStateOf(blockId) {
  return RsBuiltIn.BLOCK.get(new RsLocation(blockId)).defaultBlockState()
}

function rsProtected(level, player, x, y, z, cache) {
  const key = `${x >> 4},${z >> 4}`
  if (cache[key] === undefined) {
    let api = RsChunks.api()
    cache[key] = api.isManagerLoaded() &&
      api.getManager().shouldPreventInteraction(player, 'main_hand', new RsPos(x, y, z), RsProtection.EDIT_BLOCK, null)
  }
  return cache[key]
}

function rsPlan(level, player, stakes, width, blockId) {
  const plan = { columns: [], stop: null, skipped: 0, claimed: 0, cost: 0, length: 0, stairs: rsStairsOf(blockId) }
  let line = rsCurve(stakes)
  const ground = []
  let near = stakes[0].y
  for (let i = 0; i < line.length; i++) {
    let x = Math.floor(line[i].x)
    let z = Math.floor(line[i].z)
    if (!level.isLoaded(new RsPos(x, near, z))) { plan.stop = '前面的地還沒載入，走近一點再插樁'; break }
    let found = rsGround(level, x, z, near)
    if (!found) { plan.stop = '前面是懸崖'; break }
    if (found.kind === RS_WET) { plan.stop = '前面是水，橋要自己搭'; break }
    near = found.y
    ground.push(found.y)
  }
  let heights = rsProfile(ground)
  for (let i = 0; i < heights.length; i++) {
    if (Math.abs(heights[i] - ground[i]) <= RS_MAX_SHIFT) continue
    plan.stop = '前面太陡，換條路繞過去'
    heights = rsProfile(ground.slice(0, i))
    break
  }
  const n = heights.length
  plan.length = Math.round(n * RS_STEP)

  // every column takes the nearest sample
  const cells = {}
  const radius = width / 2
  for (let i = 0; i < n; i++) {
    let cx = Math.floor(line[i].x)
    let cz = Math.floor(line[i].z)
    for (let x = cx - 4; x <= cx + 4; x++) {
      for (let z = cz - 4; z <= cz + 4; z++) {
        let dx = x + 0.5 - line[i].x
        let dz = z + 0.5 - line[i].z
        let d = dx * dx + dz * dz
        if (d > radius * radius) continue
        let key = `${x},${z}`
        if (cells[key] === undefined || d < cells[key].d) cells[key] = { x: x, z: z, d: d, h: heights[i], i: i }
      }
    }
  }
  const claims = {}
  for (const key in cells) rsColumn(level, player, plan, cells, cells[key], line, blockId, claims)
  return plan
}

function rsColumn(level, player, plan, cells, cell, line, blockId, claims) {
  const x = cell.x
  const z = cell.z
  const h = cell.h
  if (!level.isLoaded(new RsPos(x, h, z))) { plan.skipped++; return }
  if (rsProtected(level, player, x, h, z, claims)) { plan.claimed++; return }

  const facing = plan.stairs ? rsFacing(cells, cell, line) : null
  const wanted = facing ? plan.stairs : blockId
  const paved = String(level.getBlock(x, h, z).getId()) === wanted
  for (let y = h + (paved ? 1 : 0); y <= h + RS_HEADROOM; y++) {
    let kind = rsKind(level, x, y, z)
    if (kind !== RS_AIR && kind !== RS_NATURAL) { plan.skipped++; return }
  }
  let fill = 0
  while (!paved && fill < RS_FILL) {
    let kind = rsKind(level, x, h - fill - 1, z)
    if (kind === RS_WET) { plan.skipped++; return }
    if (kind !== RS_AIR) break
    fill++
  }
  let top = h + RS_HEADROOM
  while (top < h + 6 && rsKind(level, x, top + 1, z) === RS_NATURAL) top++
  if (!paved) plan.cost += 1 + fill
  plan.columns.push({ x: x, z: z, h: h, top: top, fill: fill, facing: facing, paved: paved, edge: rsIsEdge(cells, cell) })
}

const RS_SIDES = [
  { x: 1, z: 0, up: 'west' }, { x: -1, z: 0, up: 'east' },
  { x: 0, z: 1, up: 'north' }, { x: 0, z: -1, up: 'south' }
]

// A column one above its neighbour is a stair that climbs away from it. When
// two neighbours are lower, the one along the road wins.
function rsFacing(cells, cell, line) {
  const a = line[Math.max(0, cell.i - 3)]
  const b = line[Math.min(line.length - 1, cell.i + 3)]
  const alongX = Math.abs(b.x - a.x) >= Math.abs(b.z - a.z)
  let found = null
  for (let i = 0; i < RS_SIDES.length; i++) {
    let side = RS_SIDES[i]
    let other = cells[`${cell.x + side.x},${cell.z + side.z}`]
    if (other === undefined || other.h !== cell.h - 1) continue
    if (found === null || (side.x !== 0) === alongX) found = side.up
  }
  return found
}

function rsIsEdge(cells, cell) {
  for (let i = 0; i < RS_SIDES.length; i++) {
    if (cells[`${cell.x + RS_SIDES[i].x},${cell.z + RS_SIDES[i].z}`] === undefined) return true
  }
  return false
}

// ------------------------------------------------------------- building

const RS_FACES = { north: RsDirection.NORTH, south: RsDirection.SOUTH, west: RsDirection.WEST, east: RsDirection.EAST }

function rsBuild(level, plan, blockId) {
  const air = RsBlocks.AIR.defaultBlockState()
  const road = rsStateOf(blockId)
  const stairs = plan.stairs ? rsStateOf(plan.stairs) : null
  const columns = plan.columns
  for (let i = 0; i < columns.length; i++) {          // top down, so plants do not pop off as items
    let c = columns[i]
    for (let y = c.top; y > c.h; y--) {
      let pos = new RsPos(c.x, y, c.z)
      if (!level.getBlockState(pos).isAir()) level.setBlock(pos, air, 2)
    }
  }
  for (let i = 0; i < columns.length; i++) {
    let c = columns[i]
    if (c.paved) continue
    for (let y = c.h - c.fill; y < c.h; y++) level.setBlock(new RsPos(c.x, y, c.z), road, 3)
    level.setBlock(new RsPos(c.x, c.h, c.z),
      c.facing ? stairs.setValue(RsProperties.HORIZONTAL_FACING, RS_FACES[c.facing]) : road, 3)
  }
}

function rsPlain(stack, blockId) {
  return !stack.isEmpty() && String(stack.getId()) === blockId && !stack.hasNBT()
}

function rsCount(player, blockId) {
  const inventory = player.getInventory()
  let total = 0
  for (let i = 0; i < inventory.getContainerSize(); i++) {
    let stack = inventory.getItem(i)
    if (rsPlain(stack, blockId)) total += stack.getCount()
  }
  return total
}

// The off-hand stack goes last, so the tool keeps its material selected.
function rsPay(player, blockId, amount) {
  const inventory = player.getInventory()
  const size = inventory.getContainerSize()
  for (let n = 1; n <= size && amount > 0; n++) {
    let stack = inventory.getItem((40 + n) % size)
    if (!rsPlain(stack, blockId)) continue
    let take = Math.min(amount, stack.getCount())
    stack.shrink(take)
    amount -= take
  }
}

// ------------------------------------------------------------- the player's side

function rsSay(player, color, text) {
  player.setStatusMessage(Text.of({ text: `[工程部] ${text}`, color: color }))
}

function rsJob(player) {
  const id = String(player.getStringUuid())
  const dim = String(player.getLevel().getDimension())
  if (rsJobs[id] === undefined) rsJobs[id] = { dim: dim, stakes: [], width: 5, plan: null, planKey: '', planned: 0, confirm: -1 }
  const job = rsJobs[id]
  if (job.dim !== dim) {
    job.dim = dim
    job.stakes = []
  }
  return job
}

// The block in the off hand, or null when a road cannot be made of it.
function rsMaterial(player) {
  const stack = player.getInventory().getItem(40)
  if (stack.isEmpty() || stack.hasNBT()) return null
  const id = String(stack.getId())
  if (!RsBuiltIn.BLOCK.containsKey(new RsLocation(id))) return null
  const state = rsStateOf(id)
  if (state.isAir() || state.hasBlockEntity() || stack.hasTag('minecraft:leaves')) return null
  return state.isCollisionShapeFullBlock(player.getLevel(), player.blockPosition()) ? id : null
}

// Planning reads thousands of blocks (about 100 ms for 80 blocks of road), so the
// preview keeps its plan until a stake, the width or the block changes. A road
// that was stopped is looked at again every 10 s. Building always plans afresh.
function rsPlanOf(player, job, blockId, fresh) {
  const now = player.getServer().getTickCount()
  const key = `${blockId}|${job.width}|${job.stakes.map(s => `${s.x},${s.y},${s.z}`).join(' ')}`
  if (!fresh && job.planKey === key && (!job.plan.stop || now - job.planned < 200)) return job.plan
  job.plan = rsPlan(player.getLevel(), player, job.stakes, job.width, blockId)
  job.planKey = key
  job.planned = now
  return job.plan
}

function rsLineLength(stakes) {
  let total = 0
  for (let i = 1; i < stakes.length; i++) {
    let dx = stakes[i].x - stakes[i - 1].x
    let dz = stakes[i].z - stakes[i - 1].z
    total += Math.sqrt(dx * dx + dz * dz)
  }
  return total
}

function rsAddStake(player, job, x, y, z) {
  if (job.stakes.length >= RS_MAX_STAKES) return rsSay(player, 'red', `一次最多 ${RS_MAX_STAKES} 根樁，先開工再接下一段。`)
  const stake = { x: x + 0.5, y: y, z: z + 0.5 }
  const last = job.stakes[job.stakes.length - 1]
  if (last !== undefined && Math.abs(last.x - stake.x) + Math.abs(last.z - stake.z) < 2) {
    return rsSay(player, 'red', '離上一根樁太近了。')
  }
  if (rsLineLength(job.stakes.concat([stake])) > RS_MAX_LENGTH) {
    return rsSay(player, 'red', `一次最長 ${RS_MAX_LENGTH} 格，先開工再接下一段。`)
  }
  job.stakes.push(stake)
  job.confirm = -1
  rsSay(player, 'aqua', job.stakes.length === 1 ? '起點插好了，往前走再插下一根。' : `第 ${job.stakes.length} 根樁插好了。`)
}

function rsStart(player, job) {
  if (job.stakes.length < 2) return rsSay(player, 'red', '至少要兩根樁：一根起點，一根終點。')
  const blockId = rsMaterial(player)
  if (blockId === null) return rsSay(player, 'red', '副手要拿鋪路的方塊，完整的一格才行。')
  const plan = rsPlanOf(player, job, blockId, true)
  if (plan.columns.length === 0) return rsSay(player, 'red', `這裡鋪不了。${plan.stop || (plan.claimed ? '這塊地是別的隊伍的' : '全被樹或建築擋住')}。`)
  const free = player.isCreative()
  const have = rsCount(player, blockId)
  if (!free && have < plan.cost) return rsSay(player, 'red', `材料不夠：要 ${plan.cost} 個，你有 ${have} 個。`)
  const now = player.getServer().getTickCount()
  if (job.confirm < 0 || now - job.confirm > RS_CONFIRM_TICKS) {
    job.confirm = now
    return rsSay(player, 'gold', `要用 ${plan.cost} 個，鋪了不能復原。再按一次就開工。`)
  }
  if (!free) rsPay(player, blockId, plan.cost)
  rsBuild(player.getLevel(), plan, blockId)
  job.stakes = []
  job.confirm = -1
  job.planKey = ''
  let text = `[工程部] 鋪好 ${plan.length} 格長的路，用了 ${plan.cost} 個。`
  if (plan.skipped) text += `有 ${plan.skipped} 格被樹、水或建築擋住，沒動。`
  if (plan.claimed) text += `有 ${plan.claimed} 格在別的隊伍的地上，沒動。`
  if (plan.stop) text += `${plan.stop}，後面沒鋪。`
  player.tell(Text.of({ text: text, color: 'green' }))
  console.info(`[Expedition Guild] Road stake: ${plan.length} long, ${plan.columns.length} columns, ${plan.cost} ${blockId}`)
}

function rsClickGround(event) {
  const player = event.player
  if (String(player.getMainHandItem().getId()) !== RS_ITEM) return false
  if (String(event.hand) !== 'MAIN_HAND') return true
  rsClickTick[String(player.getStringUuid())] = player.getServer().getTickCount()
  if (!player.mayBuild()) return true
  const job = rsJob(player)
  if (player.isShiftKeyDown()) rsStart(player, job)
  else rsAddStake(player, job, event.block.getX(), event.block.getY(), event.block.getZ())
  return true
}

function rsClickAir(event) {
  const player = event.player
  const last = rsClickTick[String(player.getStringUuid())]
  if (last !== undefined && player.getServer().getTickCount() - last <= 1) return
  const job = rsJob(player)
  job.confirm = -1
  if (!player.isShiftKeyDown()) {
    job.width = RS_WIDTHS[(RS_WIDTHS.indexOf(job.width) + 1) % RS_WIDTHS.length]
    return rsSay(player, 'aqua', `路寬 ${job.width} 格。`)
  }
  if (job.stakes.length === 0) return rsSay(player, 'gray', '沒有樁可以拔。')
  job.stakes.pop()
  rsSay(player, 'aqua', `拔掉一根樁，還剩 ${job.stakes.length} 根。`)
}

function rsParticle(player, dust, x, y, z) {
  player.getLevel().sendParticles(player, dust, true, x, y, z, 1, 0, 0, 0, 0)
}

function rsPreview(player) {
  if (player.getServer().getTickCount() % RS_PREVIEW_TICKS !== 0) return
  if (String(player.getMainHandItem().getId()) !== RS_ITEM) return
  const job = rsJob(player)
  for (let i = 0; i < job.stakes.length; i++) {
    let stake = job.stakes[i]
    for (let k = 0; k < 4; k++) rsParticle(player, RS_GOLD, stake.x, stake.y + 1.2 + k * 0.4, stake.z)
  }
  if (job.stakes.length < 2) return
  const blockId = rsMaterial(player)
  if (blockId === null) return rsSay(player, 'gold', '副手拿要鋪的方塊，就看得到預覽。')
  const plan = rsPlanOf(player, job, blockId, false)
  const dust = plan.stop ? RS_RED : RS_BLUE
  for (let i = 0; i < plan.columns.length; i++) {
    let c = plan.columns[i]
    if (c.edge) rsParticle(player, dust, c.x + 0.5, c.h + 1.15, c.z + 0.5)
  }
  if (job.confirm >= 0 && player.getServer().getTickCount() - job.confirm <= RS_CONFIRM_TICKS) return
  const have = player.isCreative() ? '不限' : String(rsCount(player, blockId))
  rsSay(player, plan.stop ? 'red' : 'aqua', `寬 ${job.width}，長 ${plan.length}，要 ${plan.cost} 個（有 ${have}）${plan.stop ? `。${plan.stop}` : ''}`)
}

function rsGuard(what, run) {
  try {
    return run()
  } catch (e) {
    console.error(`[Expedition Guild] Road stake ${what} error: ${e}`)
    return false
  }
}

BlockEvents.rightClicked(event => {
  const handled = rsGuard('block', () => rsClickGround(event))
  if (handled) event.cancel()
})
ItemEvents.rightClicked(RS_ITEM, event => { rsGuard('air', () => rsClickAir(event)) })
PlayerEvents.tick(event => { rsGuard('preview', () => rsPreview(event.player)) })
PlayerEvents.loggedOut(event => { rsGuard('logout', () => { delete rsJobs[String(event.player.getStringUuid())] }) })

ServerEvents.recipes(event => {
  event.shaped('egsf:road_stake', ['F', 'S', 'I'], { F: 'minecraft:blue_wool', S: 'minecraft:stick', I: 'minecraft:iron_ingot' })
    .id('egsf:road_stake')
})
