// Expedition Guild: the looks of 星墜 (星殞) and 接力星 (月祈)
//
// Rules: server_scripts/eg_ch6_staff_skills.js. Drawing helpers (sv..., sx..., td...)
// are those of eg_star_mark.js, eg_star_mark_blade.js and eg_prowler_turret.js;
// client scripts share one scope. The pictures are rena's (svGlow). No dark rims.
//
// - 星墜: a violet star with a tail comes down aslant, then two rings and dust.
// - 接力星: a silver star over the heart of the monster, larger and quieter than the
//   stars of 星痕 over its head, with a ring that closes as its time runs out. Taken,
//   it breaks, and a spark runs to whoever took it.
// - The eight beads of 月祈 show how long its skill still rests (dsBeads).

const C6V = global.EG_STARMARK.staffs
const C6_VIOLET = [0.92, 0.62, 1]
const C6_TAIL = [0.78, 0.42, 1]
const C6_SILVER = [0.86, 0.92, 1]
const C6_LAND = 18                      // ticks
const C6_BREAK = 9
let c6Meteors = []                      // { to, p, born, from }
let c6Landed = []                       // { p, born, dust }
let c6Breaks = []                       // { p, by, born }
const c6Stars = {}                      // mob id -> born
const c6Rest = {}                       // player id -> [from, until], milliseconds

function c6Beads(id) {
  const rest = c6Rest[id]
  if (!rest) return 8
  return Math.max(0, Math.min(8, Math.floor(8 * (Date.now() - rest[0]) / (rest[1] - rest[0]))))
}

function c6DrawMeteor(at, flat, one, partial) {
  one.p = tdMiddle(one.to, partial) || one.p
  if (!one.p) return
  const t = Math.min(1, (svClock + partial - one.born) / C6V.fall)
  const where = k => [0, 1, 2].map(i => one.p[i] + one.from[i] * (1 - k * k))
  const p = where(t)
  svStrip(at, flat, where(Math.max(0, t - 0.32)), p, 0, 0.34, C6_TAIL, 0, 0.75, 1)
  svStrip(at, flat, where(Math.max(0, t - 0.2)), p, 0, 0.13, [1, 0.94, 1], 0, 0.95, 0.998)
  svGlow(at, 'flare_white', p, 1.5, 1, 0.99, C6_VIOLET)
  svGlow(at, 'star_blue', p, 1.1, 1, 0.98, C6_VIOLET)
}

function c6DrawLanded(at, flat, one, partial) {
  const age = svClock + partial - one.born
  const t = age / C6_LAND
  if (t < 0 || t >= 1) return
  const out = 1 - Math.pow(1 - t, 3)
  sxDrawWave(at, flat, [one.p[0], one.p[1] - one.high * 0.5 + 0.15, one.p[2]], C6V.reach * out, 1.1 * (1 - t), 0.7 * (1 - t))
  svGlow(at, 'ring_white', one.p, 2.6 * out, 1 - t * 1.5, 0.9, C6_VIOLET)
  if (age < 7) svGlow(at, 'flare_white', one.p, 2.8 * (1 - age / 16), 1 - age / 7, 0.88, C6_VIOLET)
  one.dust.forEach(d => {
    svGlow(at, 'star_blue', [one.p[0] + d.way[0] * out, one.p[1] + d.way[1] * out - 1.3 * t * t, one.p[2] + d.way[2] * out], d.size * 1.15 * (1 - t * t), 1 - t * t, 0.9, d.blue ? null : C6_VIOLET)
  })
}

function c6DrawSilver(at, id, partial) {
  const p = tdMiddle(Number(id), partial)
  const mob = at.level.getEntity(Number(id))
  if (!p || !mob) return
  const age = svClock + partial - c6Stars[id]
  const near = sxNear(at, p, mob.getBbWidth())
  const size = Math.min(1.7, 0.75 + mob.getBbWidth() * 0.25)
  const come = flSpring(age, 0, 7)
  svGlow(at, 'star_blue', p, size * come * (1 + 0.08 * Math.sin(age * 0.5)), 1, near * 0.99, C6_SILVER)
  svGlow(at, 'ring_white', p, size * (0.75 + 1.1 * Math.max(0, 1 - age / C6V.silver)) * come, 0.75, near, C6_SILVER)
}

function c6DrawBreak(at, flat, one, partial) {
  const t = (svClock + partial - one.born) / C6_BREAK
  if (t < 0 || t >= 1) return
  svGlow(at, 'flare_white', one.p, 1.8 * (1 - 0.5 * t), 1 - t, 0.9, C6_SILVER)
  svGlow(at, 'ring_white', one.p, 0.5 + 1.8 * t, 1 - t, 0.9, C6_SILVER)
  const who = tdMiddle(one.by, partial)
  if (!who) return
  // the spark: zigzag, new every two ticks, but the same on every frame between
  const seed = Math.floor((svClock - one.born) / 2) + 1
  const from = svAlong(one.p, who, Math.max(0, t * 1.6 - 0.6), 0)
  const to = svAlong(one.p, who, Math.min(1, t * 1.8), 0)
  let last = from
  for (let i = 1; i <= 6; i++) {
    let p = svAlong(from, to, i / 6, 0)
    let off = i === 6 ? 0 : 0.22
    p = [p[0] + Math.sin(i * 12.9 * seed) * off, p[1] + Math.sin(i * 7.3 * seed) * off, p[2] + Math.cos(i * 9.7 * seed) * off]
    svStrip(at, flat, last, p, 0.07, 0.07, C6_SILVER, 0.9 * (1 - t), 0.9 * (1 - t), 1)
    last = p
  }
  svGlow(at, 'star_blue', to, 0.45, 1 - t, 0.98, C6_SILVER)
}

function c6Draw(event) {
  const mc = SV_MC.getInstance()
  const silver = Object.keys(c6Stars)
  if (!mc.level || c6Meteors.length + c6Landed.length + c6Breaks.length + silver.length === 0) return
  const eye = event.getCamera().getPosition()
  const partial = event.getPartialTick()
  const buffers = mc.renderBuffers().bufferSource()
  const at = { pose: event.getPoseStack(), level: mc.level, x: eye.x(), y: eye.y(), z: eye.z() }
  const flat = buffers.getBuffer(SV_TYPES.debugQuads())
  c6Meteors.forEach(one => c6DrawMeteor(at, flat, one, partial))
  c6Landed.forEach(one => c6DrawLanded(at, flat, one, partial))
  c6Breaks.forEach(one => c6DrawBreak(at, flat, one, partial))
  buffers.endBatch(SV_TYPES.debugQuads())
  silver.forEach(id => c6DrawSilver(at, id, partial))
  svFlush(at, buffers)
}

global.EG_CH6_DRAW = event => { if (SV_STAGE.equals(event.getStage())) svTry(() => c6Draw(event)) }

function c6News(data) {
  const op = String(data.getString('op'))
  const from = data.getInt('from')
  const to = data.getInt('to')
  if (op === 'cool') c6Rest[from] = [Date.now(), Date.now() + data.getInt('ms')]
  if (op === 'meteor') {
    const a = Math.random() * 6.28319
    c6Meteors.push({ to: to, p: null, born: svClock, from: [Math.cos(a) * 5, 13, Math.sin(a) * 5] })
  }
  if (op === 'landed') {
    const high = data.getFloat('high')
    c6Meteors.shift()
    c6Landed.push({ p: [data.getDouble('x'), data.getDouble('y') + high * 0.5, data.getDouble('z')], high: high, born: svClock, dust: sxDust(2) })
    if (from === SV_MC.getInstance().player.getId()) sxShake = Math.max(sxShake, 1)
  }
  if (op === 'silver') c6Stars[to] = svClock
  if (op === 'nosilver') delete c6Stars[to]
  if (op === 'taken') {
    const p = tdMiddle(to, 1)
    if (p) c6Breaks.push({ p: p, by: from, born: svClock })
  }
}

function c6Time() {
  c6Meteors = c6Meteors.filter(one => svClock - one.born < C6V.fall + 10)
  c6Landed = c6Landed.filter(one => svClock - one.born < C6_LAND)
  c6Breaks = c6Breaks.filter(one => svClock - one.born < C6_BREAK)
  Object.keys(c6Stars).forEach(id => { if (svClock - c6Stars[id] > C6V.silver + 20) delete c6Stars[id] })
}

NetworkEvents.dataReceived('egsf_star', event => svTry(() => c6News(event.data)))
ClientEvents.tick(event => { if (event.player && event.player.level) svTry(() => c6Time()) })
