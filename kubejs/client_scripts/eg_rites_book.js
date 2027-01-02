// Expedition Guild: the book of the Stellar Rites opens in the hand, and its pages stand over it as light
//
// A click makes the server say so (egsf_rites_book). In the first person the book is then drawn here, not
// by the game: every frame from the time that has passed, so nothing jumps. It comes to the middle, the
// front turns over on the spine, leaves follow it, and when it lies open Patchouli shows its screen
// (RO_READY). The screen's own dark background is left out; a beam goes up from the real book to the
// page, whose pictures let light through (textures/gui/rites). A new page there turns a leaf here.
// Closing the screen shuts the book again.
//
// Shapes and measures: scripts/art/build_rites_book.py (RO_W to RO_M, roTop and roLie are the same
// there). The parts are models of egsf:machine_part; the leaves that turn are drawn point by point.
//
// Sources: RenderHandEvent, ScreenEvent$Render$Pre, $BackgroundRendered, $Render$Post (forge 47.4.10, as in
// eg_shop_scene.js); GuiBook#book, getSpread, PatchouliAPI openBookGUI(ResourceLocation) (Patchouli
// 1.20.1-85, javap); RenderSystem.colorMask (Minecraft 1.20.1). That Botania's book moves with every frame
// and not with ticks was the hint; nothing of it is used here.

const RO_BOOK = 'egsf:stellar_rites'
const RO_ID = 'patchouli:stellar_rites'
const RO_SYSTEM = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem')
const RO_PI = 3.14159265
const RO_W = 6.8
const RO_C = 0.16
const RO_T = 0.78
const RO_L = 6.42
const RO_K = 3.48                       // half as high as a leaf
const RO_M = RO_C + RO_T
const RO_ARCHES = 8
const RO_OPENS = 1.15                   // seconds
const RO_SHUTS = 0.75
const RO_READY = 0.86                   // of the way: now the page may come
const RO_GROWS = 0.35                   // seconds until the page is there
const RO_BITS = 9                       // pieces of a leaf
const RO_LEAVES = [0.3, 0.38, 0.46, 0.54, 0.62]      // when each of them starts, and RO_LONG is how long it takes
const RO_LONG = 0.38
const RO_FLIP = 0.6                     // seconds of a leaf that turns for a new page
const RO_HOLD = { at: [0.62, -0.42, -1.02], turn: [-6, -13, 3], size: 0.84 }
const RO_READ = { at: [0, -0.4, -0.9], turn: [-44, 0, 0], size: 0.92 }
let roWants = false
let roWay = 0                           // 0 shut in the hand, 1 open
let roLast = 0
let roAsked = false
let roShown = 0                         // when the page came
let roPage = null                       // { screen, spread, seen }
let roFlips = []                        // { born, back }
let roPushed = false
let roReads = false
let roFaults = 0
let roPaper = {}

function roTry(run) {
  if (roFaults > 3) return null
  try {
    return run()
  } catch (e) {
    roFaults++
    console.error('[eg_rites_book] ' + e)
    return null
  }
}

function roEase(t) {
  const k = Math.max(0, Math.min(1, t))
  return k * k * k * (k * (k * 6 - 15) + 10)
}
function roSoft(t) {
  const k = Math.max(0, Math.min(1, t))
  return k * k * (3 - 2 * k)
}
function roMix(a, b, k) { return a + (b - a) * k }

NetworkEvents.dataReceived('egsf_rites_book', event => {
  roWants = true
  roAsked = false
})

// ---- time
function roOurs(screen) { return !!screen && String(screen.getClass().getSimpleName()).indexOf('GuiBook') === 0 && String(screen.book.id) === RO_ID }

function roStep() {
  const mc = SP_MC.getInstance()
  const now = Date.now()
  const dt = Math.min(0.1, (now - roLast) / 1000)
  roLast = now
  if (!mc.player) return
  const ours = roOurs(mc.screen)
  if (ours) roWants = true
  else if (roAsked && roWay >= RO_READY) roWants = false                // it was read
  if (!roHeld(mc.player) && !ours) roWants = false
  roWay = Math.max(0, Math.min(1, roWay + (roWants ? dt / RO_OPENS : -dt / RO_SHUTS)))
  if (roWants && !roAsked && roWay >= RO_READY && !mc.screen) {
    roAsked = true
    Java.loadClass('vazkii.patchouli.api.PatchouliAPI').get().openBookGUI(new (Java.loadClass('net.minecraft.resources.ResourceLocation'))(RO_ID))
  }
  if (ours !== roReads) {
    roReads = ours
    global.EG_TALK_HUD(!ours)                    // the hotbar goes, and Gnetum's old picture of it (eg_guild_talk_scene.js)
  }
  if (ours) roTurned(mc.screen, now)
  else if (roPage) roPage = null
  roFlips = roFlips.filter(f => now - f.born < RO_FLIP * 1000 + 100)
}

function roHeld(player) { return String(player.getMainHandItem().id) === RO_BOOK || String(player.getOffhandItem().id) === RO_BOOK }

function roTurned(screen, now) {
  const spread = screen.getSpread()
  if (!roPage) {
    roPage = { screen: screen, spread: spread, seen: [screen] }
    roShown = now
    return
  }
  if (roPage.screen === screen && roPage.spread === spread) return
  const known = roPage.seen.indexOf(screen)
  const back = roPage.screen === screen ? spread < roPage.spread : known >= 0 || String(screen.getClass().getSimpleName()) === 'GuiBookLanding'
  roPage.seen = known >= 0 ? roPage.seen.slice(0, known + 1) : roPage.seen.concat([screen])
  roPage.screen = screen
  roPage.spread = spread
  roFlips.push({ born: now, back: back }, { born: now + 90, back: back })
}

ClientEvents.tick(event => { roTry(roStep) })

// ---- shapes, in sixteenths of a block, as in the generator
function roTop(o, u) {
  const x0 = 0.04 - (RO_M - 0.05) * o
  const rise = 1 + (roSoft(u / 0.2) * 0.86 + 0.14 - 1) * o
  const vault = u < 0.62 ? 0.34 * Math.sin(RO_PI * Math.pow(u / 0.62, 0.8)) : 0
  return [x0 + (RO_L - x0) * u, RO_C + RO_T * rise + o * (vault - 0.16 * roSoft((u - 0.5) / 0.5))]
}

// How the front lies: turned by `turn` round its hinge, which is at x, z.
function roLie(o) {
  const a = RO_PI * o
  const phi = RO_PI / 2 + a / 2
  return { turn: RO_PI - a, x: 2 * RO_M * Math.cos(phi), z: 2 * RO_M * Math.sin(phi), spine: RO_PI - phi, fold: [RO_M * Math.cos(phi), RO_M * Math.sin(phi) + RO_C * o] }
}

function roPart(at, name, x, z, turn) {
  spPart(at, name, [0, 0, 0], pose => {
    pose.translate(x / 16, 0, z / 16)
    if (turn) pose.mulPose(BM_AXIS.YP.rotation(turn))
  })
}

// A leaf on its way from the right (q 0) to the left (1): from each place on the right to the same on the left,
// round the fold, its edge behind the rest.
function roLeaf(o, lie, q, up) {
  const c = Math.cos(lie.turn)
  const s = Math.sin(lie.turn)
  const line = []
  for (let i = 0; i <= RO_BITS; i++) {
    let u = Math.pow(i / RO_BITS, 1.25)
    let r = roTop(o, u)
    let rx = r[0] - lie.fold[0]
    let rz = r[1] + up - lie.fold[1]
    let lx = lie.x - r[0] * c + (r[1] + up) * s - lie.fold[0]
    let lz = lie.z + r[0] * s + (r[1] + up) * c - lie.fold[1]
    let k = roEase(q * 1.45 - 0.45 * u)
    let from = Math.atan2(rz, rx)
    let to = Math.atan2(lz, lx)
    if (to < from) to += 2 * RO_PI
    let angle = roMix(from, to, k)
    let far = roMix(Math.sqrt(rx * rx + rz * rz), Math.sqrt(lx * lx + lz * lz), k)
    line.push([lie.fold[0] + Math.cos(angle) * far, lie.fold[1] + Math.sin(angle) * far, u])
  }
  return line
}

function roDrawLeaf(at, line, buffer) {
  const m = at.pose.last().pose()
  const n = at.pose.last().normal()
  const up = [n.m10(), n.m11(), n.m12()]
  const spot = (p, y) => {
    const x = p[0] / 16
    const h = y / 16
    const z = p[1] / 16
    return [m.m00() * x + m.m10() * h + m.m20() * z + m.m30(), m.m01() * x + m.m11() * h + m.m21() * z + m.m31(), m.m02() * x + m.m12() * h + m.m22() * z + m.m32()]
  }
  const low = line.map(p => spot(p, -RO_K))
  const high = line.map(p => spot(p, RO_K))
  const put = (p, u, v, k) => { buffer.vertex(p[0], p[1], p[2], k, k, k * 0.98, 1, u / 256, v / 256, 655360, at.light, up[0], up[1], up[2]) }
  for (let i = 0; i < RO_BITS; i++) {
    let a = line[i]
    let b = line[i + 1]
    let dx = b[0] - a[0]
    let dz = b[1] - a[1]
    let k = 0.8 + 0.2 * Math.abs(dx) / Math.max(0.001, Math.sqrt(dx * dx + dz * dz))
    let ra = 192 + 64 * a[2]
    let rb = 192 + 64 * b[2]
    let la = 192 - 64 * a[2]
    let lb = 192 - 64 * b[2]
    put(low[i], ra, 64, k), put(low[i + 1], rb, 64, k), put(high[i + 1], rb, 0, k), put(high[i], ra, 0, k)
    put(low[i + 1], lb, 64, k), put(low[i], la, 64, k), put(high[i], la, 0, k), put(high[i + 1], lb, 0, k)
  }
}

// ---- the book, its middle where the pose is
function roBook(at, look, way) {
  const o = roEase((way - 0.12) / 0.7)
  const lie = roLie(o)
  const arch = Math.round(roSoft(o) * RO_ARCHES)
  at.pose.translate(roMix(-RO_W / 2, RO_M, o) / 16, 0, -RO_M / 16)
  roPart(at, `book_${look}_back_${arch}`, 0, 0, 0)
  roPart(at, `book_${look}_front_${arch}`, lie.x, lie.z, lie.turn)
  roPart(at, `book_${look}_spine`, 0, 0, lie.spine)
  const leaves = []
  if (o > 0.02 && way < 1) RO_LEAVES.forEach((start, i) => { leaves.push(Math.min(roSoft((way - start) / RO_LONG), o)) })
  roFlips.forEach(f => {
    const q = (Date.now() - f.born) / 1000 / RO_FLIP
    if (q > 0 && q < 1) leaves.push(f.back ? 1 - q : q)
  })
  if (leaves.length === 0) return
  if (!roPaper[look]) roPaper[look] = SU_TYPES.entityCutout(new (Java.loadClass('net.minecraft.resources.ResourceLocation'))(`egsf:textures/item/rites_book_${look}.png`))
  const buffer = at.buffers.getBuffer(roPaper[look])
  leaves.forEach((q, i) => { if (q > 0.003 && q < 0.997) roDrawLeaf(at, roLeaf(o, lie, q, 0.03 + 0.015 * i), buffer) })
}

// The light of the page falls on the book too: never darker than block light 13 while it lies open.
function roLight(light, k) {
  const block = (light >> 4) & 15
  return (light & ~240) | (Math.max(block, Math.round(13 * k)) << 4)
}

function roHand(event) {
  const stack = event.getItemStack()
  if (String(stack.id) !== RO_BOOK) return roWay > 0 && roOurs(SP_MC.getInstance().screen)            // nothing else in the way of it
  roStep()
  const mc = SP_MC.getInstance()
  if (roWay > 0 && String(event.getHand()) === 'OFF_HAND' && String(mc.player.getMainHandItem().id) === RO_BOOK) return true          // one in each hand: only one is read
  const side = (String(event.getHand()) === 'MAIN_HAND') === (String(mc.player.getMainArm()) === 'RIGHT') ? 1 : -1
  const k = roEase(roWay / 0.62)
  const now = Date.now() / 1000
  const pose = event.getPoseStack()
  const swing = Math.sin(event.getSwingProgress() * RO_PI) * (1 - k)
  const at = { pose: pose, eye: { x: () => 0, y: () => 0, z: () => 0 }, items: mc.getItemRenderer(), buffers: event.getMultiBufferSource(), level: mc.level, light: roLight(event.getPackedLight(), k) }
  const mix = (a, b, sign) => roMix(a * sign, b, k)
  pose.pushPose()
  pose.translate(mix(RO_HOLD.at[0], RO_READ.at[0], side), roMix(RO_HOLD.at[1], RO_READ.at[1], k) + 0.006 * Math.sin(now * 1.7) - 0.6 * event.getEquipProgress() * (1 - k) + 0.07 * Math.sin(k * RO_PI), roMix(RO_HOLD.at[2], RO_READ.at[2], k) - 0.25 * swing)
  pose.mulPose(BM_AXIS.XP.rotationDegrees(roMix(RO_HOLD.turn[0], RO_READ.turn[0], k) - 35 * swing))
  pose.mulPose(BM_AXIS.YP.rotationDegrees(mix(RO_HOLD.turn[1], RO_READ.turn[1], side)))
  pose.mulPose(BM_AXIS.ZP.rotationDegrees(mix(RO_HOLD.turn[2], RO_READ.turn[2], side)))
  const size = roMix(RO_HOLD.size, RO_READ.size, k)
  pose.scale(size, size, size)
  roBook(at, !stack.nbt || !stack.nbt.getBoolean('EgStar') ? 'notes' : stack.nbt.getBoolean('EgCodex') ? 'codex' : 'woken', roWay)
  pose.popPose()
  return true
}
global.EG_BOOK_HAND = event => roTry(() => roHand(event)) === true

// For everybody's eyes from outside: shut or open.
global.EG_BOOK_OPEN = (entity, stack) => entity === SP_MC.getInstance().player && roWay > 0.5 && (entity.getMainHandItem() === stack || entity.getOffhandItem() === stack) ? 1 : 0

// ---- the page as light over it
function roBeam(screen, graphics, k) {
  const wide = screen.width
  const high = screen.height
  const middle = wide / 2
  const from = high * 0.93
  const to = high / 2 - 88
  graphics.fill(0, 0, wide, high, 0x38060C1C)
  if (!SP_MC.getInstance().options.getCameraType().isFirstPerson()) return          // no book to be seen
  for (let y = to; y < from; y += 2) {
    let t = (from - y) / (from - to)
    let half = roMix(wide * 0.13, 138, Math.pow(t, 0.7)) * (0.7 + 0.3 * k)
    let alpha = Math.round(70 * k * Math.pow(1 - t, 1.3)) + Math.round(8 * k)
    for (let ring = 0; ring < 3; ring++) graphics.fill(Math.round(middle - half * (1 - 0.22 * ring)), Math.round(y), Math.round(middle + half * (1 - 0.22 * ring)), Math.round(y) + 2, (Math.round(alpha / 2) << 24) | 0x5CE1E6)
  }
}

function roScreen(screen, graphics, when) {
  if (!roOurs(screen)) return
  const k = roSoft((Date.now() - roShown) / 1000 / RO_GROWS)
  if (when === 'before') {
    roStep()
    graphics.pose().pushPose()
    roPushed = true
    if (k < 1) {                                               // it grows out of the book
      graphics.pose().translate(screen.width / 2, screen.height * 0.9, 0)
      graphics.pose().scale(0.35 + 0.65 * k, 0.2 + 0.8 * k, 1)
      graphics.pose().translate(-screen.width / 2, -screen.height * 0.9, 0)
    }
    RO_SYSTEM.colorMask(false, false, false, false)            // the game's dark background goes nowhere
  }
  if (when === 'behind') {
    graphics.flush()
    RO_SYSTEM.colorMask(true, true, true, true)
    roBeam(screen, graphics, k)
    graphics.flush()
    RO_SYSTEM.enableBlend()
    RO_SYSTEM.defaultBlendFunc()
  }
  if (when === 'after' && roPushed) {
    roPushed = false
    graphics.pose().popPose()
  }
}
// Nothing of the usual display while one reads.
global.EG_BOOK_READS = () => roReads
global.EG_BOOK_SCREEN = (screen, graphics, when) => {
  roTry(() => roScreen(screen, graphics, when))
  if (when === 'after' || roFaults > 3) RO_SYSTEM.colorMask(true, true, true, true)
}
