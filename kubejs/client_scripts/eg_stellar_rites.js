// Expedition Guild: what is seen of the Stellar Rites
//
// The rules: server_scripts/eg_stellar_rites.js. It sends every altar near the player twice a second
// and whenever something changes (egsf_rite).
//
// - The crystal over the table: the parts of the mana beacon (eg_mana_beacon.js).
// - What lies on the table goes round it. When a chart is open, each thing hangs under a star: the
//   lines to be joined dashed, those joined full of dust that runs along, and from the star one has
//   picked a line to the crosshair. Pictures: textures/effect/rites (rena).
// - Only who holds the wand picks. Its crystal says so: global.EG_WAND_LOOK, 0.5 a chart is open, 1 a star
//   is meant or picked.
// - The star nearest to the crosshair, within RT_CONE, is the one a click means (RT_BUTTON). The
//   camera is asked, not the player's eyes, so it also fits from behind the shoulder.
// - egsf_rite_plan: what still lacks, shown by Patchouli, with its own bar and names.
//
// Sources: makeSparseMultiblock, looseBlockMatcher, showMultiblock, clearMultiblock: PatchouliAPI
// (Patchouli 1.20.1-85, javap; probed 2026-12-30: the middle is one block higher than given).
// Drawing: spPart (eg_star_printer.js), cgGlow (eg_crystal_glow.js), svCorner (eg_star_mark.js),
// uaItem (eg_upgrade_altar.js). Those are not there yet while this file loads: only used later.

const RT_CONE = 0.06                    // radians
const RT_LIVE = 60                      // ticks without word
const RT_WAND = 'egsf:rite_wand'
const RT_BLUE = [0.45, 0.9, 1]
const RT_GOLD = [1, 0.82, 0.4]
const RT_PLAIN = [1, 1, 1]
const RT_STAR = 0.52                    // half as wide as its picture
const RT_CORNERS = [[-1, -1, 0, 1], [1, -1, 1, 1], [1, 1, 1, 0], [-1, 1, 0, 0]]
const RT_GATHER = 1500                  // ms from the last line until all is in the middle
const rtAltars = {}                     // key -> { data, items, heard, up, turn, doneAt }
let rtAim = null                        // { key, star }
let rtWrong = null                      // { key, pair, at }
let rtClock = 0
let rtDrawn = 0
let rtFaults = 0
const rtLayers = {}
let rtLook = 0

function rtTry(run) {
  if (rtFaults > 3) return null
  try {
    return run()
  } catch (e) {
    rtFaults++
    console.error('[eg_stellar_rites] ' + e)
    return null
  }
}

function rtHear(key, text) {
  if (!text) { delete rtAltars[key]; return }
  const data = JSON.parse(text)
  const old = rtAltars[key]
  const altar = { data: data, heard: rtClock, up: old ? old.up : 0, turn: old ? old.turn : 0, doneAt: data.done ? old && old.doneAt || Date.now() : 0 }
  altar.made = JSON.stringify(data.items)
  altar.items = old && old.made === altar.made ? old.items : data.items.map(kept => kept[1] ? Item.of(kept[0], kept[1]) : Item.of(kept[0]))
  rtAltars[key] = altar
  if (data.wrong) rtWrong = { key: key, pair: data.wrong, at: Date.now() }
}
NetworkEvents.dataReceived('egsf_rite', event => { rtTry(() => rtHear(String(event.data.getString('key')), String(event.data.getString('altar')))) })

function rtPlan(data) {
  const api = Java.loadClass('vazkii.patchouli.api.PatchouliAPI').get()
  if (!data.getBoolean('on')) return api.clearMultiblock()
  const POS = Java.loadClass('net.minecraft.core.BlockPos')
  const map = new (Java.loadClass('java.util.HashMap'))()
  JSON.parse(String(data.getString('plan'))).forEach(p => { map.put(new POS(p[0], p[1], p[2]), api.looseBlockMatcher(Block.getBlock(p[3]))) })
  api.showMultiblock(api.makeSparseMultiblock(map).setId(new (Java.loadClass('net.minecraft.resources.ResourceLocation'))('egsf:star_altar')), Text.of('星盤祭壇'), new POS(data.getInt('x'), data.getInt('y') - 1, data.getInt('z')), Java.loadClass('net.minecraft.world.level.block.Rotation').NONE)
}
NetworkEvents.dataReceived('egsf_rite_plan', event => { rtTry(() => rtPlan(event.data)) })

// ---- drawing
function rtLayer(name) {
  if (!rtLayers[name]) rtLayers[name] = SV_TYPES.beaconBeam(new (Java.loadClass('net.minecraft.resources.ResourceLocation'))(`egsf:textures/effect/rites/${name}.png`), true)
  return rtLayers[name]
}

// Points of a flat picture, seen from both sides. corners: [[place, u, v], ...]
function rtFlat(event, name, corners, alpha) {
  if (alpha < 0.02) return
  const eye = event.getCamera().getPosition()
  const buffers = SP_MC.getInstance().renderBuffers().bufferSource()
  const buffer = buffers.getBuffer(rtLayer(name))
  const pose = event.getPoseStack().last().pose()
  const at = { x: eye.x(), y: eye.y(), z: eye.z() }
  corners.concat(corners.slice().reverse()).forEach(c => { svCorner(at, pose, buffer, c[0], c[1], c[2], alpha, RT_PLAIN) })
  buffers.endBatch(rtLayer(name))
}

function rtStar(event, name, p, size) {
  const up = event.getCamera().getUpVector()
  const left = event.getCamera().getLeftVector()
  const spot = c => [p[0] - left.x() * c[0] * size + up.x() * c[1] * size, p[1] - left.y() * c[0] * size + up.y() * c[1] * size, p[2] - left.z() * c[0] * size + up.z() * c[1] * size]
  rtFlat(event, name, RT_CORNERS.map(c => [spot(c), c[2], c[3]]), 1)
}

// The ring round what is going on, flat between the pillars.
function rtRing(event, data, alpha) {
  const a = Date.now() / 4000
  const spot = c => [data.x + 0.5 + (Math.cos(a) * c[0] - Math.sin(a) * c[1]) * 2.1, data.y + 1.45, data.z + 0.5 + (Math.sin(a) * c[0] + Math.cos(a) * c[1]) * 2.1]
  rtFlat(event, 'altar_ring', RT_CORNERS.map(c => [spot(c), c[2], c[3]]), alpha)
}

// A strip that shows its flat side to the eye. run: how fast its picture goes along it.
function rtLine(event, name, a, b, half, alpha, run) {
  const eye = event.getCamera().getPosition()
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]]
  const e = [a[0] - eye.x(), a[1] - eye.y(), a[2] - eye.z()]
  const n = [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]]
  const k = half / Math.max(0.0001, Math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]))
  const p = (s, w) => [s[0] + n[0] * k * w, s[1] + n[1] * k * w, s[2] + n[2] * k * w]
  const u = -(Date.now() / 1000 * run) % 1
  const far = u + Math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]) / (half * 8)
  rtFlat(event, name, [[p(a, -1), u, 0], [p(b, -1), far, 0], [p(b, 1), far, 1], [p(a, 1), u, 1]], alpha)
}

function rtPickFrom(eye, look, stars) {
  let best = -1
  let least = RT_CONE
  stars.forEach((s, i) => {
    const x = s[0] - eye.x()
    const y = s[1] - eye.y()
    const z = s[2] - eye.z()
    const a = Math.acos(Math.min(1, (x * look.x() + y * look.y() + z * look.z()) / Math.sqrt(x * x + y * y + z * z)))
    if (a < least) {
      least = a
      best = i
    }
  })
  return best
}

function rtLines(event, key, altar, stars, mine, look, fade) {
  const data = altar.data
  const eye = event.getCamera().getPosition()
  const joined = data.lines.map(l => l.join())
  data.guide.forEach(l => { if (joined.indexOf(l.join()) < 0) rtLine(event, 'line_guide', stars[l[0]], stars[l[1]], 0.13, 0.8 * fade, 0) })
  data.lines.forEach(l => { rtLine(event, data.done ? 'line_done' : 'line_linked', stars[l[0]], stars[l[1]], 0.17, fade, 0.5) })
  if (mine !== undefined && stars[mine] && !data.done && rtHolds()) rtLine(event, 'line_done', stars[mine], rtAim && rtAim.key === key ? stars[rtAim.star] : [eye.x() + look.x() * 3.6, eye.y() + look.y() * 3.6, eye.z() + look.z() * 3.6], 0.1, 0.8, 1)
  if (rtWrong && rtWrong.key === key && Date.now() - rtWrong.at < 700 && stars[rtWrong.pair[0]] && stars[rtWrong.pair[1]]) rtLine(event, 'line_error', stars[rtWrong.pair[0]], stars[rtWrong.pair[1]], 0.17, 1 - (Date.now() - rtWrong.at) / 700, 0)
}

function rtHolds() { return String(SP_MC.getInstance().player.getMainHandItem().id) === RT_WAND }

function rtStars(event, draw, key, altar) {
  const data = altar.data
  const camera = event.getCamera()
  const look = camera.getLookVector()
  const now = Date.now()
  const gone = altar.doneAt ? Math.min(1, (now - altar.doneAt) / RT_GATHER) : 0
  const pull = gone < 0.35 ? 0 : Math.pow((gone - 0.35) / 0.65, 2)
  const middle = [data.x + 0.5, data.y + 3.4, data.z + 0.5]
  const stars = data.stars.map((s, i) => [s[0], s[1] + 0.03 * Math.sin(now / 700 + i * 1.7), s[2]].map((v, k) => v + (middle[k] - v) * pull))
  const picked = Object.keys(data.picked).map(name => data.picked[name])
  const linked = [].concat.apply([], data.lines)
  const star = data.done || !rtHolds() ? -1 : rtPickFrom(camera.getPosition(), look, stars)
  const mine = data.picked[String(SP_MC.getInstance().player.getGameProfile().getName())]
  if (star >= 0) rtAim = { key: key, star: star }
  rtLook = Math.max(rtLook, star >= 0 || mine !== undefined ? 2 : 1)
  rtRing(event, data, 0.85 * (1 - pull))
  stars.forEach((s, i) => { uaItem(draw, altar.items[i], s[0], s[1] - 0.4 * (1 - pull), s[2], data.turn, 0.3) })
  draw.buffers.endBatch()
  rtLines(event, key, altar, stars, mine, look, 1 - pull)
  stars.forEach((s, i) => { rtStar(event, data.done ? 'star_done' : i === star || picked.indexOf(i) >= 0 ? 'star_aim' : linked.indexOf(i) >= 0 ? 'star_set' : 'star_idle', s, RT_STAR * (i === star ? 1.15 : 1) * (1 - 0.5 * pull)) })
  if (pull > 0) cgGlow(event, middle, 0.5 + 1.1 * pull, RT_GOLD, pull)
}

function rtRound(event, draw, altar) {
  const now = Date.now() / 1000
  const n = altar.items.length
  altar.items.forEach((stack, i) => {
    const a = now * 0.7 + i / n * 6.2831853
    const p = [altar.data.x + 0.5 + Math.cos(a) * 0.85, altar.data.y + 1.7 + 0.06 * Math.sin(now * 2 + i), altar.data.z + 0.5 + Math.sin(a) * 0.85]
    uaItem(draw, stack, p[0], p[1], p[2], -a, 0.36)
  })
}

function rtCrystal(event, at, altar, dt) {
  const data = altar.data
  altar.up += ((data.lit ? 1 : 0) - altar.up) * Math.min(1, dt * 2)
  altar.turn = (altar.turn + dt * (data.stars ? 90 : 36) * altar.up) % 360
  at.light = data.lit ? 15728880 : BM_LEVEL.getLightColor(at.level, new SP_AT(data.x, data.y + 1, data.z))
  const spot = [data.x + 0.5, data.y + 1.0 + 0.16 * altar.up + 0.03 * Math.sin(Date.now() / 1100) * altar.up, data.z + 0.5]
  const look = data.lit ? 'on' : 'off'
  const small = pose => { pose.scale(0.72, 0.72, 0.72) }
  spPart(at, 'mana_heart_' + look, spot, pose => { pose.mulPose(BM_AXIS.YP.rotationDegrees(-altar.turn * 2)); small(pose) })
  at.buffers.endBatch()
  spPart(at, 'mana_crystal_' + look, spot, pose => { pose.mulPose(BM_AXIS.YP.rotationDegrees(altar.turn)); small(pose) })
  at.buffers.endBatch()
  cgGlow(event, spot, 0.5, RT_BLUE, 0.5 * altar.up)
}

function rtDraw(event) {
  const mc = SP_MC.getInstance()
  if (!mc.level || !mc.player || !SP_STAGES.AFTER_BLOCK_ENTITIES.equals(event.getStage())) return
  rtAim = null
  rtLook = 0
  const now = Date.now()
  const dt = Math.min(0.1, (now - rtDrawn) / 1000)
  rtDrawn = now
  Object.keys(rtAltars).forEach(key => rtOne(event, mc, key, rtAltars[key], dt))
}

function rtOne(event, mc, key, altar, dt) {
  if (rtClock - altar.heard > RT_LIVE || key.split('|')[0] !== String(mc.level.dimension)) return
  const draw = { pose: event.getPoseStack(), eye: event.getCamera().getPosition(), items: mc.getItemRenderer(), buffers: mc.renderBuffers().bufferSource(), level: mc.level, light: 15728880 }
  rtCrystal(event, draw, altar, dt)
  if (altar.items.length === 0) return
  if (altar.data.stars) return rtStars(event, draw, key, altar)
  rtRound(event, draw, altar)
  draw.buffers.endBatch()
}

// What the crystal of the wand shows, in the hand of this player. The game keeps it between 0 and 1.
global.EG_WAND_LOOK = entity => entity === SP_MC.getInstance().player ? rtLook / 2 : 0

global.EG_RITES_DRAW = event => { rtTry(() => rtDraw(event)) }

// A click on a star asks the server, and does nothing else. action: 1 down, 0 up.
function rtButton(button, action) {
  const mc = SP_MC.getInstance()
  if (action !== 1 || !rtAim || mc.screen || !mc.player || mc.player.isShiftKeyDown() || !mc.options.keyUse.matchesMouse(button)) return false
  mc.player.sendData('egsf_rite_pick', { key: rtAim.key, star: rtAim.star })
  return true
}
global.EG_RITES_BUTTON = (button, action) => rtTry(() => rtButton(button, action)) === true

ClientEvents.tick(event => { rtClock++ })
