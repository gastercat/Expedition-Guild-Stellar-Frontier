// Expedition Guild: the button and the looks of 星痕 and 引星
//
// What it is: startup_scripts/eg_star_mark.js.
// The attack button is only taken when an Arcanist holds a guild staff and the
// crosshair is on, or close to, a monster in range. Otherwise it mines and
// hits as always.
// tdStrip and tdMiddle: eg_prowler_turret.js (client scripts share one scope).
//
// Stars, rings and flares are pictures by rena (textures/effect/starmark) that
// turn to the camera. No dark rims under them (Project Maintainer, 2026-12-28).
// They are drawn as the beam of a beacon is: RenderType.beaconBeam(picture, true)
// mixes with what is behind, knows no light and no shade, and leaves no hole in
// what is drawn later (Minecraft 1.20.1).
//
// Sources: KeyMapping#matchesMouse, ClientLevel#entitiesForRendering
// (Minecraft 1.20.1). ClientMagicData.isCasting: eg_broken_staff_model.js.

const SV_MC = Java.loadClass('net.minecraft.client.Minecraft')
const SV_MAGIC = Java.loadClass('io.redspace.ironsspellbooks.player.ClientMagicData')
const SV_STAGE = Java.loadClass('net.minecraftforge.client.event.RenderLevelStageEvent$Stage').AFTER_PARTICLES
const SV_TYPES = Java.loadClass('net.minecraft.client.renderer.RenderType')
const SV_HOSTILE = ['iceandfire:fire_dragon', 'iceandfire:ice_dragon', 'iceandfire:lightning_dragon']
const SV_RING = [0.66, 0.144]                // right and up, a block ahead: where DS_LOOKS.yuheng.mine puts the ring
const SV_GOLD = [1, 0.72, 0.16]
const SV_WHITE = [1, 0.96, 0.85]
const SV_VIOLET = [0.56, 0.6, 1]
const SV_PIECES = 18                // of a thread
const SV_BURST = 12                 // ticks
const SV = global.EG_STARMARK
const svMarks = {}                  // mob id -> { stars, full, at }
const SV_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const svPictures = {}
let svGlows = []                    // [picture, corners, alpha, tint], drawn by svFlush
const svThreads = {}                // player id -> { to, hot, born, heard }
let svBursts = []                   // { p, born }
let svClock = 0
let svHeld = false
let svOff = false

function svTry(run) {
  if (svOff) return null
  try {
    return run()
  } catch (e) {
    svOff = true
    console.error('[eg_star_mark] off: ' + e)
    return null
  }
}

// ---- the button
function svReady(mc) {
  return !!mc.player && !mc.screen && mc.player.isAlive() && !mc.player.isSpectator() && mc.player.stages.has('eg.class.arcanist') &&
    SV.staff(mc.player.getMainHandItem()) > 0 && !SV_MAGIC.isCasting()
}

function svIsPrey(mob) {
  return !mob.isPlayer() && mob.isLiving() && mob.isAlive() && (mob.isMonster() || SV_HOSTILE.indexOf(String(mob.getType())) >= 0)
}

// How far beside the crosshair a monster is, in blocks past its own size, less
// what is forgiven at that distance. Below 0 it can be drawn on.
function svMiss(player, look, mob) {
  const x = mob.getX() - player.getX()
  const y = mob.getY() + mob.getBbHeight() / 2 - player.getEyeY()
  const z = mob.getZ() - player.getZ()
  const ahead = x * look.x() + y * look.y() + z * look.z()
  if (ahead < 0 || x * x + y * y + z * z > SV.range * SV.range) return 1
  const beside = Math.sqrt(Math.max(0, x * x + y * y + z * z - ahead * ahead))
  return beside - Math.max(mob.getBbWidth(), mob.getBbHeight()) / 2 - 0.3 - ahead * 0.04
}

function svPick(mc) {
  const player = mc.player
  const look = player.getLookAngle()
  const all = mc.level.entitiesForRendering().iterator()
  let best = -1
  let least = 0
  while (all.hasNext()) {
    let mob = all.next()
    if (!svIsPrey(mob)) continue
    let miss = svMiss(player, look, mob)
    if (miss >= least || !player.hasLineOfSight(mob)) continue
    least = miss
    best = mob.getId()
  }
  return best
}

function svAsk(mc, id) {
  const mob = id < 0 ? null : mc.level.getEntity(id)
  mc.player.sendData('egsf_star_draw', { to: mob ? mob.getStringUuid() : '' })
}

function svLetGo(mc) {
  svHeld = false
  if (mc.player) svAsk(mc, -1)
}

// True when the press or release is ours. action: 1 down, 0 up.
function svButton(button, action) {
  const mc = SV_MC.getInstance()
  if (!mc.options.keyAttack.matchesMouse(button)) return false
  if (action === 1 && sxIsOut(mc)) return true          // eg_star_mark_blade.js
  if (action === 0) {
    if (!svHeld) return false
    svLetGo(mc)
    return true
  }
  if (action !== 1 || !svReady(mc)) return false
  const id = svPick(mc)
  if (id < 0) return false
  svHeld = true
  svAsk(mc, id)
  return true
}

global.EG_STARMARK_BUTTON = (button, action) => svTry(() => svButton(button, action)) === true

// While it is held: say so, and look for the next one when the thread is gone.
function svHold(mc) {
  if (mc.screen || !mc.player.isAlive()) return svLetGo(mc)
  if (svClock % 5 !== 0 || !svReady(mc)) return
  const mine = svThreads[mc.player.getId()]
  if (mine) svAsk(mc, mine.to)
  else {
    const id = svPick(mc)
    if (id >= 0) svAsk(mc, id)
  }
}

// ---- drawing
// Both kinds of quads share one buffer in the game, so everything is gone through
// twice, and the kind that is not being drawn has no buffer.
function svStrip(at, buffer, a, b, wa, wb, colour, fa, fb, near) {
  if (buffer) tdStrip(at, buffer, a, b, wa, wb, colour, fa, fb, near)
}

// Right and up, seen from the camera, at a point.
function svPlane(at, p) {
  const x = p[0] - at.x
  const z = p[2] - at.z
  const flat = Math.max(0.01, Math.sqrt(x * x + z * z))
  return [-z / flat, x / flat]
}

// ---- pictures
function svPicture(name) {
  if (!svPictures[name]) svPictures[name] = SV_TYPES.beaconBeam(new SV_RL('egsf:textures/effect/starmark/' + name + '.png'), true)
  return svPictures[name]
}

// A picture that faces the camera, 2 * size wide and high. near: below 1 it lies
// in front of what is there. tint: multiplied with the picture; may be left out.
function svGlow(at, name, p, size, alpha, near, tint) {
  if (alpha <= 0.01 || size <= 0) return
  const side = svPlane(at, p)
  const k = near || 1
  const spot = (out, up) => [at.x + (p[0] - at.x + side[0] * out) * k, at.y + (p[1] - at.y + up) * k, at.z + (p[2] - at.z + side[1] * out) * k]
  svGlows.push([name, [spot(-size, -size), spot(size, -size), spot(size, size), spot(-size, size)], Math.min(1, alpha), tint])
}

function svStar(at, p, size, alpha, near, blue) { svGlow(at, blue ? 'star_blue' : 'star', p, size * 1.15, alpha, near) }

// One corner of a picture; the format of a beacon's beam wants all of these.
function svCorner(at, m, buffer, p, u, v, alpha, c) {
  buffer.vertex(m, p[0] - at.x, p[1] - at.y, p[2] - at.z).color(c[0], c[1], c[2], alpha).uv(u, v).uv2(15728880).normal(0, 1, 0).endVertex()
}

const SV_UV = [[0, 1], [1, 1], [1, 0], [0, 0]]
const SV_PLAIN = [1, 1, 1]

// Seen from both sides.
function svCard(at, buffer, corners, uv, alpha, tint) {
  const m = at.pose.last().pose()
  const c = tint || SV_PLAIN
  for (let i = 0; i < 4; i++) svCorner(at, m, buffer, corners[i], uv[i][0], uv[i][1], alpha, c)
  for (let i = 3; i >= 0; i--) svCorner(at, m, buffer, corners[i], uv[i][0], uv[i][1], alpha, c)
}

// The rings first, the stars last.
function svFlush(at, buffers) {
  if (svGlows.length === 0) return
  const all = svGlows
  svGlows = []
  ;['ring', 'ring_white', 'flare', 'flare_white', 'star_blue', 'star'].forEach(name => {
    const mine = all.filter(g => g[0] === name)
    if (mine.length === 0) return
    const buffer = buffers.getBuffer(svPicture(name))
    mine.forEach(g => svCard(at, buffer, g[1], SV_UV, g[2], g[3]))
    buffers.endBatch(svPicture(name))
  })
}

// ---- stars, thread, burst
function svDrawMark(at, id, partial) {
  const mark = svMarks[id]
  const mob = at.level.getEntity(Number(id))
  if (!mob || mark.stars < 1) return
  const where = mob.getPosition(partial)
  const size = Math.min(0.9, 0.2 + mob.getBbWidth() * 0.06 + Math.sqrt(mob.distanceToSqr(SV_MC.getInstance().player)) * 0.008)
  const mid = [where.x(), where.y() + mob.getBbHeight() + 0.55 + size, where.z()]
  const side = svPlane(at, mid)
  const pulse = mark.full ? 0.85 + 0.15 * Math.sin((svClock + partial) * 0.5) : 0.9
  for (let i = 0; i < SV.max; i++) {
    let out = (i - (SV.max - 1) / 2) * size * 2
    let p = [mid[0] + side[0] * out, mid[1] - Math.abs(out) * 0.18, mid[2] + side[1] * out]
    let lit = i < mark.stars
    let pop = i === mark.stars - 1 ? 1 + Math.max(0, 1 - (svClock + partial - mark.at) / 6) : 1
    svStar(at, p, size * (lit ? pop * 1.15 : 0.5), lit ? pulse : 0.4, 1, !lit)
  }
}

// The end of the staff, about: in front of the hand.
function svHand(player, partial) {
  const eye = player.getEyePosition(partial)
  const look = player.getViewVector(partial)
  const flat = Math.max(0.01, Math.sqrt(look.x() * look.x() + look.z() * look.z()))
  return [eye.x() + look.x() * 0.9 - look.z() / flat * 0.42, eye.y() + look.y() * 0.9 - 0.22, eye.z() + look.z() * 0.9 + look.x() / flat * 0.42]
}

// The middle of the ring of 玉衡: the thread goes through it. In one's own eyes it is where the ring is seen, whatever the
// field of view is (the hand is always drawn with 70 degrees).
function svRing(player, partial) {
  const mc = SV_MC.getInstance()
  const at = player.getPosition(partial)
  const turn = player.getViewYRot(partial) * 0.0174533
  const right = [-Math.cos(turn), -Math.sin(turn)]
  const side = String(player.getMainArm()) === 'LEFT' ? -1 : 1
  if (player !== mc.player || !mc.options.getCameraType().isFirstPerson()) return [at.x() - right[0] * 0.2 * side - Math.sin(turn) * 0.6, at.y() + player.getBbHeight() + 0.53, at.z() - right[1] * 0.2 * side + Math.cos(turn) * 0.6]
  const look = player.getViewVector(partial)
  const flat = Math.max(0.01, Math.sqrt(look.x() * look.x() + look.z() * look.z()))
  const up = [-look.x() * look.y() / flat, flat, -look.z() * look.y() / flat]
  const wide = Math.tan(mc.options.fov().get() * 0.00872665) / 0.7002
  const eye = player.getEyePosition(partial)
  return [eye.x() + look.x() + (right[0] * SV_RING[0] * side + up[0] * SV_RING[1]) * wide, eye.y() + look.y() + up[1] * SV_RING[1] * wide, eye.z() + look.z() + (right[1] * SV_RING[0] * side + up[2] * SV_RING[1]) * wide]
}

function svAlong(from, to, t, bow) {
  return [from[0] + (to[0] - from[0]) * t, from[1] + (to[1] - from[1]) * t + bow * 4 * t * (1 - t), from[2] + (to[2] - from[2]) * t]
}

// Thinner close to the camera, or the near end would fill the screen.
function svThin(at, p) {
  const x = p[0] - at.x
  const y = p[1] - at.y
  const z = p[2] - at.z
  return Math.min(1, Math.sqrt(x * x + y * y + z * z) / 6)
}

// Two strands wind round the line; sparks run along it to the staff. The colours
// go into flat, mixed with what is behind them; only the core glows.
function svDrawThread(at, flat, buffer, id, partial) {
  const thread = svThreads[id]
  const player = at.level.getEntity(Number(id))
  const to = tdMiddle(thread.to, partial)
  if (!player || !to) return
  const staff = player.getMainHandItem()
  const ring = dsNameOf(staff) === 'yuheng'
  const from = ring ? svRing(player, partial) : svHand(player, partial)
  const time = svClock + partial
  const grown = Math.min(1, (time - thread.born) / 4)
  const side = svPlane(at, svAlong(from, to, 0.5, 0))
  const wide = thread.hot ? 1 : 0.45
  const tone = ring ? DS_TONES[global.EG_STAFF_LIGHT(staff)][1] : null        // the colour of its ring
  for (let strand = 0; strand < 2; strand++) {
    let last = null
    for (let i = 0; i <= SV_PIECES; i++) {
      let t = i / SV_PIECES * grown
      let turn = t * 14 + time * 0.55 + strand * 3.14159
      let p = svAlong(from, to, t, 0)
      let thin = svThin(at, p)
      let far = Math.min(1, t * 6) * Math.min(1, (1 - t) * 6) * 0.2 * wide * thin
      p[0] += side[0] * Math.cos(turn) * far
      p[1] += Math.sin(turn) * far
      p[2] += side[1] * Math.cos(turn) * far
      if (last) svStrip(at, flat, last, p, 0.04 * wide * thin, 0.04 * wide * thin, strand === 0 ? tone || SV_GOLD : SV_VIOLET, 0.95 * wide, 0.95 * wide, 1)
      last = p
    }
  }
  const end = svAlong(from, to, grown, 0)
  const a = svThin(at, from) * wide
  const b = svThin(at, end) * wide
  svStrip(at, flat, from, end, 0.1 * a, 0.1 * b, tone || SV_VIOLET, 0.3 * wide, 0.3 * wide, 1)
  svStrip(at, buffer, from, end, 0.02 * a, 0.02 * b, SV_WHITE, 0.8 * wide, 0.8 * wide, 0.99)
  if (grown < 1 || !flat) return
  for (let i = 0; i < 4; i++) {
    let p = svAlong(from, to, 1 - (time * 0.05 + i / 4) % 1, 0)
    svStar(at, p, 0.3 * wide * svThin(at, p), wide, 1, false)
  }
  svGlow(at, 'flare', to, (0.7 + 0.12 * Math.sin(time)) * wide, 0.9 * wide, 0.95)
}

function svDrawBurst(at, one, partial) {
  const t = (svClock + partial - one.born) / SV_BURST
  if (t >= 1) return
  const out = 1 - (1 - t) * (1 - t)
  const side = svPlane(at, one.p)
  svGlow(at, 'ring', one.p, 0.6 + out * 2.6, 1 - t, 0.95)
  svGlow(at, 'flare', one.p, 2.4 * (1 - 0.6 * t), (1 - t) * (1 - t), 0.94)
  for (let i = 0; i < 5; i++) {
    let a = i * 1.25664 + 0.6
    let r = out * 2.8
    svStar(at, [one.p[0] + side[0] * Math.cos(a) * r, one.p[1] + Math.sin(a) * r, one.p[2] + side[1] * Math.cos(a) * r], 0.45 * (1 - t), 1 - t, 0.95, i % 2 === 0)
  }
}

function svDraw(event) {
  const mc = SV_MC.getInstance()
  const marks = Object.keys(svMarks)
  const threads = Object.keys(svThreads)
  if (!mc.level || marks.length + threads.length + svBursts.length === 0) return
  const partial = event.getPartialTick()
  const eye = event.getCamera().getPosition()
  const buffers = mc.renderBuffers().bufferSource()
  const at = { pose: event.getPoseStack(), level: mc.level, x: eye.x(), y: eye.y(), z: eye.z() }
  // mixed with what is behind it, not added to it: gold stays gold before the sky
  const flat = buffers.getBuffer(SV_TYPES.debugQuads())
  marks.forEach(id => svDrawMark(at, id, partial))
  threads.forEach(id => svDrawThread(at, flat, null, id, partial))
  buffers.endBatch(SV_TYPES.debugQuads())
  const buffer = buffers.getBuffer(SV_TYPES.lightning())
  threads.forEach(id => svDrawThread(at, null, buffer, id, partial))
  buffers.endBatch(SV_TYPES.lightning())
  svBursts.forEach(one => svDrawBurst(at, one, partial))
  svFlush(at, buffers)
}

global.EG_STARMARK_DRAW = event => { if (SV_STAGE.equals(event.getStage())) svTry(() => svDraw(event)) }

// ---- news and time
function svNews(data) {
  const op = String(data.getString('op'))
  const to = data.getInt('to')
  const from = data.getInt('from')
  if (op === 'mark') {
    if (data.getInt('stars') < 1 && !data.getBoolean('full')) delete svMarks[to]
    else svMarks[to] = { stars: data.getInt('stars'), full: data.getBoolean('full'), at: svClock }
  }
  if (op === 'thread') {
    const old = svThreads[from]
    svThreads[from] = { to: to, hot: data.getBoolean('hot'), born: old && old.to === to ? old.born : svClock, heard: svClock }
  }
  if (op === 'off') delete svThreads[from]
  if (op === 'burst') {
    const p = tdMiddle(to, 1)
    if (p) svBursts.push({ p: p, born: svClock })
  }
}

function svTick(mc) {
  svClock++
  if (svHeld) svHold(mc)
  svBursts = svBursts.filter(one => svClock - one.born < SV_BURST)
  Object.keys(svThreads).forEach(id => { if (svClock - svThreads[id].heard > 30) delete svThreads[id] })
  // The server says when stars are gone. A full five says nothing new for as long
  // as it is fed, so this only clears up after monsters that are not here any more.
  if (svClock % 20 === 0) Object.keys(svMarks).forEach(id => { if (svClock - svMarks[id].at > 400 && !mc.level.getEntity(Number(id))) delete svMarks[id] })
}

NetworkEvents.dataReceived('egsf_star', event => svTry(() => svNews(event.data)))

ClientEvents.tick(event => { if (event.player && event.player.level) svTry(() => svTick(SV_MC.getInstance())) })
