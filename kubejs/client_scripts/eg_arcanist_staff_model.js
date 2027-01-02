// Expedition Guild: the Arcanist's own staffs, as they are seen
//
// What they are: startup_scripts/eg_arcanist_staffs.js. Their parts are items
// drawn one by one, as in eg_broken_staff_model.js, whose helpers (bm...) hang
// them in a hand; client scripts share one scope. Only inside functions: files do
// not load by name.
//
// A staff stays still, only what floats at its head moves (docs/design/ART_STYLE.md
// §7), every part at its own pace. The further up the ladder, the more there is of
// it: the crystal of 初光, the rings of Ch2 to Ch5, and in Ch6 a halo, a ring round
// the neck, splinters and light that climbs the shaft. A spell, or the blade that is
// being filled, makes all of them faster.
//
// While 元素刃 is out it is not drawn in the hand but along the blade, by
// eg_star_mark_blade.js (dsStaff).
//
// Units are those of scripts/art/arcanist_staff.py, y = 0 in the hand.

const DS_U = 0.025                      // SIZE of the build script
// crystal: its height, CRYSTAL or HEAD less HAND of the build script. floats: how far
// it goes up and down, sways: how far it turns to and fro (else it goes round).
// glint: the star in it: how large, how far out of its middle, picture (textures/effect/
// starmark).
// moves: part -> [height, back, how it lies: degrees round z, then x, axis it turns
// about, degrees a second, how far it nods]. mine: how it sits in one's own hand, as
// BM_MINE. All that is not named stands still.
const DS_WINTER = {
  crystal: 61, floats: 0.6, glint: [7, 7.6, 'star_blue'], mine: { x: 0.3, y: -0.42, z: -0.62, size: 0.78, lean: 5, tilt: 6 },
  moves: { halo: [61, -1.2, 15, 0, 'z', 9, 0], collar: [39.6, 0, 0, -90, 'z', -26, 0], shards: [0, 0, 0, 0, 'y', 17, 0], orbit: [0, 0, 0, 0, 'y', -13, 0], ribbon: [0, 0, 0, 0, 'y', 48, 0] }
}
const DS_LAW = {
  crystal: 60.2, floats: 0.35, sways: 24, glint: [3.6, 2.4, 'star_blue'], mine: { x: 0.26, y: -0.36, z: -0.54, size: 0.8, lean: 5, tilt: 6 },
  moves: { ring_a: [60.2, 0, 33, 69, 'z', 27, 5], ring_b: [60.2, 0, -31, 70, 'z', -39, 4] }
}
const DS_CORONA = {
  crystal: 68.6, floats: 0.5, glint: [6, 6.6, 'star_blue'], mine: { x: 0.26, y: -0.6, z: -0.56, size: 0.8, lean: 5, tilt: 6 },
  moves: { ring_a: [68.6, 0, 38, 66, 'z', 20, 4], crescents: [68.6, 0, 0, 0, 'z', -32, 0] }
}
// The same with a golden star.
function dsWarm(look) {
  return { crystal: look.crystal, floats: look.floats, sways: look.sways, glint: [look.glint[0], look.glint[1], 'star'], mine: look.mine, moves: look.moves }
}

// The same with beads on its outer ring: how far out, how large the light on one is.
function dsMoon(look) {
  return { crystal: look.crystal, floats: look.floats, glint: look.glint, mine: look.mine, moves: look.moves, beads: [12.7, 2.4] }
}

const DS_LOOKS = {
  first_light: { crystal: 48.4, floats: 0.45, glint: [3.4, 3.4, 'star_blue'], moves: {}, mine: { x: 0.24, y: -0.16, z: -0.46, size: 0.8, lean: 5, tilt: 6 } },
  daystar: { crystal: 62.6, floats: 0, sways: 0, glint: [4, 3.3, 'star_blue'], mine: { x: 0.24, y: -0.36, z: -0.52, size: 0.8, lean: 5, tilt: 6 },
    moves: { ring_a: [62.6, 0, -50, 71, 'z', 26, 5], ring_b: [62.6, 0, 22, 74, 'z', -45, 4] } },
  star_law: DS_LAW, fire_law: dsWarm(DS_LAW), ice_law: DS_LAW, thunder_law: DS_LAW,
  corona_fire: dsWarm(DS_CORONA), corona_ice: DS_CORONA, corona_thunder: DS_CORONA,
  winter: DS_WINTER, starfall: DS_WINTER, moonprayer: dsMoon(DS_WINTER),
  yuheng: { mine: { x: 0.3, y: -0.42, z: -0.62, size: 0.78, lean: 5, tilt: 6 } }              // dsYuheng draws it
}
// 玉衡: the part that shines and its colour, for each light. Places of its stars, as STARS in build_yuheng_staff.py.
const DS_TONES = { starfall: ['glow_violet', [0.8, 0.5, 1]], winter: ['glow_ice', [0.5, 0.88, 1]], moonprayer: ['glow_silver', [0.95, 0.97, 1]] }
const DS_STARS = [-90, -26, 206, 38, 142].map(d => [Math.cos(d * 0.0174533) * 7.07, 60 + Math.sin(d * 0.0174533) * 7.07])
const dsNames = {}                      // item id -> name; filled when first asked for
const dsStacks = {}
const dsStates = {}                     // entity id -> { last, angle, fast }
let dsOff = false
let dsBody = false                      // one's own body was drawn in first person, in this frame

function dsTry(run) {
  if (dsOff) return
  try {
    run()
  } catch (e) {
    dsOff = true
    console.error('[eg_arcanist_staff_model] off: ' + e)
  }
}

function dsStack(name, part) {
  const key = name + ' ' + part
  if (!dsStacks[key]) {
    dsStacks[key] = Item.of('egsf:' + name + '_part')
    dsStacks[key].getOrCreateTag().putInt('CustomModelData', global.EG_ARCANIST_STAFFS[name].parts.indexOf(part) + 1)
  }
  return dsStacks[key]
}

// The name of the staff in the table, or null for anything else.
function dsNameOf(stack) {
  if (!dsNames.daystar) Object.keys(DS_LOOKS).forEach(name => { dsNames[name] = true; dsNames[global.EG_ARCANIST_STAFFS[name].id] = name })
  const name = dsNames[String(stack.id)]
  return typeof name === 'string' ? name : null
}

// How far its rings have turned. want: 0 at rest, 1 in use. The angle is added
// up: time times a speed would jump when the speed changes.
function dsPose(id, want) {
  const now = Date.now()
  const st = dsStates[id] || { last: now, angle: 0, fast: 0 }
  const dt = Math.min(0.1, (now - st.last) / 1000)
  dsStates[id] = st
  st.last = now
  st.fast += (want - st.fast) * (1 - Math.exp(-dt / 0.15))
  st.angle += dt * (1 + 11 * st.fast)
  return st
}

function dsPart(at, name, part, place) {
  at.pose.pushPose()
  if (place) place(at.pose)
  at.items.renderStatic(dsStack(name, part), BM_CONTEXT.NONE, at.light, BM_OVERLAY, at.pose, at.buffers, at.level, 0)
  at.pose.popPose()
}

function dsMoved(pose, move, st, k) {
  pose.translate(0, move[0] * DS_U, move[1] * DS_U)
  pose.mulPose(BM_AXIS.ZP.rotationDegrees(move[2]))
  pose.mulPose(BM_AXIS.XP.rotationDegrees(move[3] + move[6] * Math.sin(Date.now() * 0.0009 + k * 2)))
  pose.mulPose((move[4] === 'y' ? BM_AXIS.YP : BM_AXIS.ZP).rotationDegrees(move[5] * st.angle))
}

// The crystal and what is in it. turn: in degrees, round the staff.
function dsInCrystal(pose, look, st, size, turn) {
  pose.translate(0, (look.crystal + look.floats * Math.sin(st.angle * 1.3)) * DS_U, 0)
  pose.mulPose(BM_AXIS.YP.rotationDegrees(turn))
  pose.scale(size, size, size)
  pose.translate(0, -look.crystal * DS_U, 0)
}

// The whole staff, upright, with the hand at the origin of at.pose. at: bmAt.
// First what is solid, then glass, then light, and last the star in the crystal.
// lit: how many beads of 月祈 shine, 0 to 8.
function dsStaff(at, name, st, lit) {
  if (name === 'yuheng') return dsYuheng(at, st)
  const look = DS_LOOKS[name]
  const beat = 0.92 + 0.1 * Math.sin(Date.now() * 0.0021) + 0.7 * st.fast
  const turn = look.sways === undefined ? 14 * st.angle : look.sways * Math.sin(st.angle * 0.8)
  const all = global.EG_ARCANIST_STAFFS[name].parts
  const order = ['', 'glass_', 'light_']
  order.forEach(kind => all.forEach((part, k) => {
    const mine = part.startsWith('glass_') ? 'glass_' : part.startsWith('light_') ? 'light_' : ''
    if (mine !== kind) return
    const base = part.substring(kind.length)
    const move = look.moves[base]
    if (base === 'gleam') return                                // dsGlint draws it
    if (base === 'crystal') dsPart(at, name, part, pose => dsInCrystal(pose, look, st, 1, turn))
    else dsPart(at, name, part, move ? pose => dsMoved(pose, move, st, k) : null)
  }))
  dsGlint(at, look, st, beat)
  if (look.beads) dsBeads(at, look, st, lit)
}

// at.tone: which light is in the ring; at.stars: how many 星痕 wait; at.open: 0 to 1, how far the wings are apart for
// 元素刃. All may be left out.
function dsYuheng(at, st) {
  const tone = DS_TONES[at.tone] || DS_TONES.starfall
  const open = 2.5 * (at.open || 0) * DS_U
  dsPart(at, 'yuheng', 'staff', null)
  dsPart(at, 'yuheng', 'wing_r', pose => pose.translate(open, 0, 0))
  dsPart(at, 'yuheng', 'wing_l', pose => pose.translate(-open, 0, 0))
  dsPart(at, 'yuheng', tone[0], null)
  if (!at.buffers.endBatch) return                              // a glowing outline
  at.buffers.endBatch()
  ysShine(at.pose, DS_TONES[at.tone] ? at.tone : 'starfall', open)         // eg_yuheng_shine.js
  dsStarAt(at, 0, 60, (4.2 + 0.4 * Math.sin(Date.now() * 0.0021)) * (1 + 0.5 * st.fast), 0, tone[1])
  for (let i = 0; i < (at.stars || 0); i++) dsStarAt(at, DS_STARS[i][0], DS_STARS[i][1], 2, 1.2, tone[1])
}

function dsStarAt(at, x, y, size, near, tint) {
  at.pose.pushPose()
  at.pose.translate(x * DS_U, y * DS_U, 0)
  dsShine(at, 'star_white', size, near, tint)
  at.pose.popPose()
}

// What dsYuheng wants to know of who holds it. Only one's own 星痕 are known here.
function dsTold(at, entity, stack) {
  at.tone = global.EG_STAFF_LIGHT(stack)
  at.stars = entity === BM_MC.getInstance().player ? Object.keys(svMarks).reduce((most, id) => Math.max(most, svMarks[id].stars), 0) : 0
  return at
}

// The star is in the middle, but glass before it would dim it: it is drawn after the
// glass, drawn towards the eye until it is out of the crystal. All poses here end at
// the eye, so its corners are given as the eye sees them.
function dsGlint(at, look, st, beat) {
  if (!at.buffers.endBatch) return                              // a glowing outline: no star
  at.buffers.endBatch()
  at.pose.pushPose()
  at.pose.translate(0, (look.crystal + look.floats * Math.sin(st.angle * 1.3)) * DS_U, 0)
  dsShine(at, look.glint[2], look.glint[0] * beat, look.glint[1])
  at.pose.popPose()
}

// A picture where the pose is now, that faces the eye. size: half of it, near: how far
// towards the eye, both in units.
function dsShine(at, picture, size, near, tint) {
  const c3 = tint || [1, 1, 1]
  const spot = at.pose.last().pose().getTranslation(new BM_VECTOR())
  const scale = at.pose.last().pose().getScale(new BM_VECTOR()).y() * DS_U
  const far = Math.max(0.01, Math.sqrt(spot.x() * spot.x() + spot.y() * spot.y() + spot.z() * spot.z()))
  const k = Math.max(0.3, 1 - near * scale / far)
  const half = size * scale * k
  const buffer = at.buffers.getBuffer(svPicture(picture))
  const corners = [[-1, -1, 0, 1], [1, -1, 1, 1], [1, 1, 1, 0], [-1, 1, 0, 0]]
  corners.concat(corners.slice().reverse()).forEach(c => {
    buffer.vertex(spot.x() * k + c[0] * half, spot.y() * k + c[1] * half, spot.z() * k).color(c3[0], c3[1], c3[2], 1).uv(c[2], c[3]).uv2(15728880).normal(0, 1, 0).endVertex()
  })
  at.buffers.endBatch(svPicture(picture))
}

// The eight beads of 月祈 fill one after the other while its skill rests, clockwise
// from the top; they turn with the ring they sit on.
function dsBeads(at, look, st, lit) {
  if (!at.buffers.endBatch) return
  for (let k = 0; k < lit; k++) {
    let a = (67.5 - 45 * k) * 0.0174533
    at.pose.pushPose()
    dsMoved(at.pose, look.moves.halo, st, 0)
    at.pose.translate(Math.cos(a) * look.beads[0] * DS_U, Math.sin(a) * look.beads[0] * DS_U, 0)
    dsShine(at, 'star_blue', look.beads[1] * (lit === 8 ? 1.25 : 1), 1.2)
    at.pose.popPose()
  }
}

// ---- in a hand
function dsHeld(event) {
  const entity = event.getEntity()
  const out = !!sxBlades[entity.getId()]
  const name = dsNameOf(entity.getMainHandItem())
  if (!out && !name || bmHides(entity)) return
  const mc = BM_MC.getInstance()
  if (entity === mc.player && !mc.screen && mc.options.getCameraType().isFirstPerson()) {
    dsBody = !out
    return
  }
  const pose = event.getPoseStack()
  const partial = event.getPartialTick()
  pose.pushPose()
  const hand = bmGrip(event, entity, partial)
  if (out) sxHandIs(entity, hand, 180 - bmTurned(entity, partial))
  else dsStaff(dsTold(bmAt(pose, event.getMultiBufferSource(), event.getPackedLight()), entity, entity.getMainHandItem()), name, dsPose(entity.getId(), bmIsCasting(entity) ? 0.6 : 0), c6Beads(entity.getId()))
  pose.popPose()
}

function dsMine(pose, buffers, light, stack, swing, equip) {
  const player = BM_MC.getInstance().player
  const name = dsNameOf(stack)
  if (!name) return
  pose.pushPose()
  bmOwnGrip(pose, player, DS_LOOKS[name].mine, 0, swing, equip)
  dsStaff(dsTold(bmAt(pose, buffers, light), player, stack), name, dsPose(player.getId(), bmIsCasting(player) ? 0.6 : 0), c6Beads(player.getId()))
  pose.popPose()
}

function dsHand(event) {
  if (global.EG_BLADE_HIDES || String(event.getHand()) !== 'MAIN_HAND') return
  dsMine(event.getPoseStack(), event.getMultiBufferSource(), event.getPackedLight(), event.getItemStack(), event.getSwingProgress(), event.getEquipProgress())
}

// While Iron's plays a casting animation: as bmMineLast.
function dsLast(event) {
  if (!dsBody) return
  dsBody = false
  const mc = BM_MC.getInstance()
  const eye = event.getCamera().getPosition()
  const pose = new BM_POSE()
  const buffers = mc.renderBuffers().bufferSource()
  const wider = Math.tan(mc.options.fov().get() * 0.00872665) / 0.7002
  BM_SYSTEM.clear(256, true)
  pose.scale(wider, wider, 1)
  dsMine(pose, buffers, BM_LEVEL.getLightColor(mc.level, BM_POS.containing(eye.x(), eye.y(), eye.z())), mc.player.getMainHandItem(), 0, 0)
  buffers.endBatch()
}

global.EG_ARCANIST_STAFF_HELD = event => dsTry(() => dsHeld(event))
global.EG_ARCANIST_STAFF_HAND = event => dsTry(() => dsHand(event))
global.EG_ARCANIST_STAFF_LAST = event => { if (BM_LAST.equals(event.getStage())) dsTry(() => dsLast(event)) }

JEIEvents.hideItems(event => Object.keys(global.EG_ARCANIST_STAFFS).forEach(name => event.hide('egsf:' + name + '_part')))
