// Expedition Guild: the slashes of 晨昏絕響
//
// docs/design/11_EGSF_Guild_Arsenal.md, 「晨昏絕響」.
// Only what is seen: the damage and its ticks are the server's
// (eg_vanguard_forms_skills.js), so every client near draws for itself.
// - egsf_triform_skill (the same message that starts the move in
//   eg_vanguard_forms_pose.js): from then on each cut of global.EG_STAR leaves
//   a slash where the blade goes, gold for the right hand, violet for the left.
//   It stays where it was cut when the player walks on.
// - egsf_star_hit: a thin line across each mob that was hit.
// The strips and the pictures: scripts/art/build_star_slash.py.
//
// RenderType.eyes: full bright, added to what is behind it, black shows
// nothing, no depth written; one side only, so each strip is drawn both ways.
// VertexConsumer.vertex with everything in one call is there for speed: a call
// into Java for each vertex, not seven. The points are turned into view space
// here, for the same reason.
//
// Sources: RenderLevelStageEvent (forge 47.4.10, javap; hook in
// startup_scripts/eg_vanguard_forms_star.js). RenderType.eyes, vertex(x, y, z,
// r, g, b, a, u, v, overlay, light, nx, ny, nz), renderBuffers().bufferSource()
// and endBatch are vanilla 1.20.1 (javap on the client jar). First use of all
// of them here: confirm in game. Particles: eg_repair_bench_sparkle.js.
// An error switches the slashes off for the session, the move goes on.

const SL_MINECRAFT = Java.loadClass('net.minecraft.client.Minecraft')
const SL_TYPES = Java.loadClass('net.minecraft.client.renderer.RenderType')
const SL_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const SL_STAGE = Java.loadClass('net.minecraftforge.client.event.RenderLevelStageEvent$Stage').AFTER_PARTICLES
const SL_FADE = Java.loadClass('net.minecraft.core.particles.DustColorTransitionOptions')
const SL_COLOUR = Java.loadClass('org.joml.Vector3f')
const SL_WEAPON = 'egsf:triform_twin'
// Of the textures: see WIDE, VARIANTS, FRAMES and PER_TICK in the art script.
const SL_VARIANTS = 4
const SL_FRAMES = 20
const SL_PER_TICK = 4
const SL_SAMPLES = 13
const SL_LIFE = 5                 // ticks
const SL_OWN_LIGHT = 0.62         // in first person, to see the enemy through it
const SL_LINE_LIFE = 3
const SL_LINE = { long: 0.95, thick: 0.055, lastLong: 1.7, lastThick: 0.1 }
const SL_LIGHT = 15728880         // LightTexture.FULL_BRIGHT
const SL_OVERLAY = 655360         // OverlayTexture.NO_OVERLAY
const SL_SPARKS = [
  new SL_FADE(new SL_COLOUR(1, 0.97, 0.75), new SL_COLOUR(0.9, 0.5, 0.12), 0.45),
  new SL_FADE(new SL_COLOUR(0.95, 0.85, 1), new SL_COLOUR(0.42, 0.2, 0.9), 0.45)
]

let slClock = 0
let slCasts = []                  // { id, start, next }
let slArcs = []                   // { at: world points, hand, variant, born, own }
let slLines = []                  // { x, y, z, hand, born, last, tilt }
let slLayers = null
let slOff = false

function slTry(action) {
  if (slOff) return
  try {
    action()
  } catch (e) {
    slOff = true
    slCasts = []
    slArcs = []
    slLines = []
    console.error(`[eg_vanguard_forms_slash] slashes off: ${e}`)
  }
}

// ---- which cut is when
function slHolds(caster) {
  return caster && caster.isAlive() && String(caster.getMainHandItem().getId()) === SL_WEAPON
}

function slTick(player) {
  slClock++
  slArcs = slArcs.filter(arc => slClock - arc.born < SL_LIFE)
  slLines = slLines.filter(line => slClock - line.born < SL_LINE_LIFE)
  if (slCasts.length === 0) return
  const hits = global.EG_STAR.hits
  slCasts = slCasts.filter(cast => {
    const caster = player.level.getEntity(cast.id)
    if (!slHolds(caster)) return false
    while (cast.next < hits.length && slClock - cast.start >= hits[cast.next] - 1) {
      slCut(player, caster, cast)
      cast.next++
    }
    return cast.next < hits.length
  })
}

// The strip of ground under the cut, from where the player is right now. The
// body's yaw, not the head's: the blades are drawn on the body.
function slCut(player, caster, cast) {
  const line = global.EG_STAR_ARCS[cast.next]
  const body = Number(caster.yBodyRot)
  const yaw = (isNaN(body) ? Number(caster.getYaw()) : body) * 0.017453292
  const sin = Math.sin(yaw)
  const cos = Math.cos(yaw)
  const low = caster.isCrouching() ? 0.125 : 0
  const x = caster.getX()
  const y = caster.getY() - low
  const z = caster.getZ()
  const at = []
  for (let i = 0; i < line.length; i += 3) {
    at.push(x - cos * line[i] - sin * line[i + 2], y + line[i + 1], z - sin * line[i] + cos * line[i + 2])
  }
  const hand = cast.next % 2
  slArcs.push({ at: at, hand: hand, variant: (cast.next >> 1) % SL_VARIANTS, born: cast.start + global.EG_STAR.hits[cast.next] - 1, own: cast.id === player.getId() })
  slSparks(player.level, at, hand)
}

// Off the outer edge, the way the blade goes.
function slSparks(level, at, hand) {
  for (let i = 4; i < SL_SAMPLES - 1; i += 3) {
    let p = i * 6 + 3
    level.spawnParticles(SL_SPARKS[hand], false, at[p], at[p + 1], at[p + 2], at[p + 6] - at[p], at[p + 7] - at[p + 1], at[p + 8] - at[p + 2], 0, 3)
  }
}

// ---- drawing
function slDraw(event) {
  const minecraft = SL_MINECRAFT.getInstance()
  if (!slLayers) slLayers = ['dawn', 'dusk'].map(name => SL_TYPES.eyes(new SL_RL(`egsf:textures/effect/star_slash_${name}.png`)))
  const eye = event.getCamera().getPosition()
  const pose = event.getPoseStack().last().pose()
  const view = {
    x: eye.x(), y: eye.y(), z: eye.z(),
    m: [pose.m00(), pose.m10(), pose.m20(), pose.m01(), pose.m11(), pose.m21(), pose.m02(), pose.m12(), pose.m22()],
    now: slClock + event.getPartialTick(),
    first: minecraft.options.getCameraType().isFirstPerson()
  }
  const buffers = minecraft.renderBuffers().bufferSource()
  for (let hand = 0; hand < 2; hand++) {
    let buffer = null
    slArcs.forEach(arc => {
      if (arc.hand !== hand) return
      if (!buffer) buffer = buffers.getBuffer(slLayers[hand])
      slStrip(buffer, view, arc)
    })
    slLines.forEach(line => {
      if (line.hand !== hand) return
      if (!buffer) buffer = buffers.getBuffer(slLayers[hand])
      slLine(buffer, view, line)
    })
    if (buffer) buffers.endBatch(slLayers[hand])
  }
}

function slView(view, x, y, z) {
  const dx = x - view.x
  const dy = y - view.y
  const dz = z - view.z
  const m = view.m
  return [m[0] * dx + m[1] * dy + m[2] * dz, m[3] * dx + m[4] * dy + m[5] * dz, m[6] * dx + m[7] * dy + m[8] * dz]
}

function slVertex(buffer, p, light, u, v) {
  buffer.vertex(p[0], p[1], p[2], light, light, light, 1, u, v, SL_OVERLAY, SL_LIGHT, 0, 1, 0)
}

function slStrip(buffer, view, arc) {
  const age = view.now - arc.born
  if (age < 0 || age >= SL_LIFE) return
  const light = arc.own && view.first ? SL_OWN_LIGHT : 1
  const row = Math.min(SL_FRAMES - 1, Math.floor(age * SL_PER_TICK))
  const top = (row + 0.02) / (SL_FRAMES + 1)
  const bottom = (row + 0.98) / (SL_FRAMES + 1)
  const points = []
  for (let i = 0; i < arc.at.length; i += 3) points.push(slView(view, arc.at[i], arc.at[i + 1], arc.at[i + 2]))
  for (let i = 0; i < SL_SAMPLES - 1; i++) {
    let left = (arc.variant + 0.002 + 0.996 * i / (SL_SAMPLES - 1)) / SL_VARIANTS
    let right = (arc.variant + 0.002 + 0.996 * (i + 1) / (SL_SAMPLES - 1)) / SL_VARIANTS
    let a = points[i * 2]
    let b = points[i * 2 + 1]
    let c = points[i * 2 + 3]
    let d = points[i * 2 + 2]
    slVertex(buffer, a, light, left, top)
    slVertex(buffer, b, light, left, bottom)
    slVertex(buffer, c, light, right, bottom)
    slVertex(buffer, d, light, right, top)
    slVertex(buffer, d, light, right, top)
    slVertex(buffer, c, light, right, bottom)
    slVertex(buffer, b, light, left, bottom)
    slVertex(buffer, a, light, left, top)
  }
}

// Flat to the screen, a little before the mob: long and thin, gone at once.
function slLine(buffer, view, line) {
  const age = view.now - line.born
  if (age < 0 || age >= SL_LINE_LIFE) return
  const at = slView(view, line.x, line.y, line.z)
  const long = (line.last ? SL_LINE.lastLong : SL_LINE.long) * (1 - Math.exp(-age * 2.5))
  const thick = (line.last ? SL_LINE.lastThick : SL_LINE.thick) * (1 - age / SL_LINE_LIFE)
  slDiamond(buffer, at, line.tilt, long, thick, 0.75)
  slDiamond(buffer, at, line.tilt, long * 0.8, thick * 0.5, 0.25)
}

function slDiamond(buffer, at, tilt, long, thick, u) {
  const cos = Math.cos(tilt)
  const sin = Math.sin(tilt)
  const v = (SL_FRAMES + 0.5) / (SL_FRAMES + 1)
  const z = at[2] + 0.45
  slVertex(buffer, [at[0] - cos * long, at[1] - sin * long, z], 1, u, v)
  slVertex(buffer, [at[0] + sin * thick, at[1] - cos * thick, z], 1, u, v)
  slVertex(buffer, [at[0] + cos * long, at[1] + sin * long, z], 1, u, v)
  slVertex(buffer, [at[0] - sin * thick, at[1] + cos * thick, z], 1, u, v)
}

// ---- hooks
global.EG_SLASH_DRAW = event => {
  if (slOff || slArcs.length + slLines.length === 0 || !SL_STAGE.equals(event.getStage())) return
  slTry(() => slDraw(event))
}

ClientEvents.tick(event => {
  if (event.player && event.player.level) slTry(() => slTick(event.player))
})

NetworkEvents.dataReceived('egsf_triform_skill', event => {
  if (String(event.data.getString('skill')) !== 'starburst') return
  slTry(() => {
    const id = event.data.getInt('id')
    slCasts = slCasts.filter(cast => cast.id !== id)
    slCasts.push({ id: id, start: slClock, next: 0 })
  })
})

// at: x, y, z of each mob, one after the other
NetworkEvents.dataReceived('egsf_star_hit', event => {
  slTry(() => {
    const cut = event.data.getInt('cut')
    const at = String(event.data.getString('at')).split(',').map(n => Number(n))
    for (let i = 0; i + 2 < at.length; i += 3) {
      slLines.push({ x: at[i], y: at[i + 1], z: at[i + 2], hand: cut % 2, born: slClock, last: cut === global.EG_STAR.hits.length - 1, tilt: (cut % 2 === 0 ? 1 : -1) * (cut >= 10 && cut < 14 ? 0.12 : 0.75) })
    }
  })
})
