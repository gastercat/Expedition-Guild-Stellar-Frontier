// Expedition Guild: 璇璣 by the shoulder, its star cores and the small black holes, as they are seen
//
// Rules: startup_scripts/eg_star_codex.js and server_scripts/eg_star_codex.js, which sends egsf_codex: a core leaves, where
// it is now, it is gone, a hole opens, it bursts.
// - 璇璣 is worked out here in every frame, never sent: its place against its holder follows softly, so it does not stutter
//   whatever the server does (probed 2027-01-02: 0.006 blocks from frame to frame at a run). It hangs by the left shoulder,
//   the side of the book; for oneself in first person at the left edge of the view.
// - A core is drawn a twentieth of a second behind what the server says, on its way from the last place to the next.
// - Its rings are parts of 玉衡 (scripts/art/build_yuheng_staff.py), and all its light has the colour that is in the ring
//   of 玉衡. The pictures (textures/effect/codex) are rena's, nearly white, so that they can be dyed.
//
// Helpers: suView, SU_... (eg_soul_lantern.js), dsPart, dsShine (eg_arcanist_staff_model.js), bmAt (eg_broken_staff_model.js).

const CV = global.EG_CODEX
const CV_RINGS = [['outer', 72, 0, 20], ['middle', 24, 34, -31], ['inner', -58, -20, 44]]       // part, how it lies: round x, then z; degrees a second
const CV_SIZE = 1.15
const cvStates = {}                     // entity id -> { off: [x, y, z], last, kick, vx, vz }
const cvCores = {}                      // key -> { was, p, at }
const cvHoles = {}                      // key -> { p, born }
let cvBursts = []                       // { p, born }
let cvLayers = null
let cvSaid = 0

function cvTry(run) {
  try {
    run()
  } catch (e) {
    if (cvSaid++ < 5) console.error('[eg_star_codex] ' + e)
  }
}

// Where it wants to be, seen from the holder's feet.
function cvWish(entity, mine, partial) {
  const turn = (mine ? entity.getViewYRot(partial) : entity.yBodyRotO + (entity.yBodyRot - entity.yBodyRotO) * partial) * 0.0174533
  const bob = Math.sin(Date.now() * 0.0021) * 0.05
  if (!mine) return [Math.cos(turn) * 1.05 + Math.sin(turn) * 0.1, entity.getBbHeight() * 1.02 + bob, Math.sin(turn) * 1.05 - Math.cos(turn) * 0.1]
  const look = entity.getViewVector(partial)
  const flat = Math.max(0.05, Math.sqrt(look.x() * look.x() + look.z() * look.z()))
  const up = [-look.x() * look.y() / flat, flat, -look.z() * look.y() / flat]
  const left = [Math.cos(turn), 0, Math.sin(turn)]
  return [0, 1, 2].map(i => [look.x(), look.y(), look.z()][i] * 1.15 + left[i] * 1.12 - up[i] * (0.18 - bob * 0.5) + (i === 1 ? entity.getEyeHeight() : 0))
}

function cvState(entity, mine, partial, now) {
  const id = entity.getId()
  const wish = cvWish(entity, mine, partial)
  const st = cvStates[id] || { off: wish, last: now, kick: 0, mine: mine }
  const dt = Math.min(100, now - st.last)
  const k = st.mine === mine ? 1 - Math.exp(-dt / (mine ? 55 : 110)) : 1
  cvStates[id] = st
  st.mine = mine
  st.last = now
  st.off = st.off.map((v, i) => v + (wish[i] - v) * k)
  return st
}

function cvPlace(entity, st, partial) {
  const at = entity.getPosition(partial)
  return [at.x() + st.off[0], at.y() + st.off[1], at.z() + st.off[2]]
}

function cvRing(at, ring, now, k) {
  at.pose.pushPose()
  at.pose.mulPose(BM_AXIS.YP.rotationDegrees((ring[3] * now / 1000 % 360) * (1 - k)))
  at.pose.mulPose(BM_AXIS.XP.rotationDegrees(ring[1] * (1 - k)))
  at.pose.mulPose(BM_AXIS.ZP.rotationDegrees(ring[2] * (1 - k)))
  dsPart(at, 'yuheng', ring[0], null)
  at.pose.popPose()
}

function cvRings(mc, event, entity, mine, now) {
  const partial = event.getPartialTick()
  const st = cvState(entity, mine, partial, now)
  const p = cvPlace(entity, st, partial)
  const eye = event.getCamera().getPosition()
  const pose = event.getPoseStack()
  const light = global.EG_STAFF_LIGHT(entity.getMainHandItem()) || 'starfall'
  const k = Math.max(0, 1 - (now - st.kick) / 420)                       // the rings fall into line as a core leaves
  const size = CV_SIZE * (mine ? 0.62 : 1) * (1 + 0.15 * k)
  pose.pushPose()
  pose.translate(p[0] - eye.x(), p[1] - eye.y(), p[2] - eye.z())
  pose.mulPose(BM_AXIS.YP.rotationDegrees(-entity.getViewYRot(partial)))
  pose.scale(size, size, size)
  const at = bmAt(pose, mc.renderBuffers().bufferSource(), 15728880)
  CV_RINGS.forEach(ring => cvRing(at, ring, now, k))
  at.buffers.endBatch()
  pose.popPose()
  cvView(event, mc, now, view => {
    cvPicture(view, cvLayers.dark_star, p, 0.11 * size, 0, 1, light)
    if (k > 0) cvPicture(view, cvLayers.burst, p, (0.1 + 0.25 * (1 - k)) * size, 0, k, light)
  })
}

// ---- pictures that face the eye
function cvView(event, mc, now, draw) {
  if (!cvLayers) cvLayers = { core: cvLayer('core'), hole: cvLayer('hole'), burst: cvLayer('burst'), dark_star: cvLayer('dark_star') }
  const eye = event.getCamera().getPosition()
  const m = event.getPoseStack().last().pose()
  draw({ x: eye.x(), y: eye.y(), z: eye.z(), at: now, buffers: mc.renderBuffers().bufferSource(), m: [m.m00(), m.m10(), m.m20(), m.m01(), m.m11(), m.m21(), m.m02(), m.m12(), m.m22()] })
}

// Its tail is on the left of the picture: turned so that it points back along the way it came.
function cvCore(view, core, now) {
  const a = suView(view, core.was)
  const b = suView(view, core.p)
  cvPicture(view, cvLayers.core, cvOnWay(core, now), 0.55, Math.atan2(a[1] - b[1], b[0] - a[0]), 1, core.light)
}

function cvLayer(name) { return SU_TYPES.entityTranslucentEmissive(new SU_RL('egsf:textures/effect/codex/' + name + '.png')) }

function cvPicture(view, layer, place, size, turn, alpha, tone) {
  const c = DS_TONES[tone][1]
  const p = suView(view, place)
  const x = Math.sin(turn) * size
  const y = Math.cos(turn) * size
  const buffer = view.buffers.getBuffer(layer)
  const corner = (dx, dy, u, v) => buffer.vertex(p[0] + dx, p[1] + dy, p[2], c[0], c[1], c[2], alpha, u, v, 655360, 15728880, 0, 1, 0)
  corner(x - y, y + x, 0, 0)
  corner(-x - y, -y + x, 0, 1)
  corner(-x + y, -y - x, 1, 1)
  corner(x + y, y - x, 1, 0)
  view.buffers.endBatch(layer)
}

function cvOnWay(core, now) {
  const t = Math.min(1, (now - core.at) / 50)
  return [0, 1, 2].map(i => core.was[i] + (core.p[i] - core.was[i]) * t)
}

function cvHole(view, hole) {
  const t = (view.at - hole.born) / 50
  if (t > CV.hold + 20) return
  cvPicture(view, cvLayers.hole, hole.p, 1.5 * Math.min(1, t / 5) * (1 + 0.05 * Math.sin(t)), -t * 0.35, 1, hole.light)
}

function cvBurst(view, burst) {
  const t = (view.at - burst.born) / 420
  if (t < 1) cvPicture(view, cvLayers.burst, burst.p, 0.8 + t * 3, 0, 1 - t, burst.light)
}

// Only an Arcanist has the rings. A client knows no stages but its own, so of others the book has to do.
function cvHas(mc, player) { return CV.is(player.getOffhandItem()) && (player !== mc.player || mc.player.stages.has('eg.class.arcanist')) }

function cvDraw(event) {
  if (!SU_STAGE.equals(event.getStage())) return
  const mc = SU_MC.getInstance()
  if (!mc.level || !mc.player) return
  const now = Date.now()
  const first = mc.options.getCameraType().isFirstPerson()
  mc.level.getPlayers().forEach(player => {
    if (cvHas(mc, player) && !player.isInvisible() && !player.isSpectator()) cvRings(mc, event, player, first && player === mc.player, now)
  })
  if (Object.keys(cvCores).length + Object.keys(cvHoles).length + cvBursts.length === 0) return
  cvView(event, mc, now, view => {
    Object.keys(cvHoles).forEach(key => cvHole(view, cvHoles[key]))
    Object.keys(cvCores).forEach(key => cvCore(view, cvCores[key], now))
    cvBursts.forEach(burst => cvBurst(view, burst))
  })
}

// ---- news
// It leaves from where the rings are seen, not from where the server thinks.
function cvLeaves(data, p, now) {
  const by = suEntity(data.getInt('by'))
  const st = by ? cvStates[by.getId()] : null
  if (st) st.kick = now
  return { was: st ? cvPlace(by, st, 1) : p, p: p, at: now, light: String(data.getString('light')) }
}

function cvNews(data) {
  const op = String(data.getString('op'))
  const key = String(data.getInt('key'))
  const p = [data.getDouble('x'), data.getDouble('y'), data.getDouble('z')]
  const now = Date.now()
  if (op === 'core') cvCores[key] = cvLeaves(data, p, now)
  if (op === 'move' && cvCores[key]) cvCores[key] = { was: cvOnWay(cvCores[key], now), p: p, at: now, light: cvCores[key].light }
  if (op === 'gone') delete cvCores[key]
  if (op === 'hole') cvHoles[key] = { p: p, born: now, light: String(data.getString('light')) }
  if (op === 'burst' && cvHoles[key]) {
    cvBursts.push({ p: cvHoles[key].p, born: now, light: cvHoles[key].light })
    delete cvHoles[key]
  }
}

// What was never said to be gone: the player left, or the world.
function cvForget() {
  const now = Date.now()
  cvBursts = cvBursts.filter(burst => now - burst.born < 420)
  Object.keys(cvCores).forEach(key => { if (now - cvCores[key].at > 1000) delete cvCores[key] })
  Object.keys(cvHoles).forEach(key => { if (now - cvHoles[key].born > 4000) delete cvHoles[key] })
  Object.keys(cvStates).forEach(id => { if (now - cvStates[id].last > 5000) delete cvStates[id] })
}

NetworkEvents.dataReceived('egsf_codex', event => cvTry(() => cvNews(event.data)))
ClientEvents.tick(event => cvTry(() => cvForget()))
global.EG_CODEX_DRAW = event => cvTry(() => cvDraw(event))

ItemEvents.tooltip(event => {
  event.addAdvanced(CV.book, (stack, advanced, text) => {
    if (!CV.is(stack)) return
    text.add(1, Text.gold('拿在副手：').append(Text.gray('璇璣飄在左肩，施法時射出星核')))
    text.add(2, Text.gold('星核：').append(Text.gray('自己找怪，命中後塌成小黑洞，把小怪吸在一起再炸開')))
  })
})
