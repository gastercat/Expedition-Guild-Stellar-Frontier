// Expedition Guild: 工程部測路樁, lays a road that follows the ground
//
// Schematics cannot make roads, because every world has different terrain
// (Project Maintainer, 2026-12-22). With egsf:road_stake in the main hand:
//   right-click ground          add a stake (start, corners, end)
//   sneak + right-click ground  build, asked twice
//   right-click air             width 3 -> 5 -> 7
//   sneak + right-click air     remove the last stake
// The off hand holds the paving block; the road is paid from the inventory.
// The hotbar slots right of the stake say what else goes in. Reading stops at
// the first slot that is empty or holds something else:
//   up to 4 more full blocks    mixed into the paving, the off hand twice as often
//   a fence and a lantern       street lamps along the road, four designs in turn
//   leaves                      bushes along the road
//   a log                       log posts, benches and steps along the road
// Leaves or a log also break up the edge of the paving and add grass, ferns and
// coarse dirt, which cost nothing.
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
// Which block of the mix a column gets, and where a lamp stands, is worked out
// from the position and never drawn at random: the preview, the price and the
// road that is built come from separate plans and have to agree.
//
// Sources: ItemEvents/BlockEvents.rightClicked, the same-tick item guard and
// event.cancel() outside try: eg_guild_repair.js. Inventory slot 40 is the
// off hand: VERIFIED_FORMATS.md. FTBChunksAPI, ClaimedChunkManager
// #shouldPreventInteraction and Protection.EDIT_BLOCK: ftb-chunks-forge-2001.3.7
// (javap). Level, BlockState, ServerLevel#sendParticles: Mojang names. Tags go
// through BlockContainerJS#hasTag: BlockState#is(tag) is an ambiguous overload in
// this Rhino (server probe, 2026-12-22). Block#updateFromNeighbourShapes (joins
// fences), BlockGetter#getBrightness(LightLayer, BlockPos): Mojang names;
// BlockContainerJS#set(id, properties, flags): kubejs-forge-2001.6.5 (javap). Property
// values are strings. BlockState#setValue refuses a JS true: Rhino hands it a
// primitive boolean. Server probe, 2026-12-27.
//
// Lamp designs and the roadside follow pictures the Project Maintainer chose
// (2026-12-27). One lamp takes seven kinds of block, so nobody has to carry them:
// wooden parts come from the wood of the fence (or log) and are paid in fences
// (or logs), the stone foot is the paving, a chain is paid as two lanterns. Prices
// are never below what the parts cost to craft, or lamps would be a way to
// multiply items. The anvil of one picture is a wall here: 31 iron per lamp.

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
const RS_MAX_MIX = 4                // paving blocks besides the off hand
const RS_LAMP_EVERY = 12            // blocks of road per lamp, left and right in turn
const RS_LAMP_SHIFTS = [0, 2, -2, 4, -4]  // samples to look along the road for a free spot
const RS_LAMP_LIT = 7               // block light above the road that needs no other lamp
const RS_SCENE_EVERY = 4            // blocks of road per roadside scene, left and right in turn
const RS_RAGGED = 28                // percent of the edge columns left out

const RsPos = Java.loadClass('net.minecraft.core.BlockPos')
const RsBuiltIn = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
const RsLocation = Java.loadClass('net.minecraft.resources.ResourceLocation')
const RsBlocks = Java.loadClass('net.minecraft.world.level.block.Blocks')
const RsProperties = Java.loadClass('net.minecraft.world.level.block.state.properties.BlockStateProperties')
const RsDirection = Java.loadClass('net.minecraft.core.Direction')
const RsDust = Java.loadClass('net.minecraft.core.particles.DustParticleOptions')
const RsBlock = Java.loadClass('net.minecraft.world.level.block.Block')
const RsFence = Java.loadClass('net.minecraft.world.level.block.FenceBlock')
const RsLantern = Java.loadClass('net.minecraft.world.level.block.LanternBlock')
const RsLightLayer = Java.loadClass('net.minecraft.world.level.LightLayer')
const RsVector3f = Java.loadClass('org.joml.Vector3f')
const RsChunks = Java.loadClass('dev.ftb.mods.ftbchunks.api.FTBChunksAPI')
const RsProtection = Java.loadClass('dev.ftb.mods.ftbchunks.api.Protection')

const RS_BLUE = new RsDust(new RsVector3f(0.35, 0.6, 1.0), 1.2)
const RS_GOLD = new RsDust(new RsVector3f(1.0, 0.8, 0.2), 1.5)
const RS_GREEN = new RsDust(new RsVector3f(0.4, 0.9, 0.35), 1.0)
const RS_LAMP = new RsDust(new RsVector3f(1.0, 0.95, 0.7), 1.5)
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

function rsHasBlock(id) {
  return RsBuiltIn.BLOCK.containsKey(new RsLocation(id))
}

// stone_bricks + stairs -> stone_brick_stairs, or null
function rsVariant(blockId, kind) {
  const base = blockId.replace(/_planks$/, '').replace(/_block$/, '').replace(/(brick|tile)s$/, '$1')
  const tries = [`${base}_${kind}`, `${blockId}_${kind}`]
  for (let i = 0; i < tries.length; i++) if (rsHasBlock(tries[i])) return tries[i]
  return null
}

// All wooden parts of the same wood as a fence or log; spruce when its mod has no full set.
const RS_WOOD_PARTS = ['planks', 'slab', 'stairs', 'trapdoor', 'fence_gate', 'fence']

function rsWood(id) {
  const base = id.replace(':stripped_', ':').replace(/_(fence|log|wood|stem|hyphae)$/, '')
  const full = RS_WOOD_PARTS.every(part => rsHasBlock(`${base}_${part}`))
  const wood = {}
  RS_WOOD_PARTS.forEach(part => { wood[part] = `${full ? base : 'minecraft:spruce'}_${part}` })
  return wood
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

// Fixed "random" number of a column: the same place always gets the same one.
function rsHash(x, z) {
  const hash = Math.abs((x * 73856093) ^ (z * 19349663)) % 1000003
  return (hash * 7919 + 104729) % 1000003
}

function rsPick(mix, x, z) {
  const at = rsHash(x, z) % (mix.length + 1)
  return at >= mix.length ? 0 : at                  // the off hand is counted twice
}

function rsCharge(plan, id, amount) {
  if (amount === 0) return
  plan.costs[id] = (plan.costs[id] || 0) + amount
  plan.cost += amount
}

function rsPlan(level, player, stakes, width, kit) {
  const radius = width / 2
  const plan = { columns: [], lamps: [], scenes: [], stop: null, skipped: 0, claimed: 0, unlit: 0, cost: 0, costs: {}, length: 0,
    mix: kit.mix, stairs: kit.mix.map(id => rsVariant(id, 'stairs')),
    ragged: (kit.leaves || kit.log) && width > 3 ? (radius - 0.9) * (radius - 0.9) : -1 }
  plan.stairAt = plan.stairs.findIndex(id => id !== null)   // steps for blocks that have none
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
  for (const key in cells) rsColumn(level, player, plan, cells, cells[key], line, claims)
  const site = { level: level, player: player, plan: plan, cells: cells, taken: {}, line: line, heights: heights,
    radius: radius, kit: kit, claims: claims }
  if (kit.fence && kit.lantern) rsLamps(site)
  if (kit.leaves || kit.log) rsScenes(site)
  return plan
}

function rsColumn(level, player, plan, cells, cell, line, claims) {
  const x = cell.x
  const z = cell.z
  const h = cell.h
  if (!level.isLoaded(new RsPos(x, h, z))) { plan.skipped++; return }
  if (rsProtected(level, player, x, h, z, claims)) { plan.claimed++; return }

  const facing = plan.stairAt >= 0 ? rsFacing(cells, cell, line) : null
  let pick = rsPick(plan.mix, x, z)
  if (facing && plan.stairs[pick] === null) pick = plan.stairAt
  // a road of the same mix is left as it is, whichever block of it lies here
  const paved = (facing ? plan.stairs : plan.mix).indexOf(String(level.getBlock(x, h, z).getId())) >= 0
  if (!paved && plan.ragged > 0 && cell.d > plan.ragged && rsHash(z, x) % 100 < RS_RAGGED &&
    rsKind(level, x, h, z) === RS_NATURAL && rsKind(level, x, h + 1, z) === RS_AIR) return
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
  if (!paved) rsCharge(plan, plan.mix[pick], 1 + fill)
  plan.columns.push({ x: x, z: z, h: h, pick: pick, top: top, fill: fill, facing: facing, paved: paved, edge: rsIsEdge(cells, cell) })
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

// ------------------------------------------------------------- beside the road
//
// Lamps and scenes are lists of parts [x, y, z, id, properties]. "site" holds
// what planning them needs; "taken" marks the places already used.

function rsDir(dx, dz) {
  return dx > 0 ? 'east' : dx < 0 ? 'west' : dz > 0 ? 'south' : 'north'
}

// Parts go into air only. Above the road they need the headroom of the road.
function rsFits(site, parts) {
  for (let i = 0; i < parts.length; i++) {
    let x = parts[i][0]
    let y = parts[i][1]
    let z = parts[i][2]
    let cell = site.cells[`${x},${z}`]
    if (site.taken[`${x},${y},${z}`] || (cell !== undefined && y <= cell.h + RS_HEADROOM)) return false
    if (!site.level.isLoaded(new RsPos(x, y, z))) return false
    if (rsProtected(site.level, site.player, x, y, z, site.claims)) return false
    if (rsKind(site.level, x, y, z) !== RS_AIR) return false
  }
  return true
}

function rsTake(site, parts) {
  for (let i = 0; i < parts.length; i++) site.taken[`${parts[i][0]},${parts[i][1]},${parts[i][2]}`] = true
}

// The place "out" blocks from the middle of the road at one sample. sx, sz point
// back to the road along the axis that is closest to it.
function rsBeside(site, i, sign, out) {
  if (i < 0 || i >= site.heights.length) return null
  const a = site.line[Math.max(0, i - 3)]
  const b = site.line[Math.min(site.heights.length - 1, i + 3)]
  const length = Math.sqrt((b.x - a.x) * (b.x - a.x) + (b.z - a.z) * (b.z - a.z))
  if (length === 0) return null
  const nx = -(b.z - a.z) / length * sign
  const nz = (b.x - a.x) / length * sign
  const alongX = Math.abs(nx) >= Math.abs(nz)
  return {
    x: Math.floor(site.line[i].x + nx * out), z: Math.floor(site.line[i].z + nz * out), h: site.heights[i],
    sx: alongX ? (nx > 0 ? -1 : 1) : 0, sz: alongX ? 0 : (nz > 0 ? -1 : 1)
  }
}

// Height of the natural ground at a place, or null when it is too far from the road's.
function rsFooting(site, x, z, h, down, up) {
  if (!site.level.isLoaded(new RsPos(x, h, z))) return null
  const ground = rsGround(site.level, x, z, h)
  return ground && ground.kind === RS_NATURAL && ground.y >= h - down && ground.y <= h + up ? ground.y : null
}

// ---- street lamps. Heights are counted from the road, so all lanterns hang level.
// 0 a gate as bracket, 1 a box on each side, 2 a sign on each side, 3 a chain

function rsLampAt(site, at, design) {
  const g = rsFooting(site, at.x, at.z, at.h, 2, 1)
  if (g === null) return null
  const kit = site.kit
  const wood = kit.fenceWood
  const parts = []
  let planks = 0
  const add = (k, y, id, props, value) => {        // k blocks toward the road
    parts.push([at.x + at.sx * k, y, at.z + at.sz * k, id, props || {}])
    planks += value || 0
  }
  const top = at.h + 5
  const wall = kit.stone.wall || kit.fence
  let stone = 1 + (kit.stone.wall ? 2 : 0)
  let fences = kit.stone.wall ? 0 : 2
  let chains = 0
  if (design === 1) {
    stone--
    add(0, g + 1, wood.planks, null, 1)
    for (let i = 0; i < RS_SIDES.length; i++) {
      let side = RS_SIDES[i]
      parts.push([at.x + side.x, g + 1, at.z + side.z, wood.trapdoor, { facing: rsDir(side.x, side.z), open: 'true', half: 'bottom' }])
      planks += 3
    }
  } else {
    add(0, g + 1, kit.stone.block)
  }
  add(0, g + 2, wall)
  for (let y = g + 3; y < top; y++) { add(0, y, kit.fence); fences++ }
  add(0, top, wall)
  add(0, top + 1, wood.planks, null, 1)
  const hang = { hanging: 'true' }
  if (design === 0) {
    add(1, top + 1, wood.slab, null, 0.5)
    add(2, top + 1, wood.slab, null, 0.5)
    add(-1, top + 1, wood.slab, null, 0.5)
    add(1, top, wood.fence_gate, { facing: rsDir(at.sz, at.sx) }, 4)
    add(2, top, kit.fence)
    fences++
    add(2, top - 1, kit.lantern, hang)
  } else if (design === 3) {
    add(1, top + 1, wood.slab, null, 0.5)
    add(-1, top + 1, wood.slab, null, 0.5)
    add(1, top, 'minecraft:chain', { axis: 'y' })
    chains++
    add(1, top - 1, kit.lantern, hang)
  } else {
    for (let k = -1; k <= 1; k += 2) {
      if (design === 1) {
        add(k, top + 1, wood.slab, null, 0.5)
        add(k, top, wood.planks, null, 1)
        add(2 * k, top, wood.trapdoor, { facing: rsDir(at.sx * k, at.sz * k), open: 'true', half: 'top' }, 3)
      } else {
        add(k, top + 1, wood.trapdoor, { facing: rsDir(at.sx * k, at.sz * k), half: 'bottom' }, 3)
        add(k, top, kit.stone.block)
        stone++
        for (let f = -1; f <= 1; f += 2) {          // a board on both faces of the sign
          parts.push([at.x + at.sx * k + at.sz * f, top, at.z + at.sz * k + at.sx * f, wood.trapdoor,
            { facing: rsDir(at.sz * f, at.sx * f), open: 'true', half: 'bottom' }])
          planks += 3
        }
      }
      add(k, top - 1, kit.lantern, hang)
    }
  }
  if (!rsFits(site, parts)) return null
  rsTake(site, parts)
  const lanterns = parts.filter(part => part[3] === kit.lantern)
  rsCharge(site.plan, kit.stone.block, stone)
  rsCharge(site.plan, kit.fence, fences + Math.ceil(planks * 0.6))   // a fence is 5/3 planks
  rsCharge(site.plan, kit.lantern, lanterns.length + chains * 2)
  return { x: at.x, z: at.z, h: at.h, design: design, parts: parts, lanterns: lanterns }
}

function rsLamps(site) {
  const every = RS_LAMP_EVERY / RS_STEP
  let turn = 0
  for (let i = every / 2; i < site.heights.length; i += every) {
    let lit = new RsPos(Math.floor(site.line[i].x), site.heights[i] + 3, Math.floor(site.line[i].z))
    if (site.level.getBrightness(RsLightLayer.BLOCK, lit) < RS_LAMP_LIT) {
      let lamp = rsLampNear(site, i, turn)
      if (lamp) site.plan.lamps.push(lamp)
      else site.plan.unlit++
    }
    turn++
  }
}

// The design whose turn it is, then the narrowest one, then the other side of
// the road, then a little further along.
function rsLampNear(site, sample, turn) {
  const wanted = turn % 4
  const designs = wanted === 3 ? [3] : [wanted, 3]
  for (let s = 0; s < RS_LAMP_SHIFTS.length; s++) {
    for (let k = 0; k < 2; k++) {
      let at = rsBeside(site, sample + RS_LAMP_SHIFTS[s], (turn + k) % 2 === 0 ? 1 : -1, site.radius + 1.5)
      if (!at) continue
      for (let d = 0; d < designs.length; d++) {
        let lamp = rsLampAt(site, at, designs[d])
        if (lamp) return lamp
      }
    }
  }
  return null
}

// ---- bushes and woodwork

function rsScenes(site) {
  const kinds = []
  if (site.kit.leaves) kinds.push('bush')
  if (site.kit.log) kinds.push('wood')
  const every = RS_SCENE_EVERY / RS_STEP
  let turn = 0
  for (let i = 4; i < site.heights.length; i += every) {
    let sign = turn % 2 === 0 ? 1 : -1
    turn++
    let hash = rsHash(Math.floor(site.line[i].x), Math.floor(site.line[i].z))
    // no second choice: laying the same road again would add it to the first
    let parts = kinds[hash % kinds.length] === 'bush' ? rsBush(site, i, sign) : rsWoodwork(site, i, sign, hash)
    if (!parts) continue
    rsTake(site, parts)
    let middle = parts[0]
    site.plan.scenes.push({ parts: parts, green: rsGreenery(site, middle[0], middle[2], site.heights[i]) })
  }
}

const RS_BUSH = [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [2, 0], [0, 2]]

function rsBush(site, i, sign) {
  const at = rsBeside(site, i, sign, site.radius + 2.5)
  if (!at) return null
  const props = { persistent: 'true' }
  const parts = []
  for (let k = 0; k < RS_BUSH.length; k++) {
    let x = at.x + RS_BUSH[k][0]
    let z = at.z + RS_BUSH[k][1]
    if (k > 0 && rsHash(x, z) % 100 < 35) continue
    let g = rsFooting(site, x, z, at.h, 2, 2)
    let part = g === null ? null : [x, g + 1, z, site.kit.leaves, props]
    if (part === null || !rsFits(site, [part])) {
      if (k === 0) return null
      continue
    }
    parts.push(part)
    let above = [x, g + 2, z, site.kit.leaves, props]
    if (k === 0 && rsFits(site, [above])) parts.push(above)
  }
  rsCharge(site.plan, site.kit.leaves, parts.length)
  return parts
}

// Rows of pieces along the edge, one per block: lists of parts from the ground up.
const RS_ROWS = [
  [['log'], ['stairs'], ['slab'], ['log', 'fence']],
  [['log'], ['slab'], ['slab'], ['log']],
  [['log', 'log'], ['stairs'], ['log', 'trapdoor']],
  [['stairs'], ['log'], ['slab'], ['fence']]
]
const RS_PLANKS = { log: 4, stairs: 1.5, slab: 0.5, trapdoor: 3, fence: 5 / 3 }

function rsWoodwork(site, i, sign, hash) {
  const row = RS_ROWS[hash % RS_ROWS.length]
  const parts = []
  const used = {}
  let planks = 0
  for (let u = 0; u < row.length; u++) {
    let at = rsBeside(site, i + u * 2, sign, site.radius + 1)
    let g = at ? rsFooting(site, at.x, at.z, at.h, 1, 1) : null
    let piece = []
    let key = at ? `${at.x},${at.z}` : ''
    if (g !== null && !used[key]) {
      for (let y = 0; y < row[u].length; y++) {
        let kind = row[u][y]
        let props = kind === 'stairs' ? { facing: rsDir(-at.sx, -at.sz) } : kind === 'log' ? { axis: 'y' } : {}
        piece.push([at.x, g + 1 + y, at.z, kind === 'log' ? site.kit.log : site.kit.logWood[kind], props])
      }
    }
    if (piece.length === 0 || !rsFits(site, piece)) {
      if (u === 0) return null
      continue
    }
    used[key] = true
    for (let y = 0; y < piece.length; y++) {
      parts.push(piece[y])
      planks += RS_PLANKS[row[u][y]]
    }
  }
  rsCharge(site.plan, site.kit.log, Math.ceil(planks / 4))
  return parts
}

// Free: grass and ferns on bare ground, and patches of coarse dirt in the grass.
function rsGreenery(site, cx, cz, h) {
  const out = []
  for (let x = cx - 3; x <= cx + 3; x++) {
    for (let z = cz - 3; z <= cz + 3; z++) {
      if (site.cells[`${x},${z}`] !== undefined || (x - cx) * (x - cx) + (z - cz) * (z - cz) > 10) continue
      let roll = rsHash(x + 311, z - 173) % 100
      if (roll >= 55) continue
      let g = rsFooting(site, x, z, h, 2, 2)
      if (g === null || rsProtected(site.level, site.player, x, g, z, site.claims)) continue
      if (roll < 25) {
        if (String(site.level.getBlock(x, g, z).getId()) === 'minecraft:grass_block') out.push([x, g, z, 'minecraft:coarse_dirt', {}])
      } else if (!site.taken[`${x},${g + 1},${z}`] && site.level.getBlockState(new RsPos(x, g + 1, z)).isAir()) {
        out.push([x, g + 1, z, roll < 45 ? 'minecraft:grass' : 'minecraft:fern', {}])
      }
    }
  }
  return out
}

// First every part without telling its neighbours, then all of them take the
// shape of what stands next to them: fences and walls join, and a plant on
// ground where it cannot live goes away.
function rsPlace(level, parts) {
  const air = RsBlocks.AIR.defaultBlockState()
  for (let i = 0; i < parts.length; i++) {
    let pos = new RsPos(parts[i][0], parts[i][1], parts[i][2])
    if (parts[i][3] !== 'minecraft:coarse_dirt' && !level.getBlockState(pos).isAir()) level.setBlock(pos, air, 3)
  }
  for (let i = 0; i < parts.length; i++) {
    level.getBlock(parts[i][0], parts[i][1], parts[i][2]).set(new RsLocation(parts[i][3]), parts[i][4], 18)
  }
  for (let i = 0; i < parts.length; i++) {
    let pos = new RsPos(parts[i][0], parts[i][1], parts[i][2])
    level.setBlock(pos, RsBlock.updateFromNeighbourShapes(level.getBlockState(pos), level, pos), 3)
  }
}

// ------------------------------------------------------------- building

const RS_FACES = { north: RsDirection.NORTH, south: RsDirection.SOUTH, west: RsDirection.WEST, east: RsDirection.EAST }

function rsBuild(level, plan) {
  const air = RsBlocks.AIR.defaultBlockState()
  const roads = plan.mix.map(id => rsStateOf(id))
  const steps = plan.stairs.map(id => id === null ? null : rsStateOf(id))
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
    for (let y = c.h - c.fill; y < c.h; y++) level.setBlock(new RsPos(c.x, y, c.z), roads[c.pick], 3)
    level.setBlock(new RsPos(c.x, c.h, c.z),
      c.facing ? steps[c.pick].setValue(RsProperties.HORIZONTAL_FACING, RS_FACES[c.facing]) : roads[c.pick], 3)
  }
  for (let i = 0; i < plan.lamps.length; i++) rsPlace(level, plan.lamps[i].parts)
  for (let i = 0; i < plan.scenes.length; i++) rsPlace(level, plan.scenes[i].parts.concat(plan.scenes[i].green))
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

// text: a string, or a list of strings and { translate } parts
function rsSay(player, color, text) {
  player.setStatusMessage(rsText(color, text))
}

function rsText(color, text) {
  const parts = Array.isArray(text) ? text : [text]
  return Text.of({ text: '[工程部] ', color: color, extra: parts.map(part => typeof part === 'string' ? { text: part } : part) })
}

// "石磚 120、燈籠 4" as parts of a message
function rsList(amounts) {
  const parts = []
  for (const id in amounts) {
    parts.push(parts.length ? '、' : '', { translate: String(Item.of(id).getDescriptionId()) }, ` ${amounts[id]}`)
  }
  return parts
}

// What the inventory is short of, or null.
function rsMissing(player, plan) {
  if (player.isCreative()) return null
  const missing = {}
  let any = false
  for (const id in plan.costs) {
    let short = plan.costs[id] - rsCount(player, id)
    if (short <= 0) continue
    missing[id] = short
    any = true
  }
  return any ? missing : null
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

// The block a stack paves with, or null when a road cannot be made of it.
function rsPaving(player, stack) {
  if (stack.isEmpty() || stack.hasNBT()) return null
  const id = String(stack.getId())
  if (!RsBuiltIn.BLOCK.containsKey(new RsLocation(id))) return null
  const state = rsStateOf(id)
  if (state.isAir() || state.hasBlockEntity() || stack.hasTag('minecraft:leaves')) return null
  return state.isCollisionShapeFullBlock(player.getLevel(), player.blockPosition()) ? id : null
}

// Everything the road is made of, or null without a paving block in the off hand.
function rsKit(player) {
  const inventory = player.getInventory()
  const main = rsPaving(player, inventory.getItem(40))
  if (main === null) return null
  const kit = { mix: [main], fence: null, lantern: null, leaves: null, log: null }
  for (let slot = inventory.selected + 1; slot < 9; slot++) {
    let stack = inventory.getItem(slot)
    if (stack.isEmpty() || stack.hasNBT()) break
    let id = String(stack.getId())
    if (!RsBuiltIn.BLOCK.containsKey(new RsLocation(id))) break
    let block = RsBuiltIn.BLOCK.get(new RsLocation(id))
    if (block instanceof RsFence) {
      kit.fence = kit.fence || id
    } else if (block instanceof RsLantern) {
      kit.lantern = kit.lantern || id
    } else if (stack.hasTag('minecraft:leaves')) {
      kit.leaves = kit.leaves || id
    } else if (stack.hasTag('minecraft:logs')) {
      kit.log = kit.log || id
    } else {
      if (rsPaving(player, stack) === null) break
      if (kit.mix.indexOf(id) < 0 && kit.mix.length <= RS_MAX_MIX) kit.mix.push(id)
    }
  }
  if (kit.fence) kit.fenceWood = rsWood(kit.fence)
  if (kit.log) kit.logWood = rsWood(kit.log)
  // the foot of a lamp: the first paving block that also comes as a wall
  const walls = kit.mix.map(id => rsVariant(id, 'wall'))
  const at = Math.max(0, walls.findIndex(id => id !== null))
  kit.stone = { block: kit.mix[at], wall: walls[at] }
  return kit
}

// Planning reads thousands of blocks (about 100 ms for 80 blocks of road), so the
// preview keeps its plan until a stake, the width or the materials change. A road
// that was stopped is looked at again every 10 s. Building always plans afresh.
function rsPlanOf(player, job, kit, fresh) {
  const now = player.getServer().getTickCount()
  const key = `${kit.mix.join()}|${kit.fence}|${kit.lantern}|${kit.leaves}|${kit.log}|${job.width}|${job.stakes.map(s => `${s.x},${s.y},${s.z}`).join(' ')}`
  if (!fresh && job.planKey === key && (!job.plan.stop || now - job.planned < 200)) return job.plan
  job.plan = rsPlan(player.getLevel(), player, job.stakes, job.width, kit)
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
  const kit = rsKit(player)
  if (kit === null) return rsSay(player, 'red', '副手要拿鋪路的方塊，完整的一格才行。')
  const plan = rsPlanOf(player, job, kit, true)
  if (plan.columns.length === 0) return rsSay(player, 'red', `這裡鋪不了。${plan.stop || (plan.claimed ? '這塊地是別的隊伍的' : '全被樹或建築擋住')}。`)
  const free = player.isCreative()
  const missing = rsMissing(player, plan)
  if (missing) return rsSay(player, 'red', ['材料不夠，還缺：'].concat(rsList(missing)))
  const now = player.getServer().getTickCount()
  if (job.confirm < 0 || now - job.confirm > RS_CONFIRM_TICKS) {
    job.confirm = now
    return rsSay(player, 'gold', ['要用 '].concat(rsList(plan.costs), '。鋪了不能復原，再按一次就開工。'))
  }
  if (!free) for (const id in plan.costs) rsPay(player, id, plan.costs[id])
  rsBuild(player.getLevel(), plan)
  job.stakes = []
  job.confirm = -1
  job.planKey = ''
  let text = `鋪好 ${plan.length} 格長的路`
  if (plan.lamps.length) text += `，立了 ${plan.lamps.length} 盞路燈`
  if (plan.scenes.length) text += `，路邊佈置了 ${plan.scenes.length} 處`
  text += `，用了 ${plan.cost} 個材料。`
  if (plan.unlit) text += `有 ${plan.unlit} 盞燈找不到地方站，沒立。`
  if (plan.skipped) text += `有 ${plan.skipped} 格被樹、水或建築擋住，沒動。`
  if (plan.claimed) text += `有 ${plan.claimed} 格在別的隊伍的地上，沒動。`
  if (plan.stop) text += `${plan.stop}，後面沒鋪。`
  player.tell(rsText('green', text))
  console.info(`[Expedition Guild] Road stake: ${plan.length} long, ${plan.columns.length} columns, ${plan.lamps.length} lamps, ${plan.scenes.length} scenes, ${JSON.stringify(plan.costs)}`)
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
  const kit = rsKit(player)
  if (kit === null) return rsSay(player, 'gold', '副手拿要鋪的方塊，就看得到預覽。')
  const plan = rsPlanOf(player, job, kit, false)
  const dust = plan.stop ? RS_RED : RS_BLUE
  for (let i = 0; i < plan.columns.length; i++) {
    let c = plan.columns[i]
    if (c.edge) rsParticle(player, dust, c.x + 0.5, c.h + 1.15, c.z + 0.5)
  }
  for (let i = 0; i < plan.lamps.length; i++) {
    let lamp = plan.lamps[i]
    for (let k = 0; k < lamp.lanterns.length; k++) {
      rsParticle(player, RS_LAMP, lamp.lanterns[k][0] + 0.5, lamp.lanterns[k][1] + 0.4, lamp.lanterns[k][2] + 0.5)
    }
    for (let y = 1; y <= 5; y++) rsParticle(player, RS_LAMP, lamp.x + 0.5, lamp.h + y + 0.5, lamp.z + 0.5)
  }
  for (let i = 0; i < plan.scenes.length; i++) {
    let parts = plan.scenes[i].parts
    for (let k = 0; k < parts.length; k++) rsParticle(player, RS_GREEN, parts[k][0] + 0.5, parts[k][1] + 0.5, parts[k][2] + 0.5)
  }
  if (job.confirm >= 0 && player.getServer().getTickCount() - job.confirm <= RS_CONFIRM_TICKS) return
  const text = [`寬 ${job.width}，長 ${plan.length}`]
  if (kit.mix.length > 1) text.push(`，混 ${kit.mix.length} 種`)
  if (plan.lamps.length) text.push(`，路燈 ${plan.lamps.length} 盞`)
  else if (kit.fence && !kit.lantern) text.push('，路燈還要一組燈籠')
  else if (kit.lantern && !kit.fence) text.push('，路燈還要一組柵欄')
  if (plan.scenes.length) text.push(`，佈置 ${plan.scenes.length} 處`)
  const missing = rsMissing(player, plan)
  const list = missing ? ['。還缺 '].concat(rsList(missing)) : [`，要 ${plan.cost} 個，材料夠`]
  rsSay(player, plan.stop ? 'red' : missing ? 'gold' : 'aqua', text.concat(list, plan.stop ? `。${plan.stop}` : ''))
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
