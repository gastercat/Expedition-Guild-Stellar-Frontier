// Expedition Guild: the guild repair bench wakes up when you come close
//
// Like the enchanting table's book opening: within RS_RANGE blocks of a
// player, glyphs drift to the floating star, and each floating part sheds dust
// in its own colour: violet from the star, gold along the ring, and cyan,
// violet or mint from the three hologram pages (Project Maintainer,
// 2026-12-19). The model itself, with its animated
// textures, is built by scripts/art/build_repair_bench.py.
//
// Why a client script and not a block entity: benches already placed in a
// world work at once, nothing is saved or sent by the server, and only this
// player's own surroundings are checked: a small box, once a second.
//
// Sources (kubejs-forge-2001.6.5-build.26, javap -c):
// - LevelKJS#getBlock(x, y, z), BlockContainerJS#getId.
// - ClientLevelKJS#spawnParticles(options, overrideLimiter, x, y, z, vx, vy,
//   vz, count, speed): with count 0 it adds one particle with the velocity
//   v * speed.
// - minecraft:enchant starts at position + velocity and flies to position
//   (vanilla EnchantmentTableParticle).
// - DustParticleOptions(org.joml.Vector3f colour, float size) and
//   DustColorTransitionOptions(from, to, size), colours 0-1 (vanilla 1.20.1).
// - ClientEvents.tick, const only at the top of a function:
//   eg_thunder_bow_aim.js.
// Client only: the dedicated server does not load it. Confirm in game.

const RS_PARTICLES = Java.loadClass('net.minecraft.core.particles.ParticleTypes')
const RS_DUST = Java.loadClass('net.minecraft.core.particles.DustParticleOptions')
const RS_FADE = Java.loadClass('net.minecraft.core.particles.DustColorTransitionOptions')
const RS_COLOUR = Java.loadClass('org.joml.Vector3f')
const RS_BENCH = 'egsf:guild_repair_bench'
const RS_RANGE = 4
const RS_RANGE_Y = 2
const RS_SCAN_TICKS = 20
const RS_GLYPH_TICKS = 3
const RS_SPARK_TICKS = 16
const RS_STAR_TICKS = 7
const RS_RING_TICKS = 2
const RS_PAGE_TICKS = 5
// Middle of the star above the bench's corner: STAR_Y / 16 in the art script.
const RS_STAR_Y = 1.16
// Half the width of the gold ring, in blocks.
const RS_RING_RADIUS = 0.37
// One turn of the ring, in ticks: FRAMES * FRAMETIME in the art script.
const RS_RING_TURN = 72
const RS_TWO_PI = 6.283185307179586
const RS_STAR_DUST = new RS_FADE(new RS_COLOUR(0.93, 0.85, 1), new RS_COLOUR(0.66, 0.2, 0.8), 0.5)
const RS_RING_DUST = new RS_FADE(new RS_COLOUR(1, 0.88, 0.5), new RS_COLOUR(0.75, 0.25, 0.1), 0.4)
// Middle of each page from the bench's corner, in blocks, and its colour.
const RS_PAGES = [
  { x: 0.12, y: 1.06, z: 0.12, dust: new RS_DUST(new RS_COLOUR(0.4, 0.85, 1), 0.4) },
  { x: 0.12, y: 1.13, z: 0.88, dust: new RS_DUST(new RS_COLOUR(0.7, 0.45, 1), 0.4) },
  { x: 0.88, y: 1.08, z: 0.88, dust: new RS_DUST(new RS_COLOUR(0.4, 0.95, 0.78), 0.4) }
]

let rsBenches = []
let rsTick = 0
let rsErrorLogged = false

function rsScan(player, level) {
  const px = Math.floor(player.x)
  const py = Math.floor(player.y)
  const pz = Math.floor(player.z)
  const found = []
  let x = 0
  let y = 0
  let z = 0
  for (x = px - RS_RANGE; x <= px + RS_RANGE; x++) {
    for (y = py - RS_RANGE_Y; y <= py + RS_RANGE_Y; y++) {
      for (z = pz - RS_RANGE; z <= pz + RS_RANGE; z++) {
        if (String(level.getBlock(x, y, z).id) === RS_BENCH) found.push([x, y, z])
      }
    }
  }
  return found
}

function rsSpread(size) {
  return (Math.random() - 0.5) * size
}

function rsSparkle(level, bench) {
  const x = bench[0] + 0.5
  const y = bench[1] + RS_STAR_Y
  const z = bench[2] + 0.5
  if (rsTick % RS_GLYPH_TICKS === 0) {
    level.spawnParticles(RS_PARTICLES.ENCHANT, false, x, y, z, rsSpread(2.4), rsSpread(1), rsSpread(2.4), 0, 1)
  }
  if (rsTick % RS_SPARK_TICKS === 0) {
    level.spawnParticles(RS_PARTICLES.END_ROD, false, x + rsSpread(0.9), y + rsSpread(0.5), z + rsSpread(0.9), 0, 0.01, 0, 0, 1)
  }
  if (rsTick % RS_STAR_TICKS === 0) {
    level.spawnParticles(RS_STAR_DUST, false, x + rsSpread(0.3), y + rsSpread(0.5), z + rsSpread(0.3), 0, 0, 0, 0, 1)
  }
  if (rsTick % RS_RING_TICKS === 0) rsRingDust(level, x, y, z)
  if (rsTick % RS_PAGE_TICKS === 0) rsPageDust(level, bench)
}

// One spot runs round the ring, at the ring's own speed and direction.
function rsRingDust(level, x, y, z) {
  const angle = (rsTick % RS_RING_TURN) / RS_RING_TURN * RS_TWO_PI
  level.spawnParticles(RS_RING_DUST, false, x + Math.cos(angle) * RS_RING_RADIUS, y, z + Math.sin(angle) * RS_RING_RADIUS, 0, 0, 0, 0, 1)
}

// The pages take turns.
function rsPageDust(level, bench) {
  const page = RS_PAGES[Math.floor(rsTick / RS_PAGE_TICKS) % RS_PAGES.length]
  level.spawnParticles(page.dust, false, bench[0] + page.x + rsSpread(0.2), bench[1] + page.y + rsSpread(0.2), bench[2] + page.z + rsSpread(0.2), 0, 0, 0, 0, 1)
}

function rsUpdate(event) {
  const player = event.player
  const level = player ? player.level : null
  if (!level) return
  rsTick = rsTick + 1
  if (rsTick % RS_SCAN_TICKS === 0) rsBenches = rsScan(player, level)
  rsBenches.forEach(bench => rsSparkle(level, bench))
}

ClientEvents.tick(event => {
  try {
    rsUpdate(event)
  } catch (e) {
    if (!rsErrorLogged) {
      rsErrorLogged = true
      console.error(`[eg_repair_bench_sparkle] ${e}`)
    }
  }
})
