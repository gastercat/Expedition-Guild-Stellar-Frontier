// Expedition Guild: the beam of the star printer. Hooks: startup_scripts/eg_star_printer.js
//
// Every block on its way gets a beam from the printer to where it goes, and a frame of light
// there. Create's own bang is left out for this block and a quiet hum played instead.
// Drawing as in eg_star_mark.js (RenderType.lightning), sound as in eg_thunder_arrow.js.

const SP_MC = Java.loadClass('net.minecraft.client.Minecraft')
const SP_DRAWN = Java.loadClass('net.minecraft.client.renderer.RenderType')
const SP_STAGES = Java.loadClass('net.minecraftforge.client.event.RenderLevelStageEvent$Stage')
const SP_STAGE = SP_STAGES.AFTER_PARTICLES
const SP_AIR = Java.loadClass('net.minecraft.world.level.block.Blocks').AIR.defaultBlockState()
const SP_AT = Java.loadClass('net.minecraft.core.BlockPos')
let spChimed = 0
const SP_LASTS = 450                // ms a beam is seen
const SP_HEAD = 1.44                // height of the middle of the crystal
const SP_EDGES = [[0, 1], [1, 3], [3, 2], [2, 0], [4, 5], [5, 7], [7, 6], [6, 4], [0, 4], [1, 5], [2, 6], [3, 7]]
let spLogged = false

function spTry(action) {
  try { action() } catch (e) {
    if (!spLogged) console.error(`[eg_star_printer] ${e}`)
    spLogged = true
  }
}

// A line of light: two strips across each other, width w.
function spLine(out, a, b, w, c, alpha) {
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]]
  const flat = Math.sqrt(d[0] * d[0] + d[2] * d[2])
  const far = Math.sqrt(flat * flat + d[1] * d[1])
  if (far < 0.001) return
  const s = flat < 0.001 ? [1, 0, 0] : [-d[2] / flat, 0, d[0] / flat]
  const u = [(d[1] * s[2]) / far, (d[2] * s[0] - d[0] * s[2]) / far, (-d[1] * s[0]) / far]
  spStrip(out, a, b, s, w, c, alpha)
  spStrip(out, a, b, u, w, c, alpha)
}

function spStrip(out, a, b, s, w, c, alpha) {
  const corners = [[a, -w], [b, -w], [b, w], [a, w]]
  corners.concat(corners.slice().reverse()).forEach(k => {
    out.buffer.vertex(out.m, k[0][0] + s[0] * k[1] - out.x, k[0][1] + s[1] * k[1] - out.y, k[0][2] + s[2] * k[1] - out.z).color(c[0], c[1], c[2], alpha).endVertex()
  })
}

// Create merges what it is told about flying blocks, so their countdown jumps. A place seen
// for the first time lights a beam that keeps its own time.
function spNewBeams(one, now) {
  if (!one.beams) one.beams = {}
  one.entity.flyingBlocks.forEach(block => {
    const t = block.target
    const id = `${t.getX()} ${t.getY()} ${t.getZ()}`
    if (!one.beams[id]) one.beams[id] = { x: t.getX(), y: t.getY(), z: t.getZ(), born: now }
  })
  Object.keys(one.beams).forEach(id => { if (now - one.beams[id].born > SP_LASTS) delete one.beams[id] })
}

function spBeam(out, from, t, age) {
  const beam = Math.min(1, age * 8) * Math.max(0, 1 - Math.max(0, age - 0.35) * 2.2)
  const frame = Math.min(1, age * 6) * Math.max(0, Math.min(1, (1 - age) * 2.5))
  const mid = [t.x + 0.5, t.y + 0.5, t.z + 0.5]
  spLine(out, from, mid, 0.1, [0.15, 0.7, 1], 0.3 * beam)
  spLine(out, from, mid, 0.03, [0.75, 1, 1], 0.9 * beam)
  const c = []
  for (let k = 0; k < 8; k++) c.push([t.x - 0.01 + (k & 1) * 1.02, t.y - 0.01 + (k >> 1 & 1) * 1.02, t.z - 0.01 + (k >> 2 & 1) * 1.02])
  SP_EDGES.forEach(e => spLine(out, c[e[0]], c[e[1]], 0.02, [0.45, 0.95, 1], 0.9 * frame))
}

function spDraw(event) {
  const mc = SP_MC.getInstance()
  if (!mc.level || global.EG_PRINTERS.isEmpty()) return
  const now = Date.now()
  const eye = event.getCamera().getPosition()
  const buffers = mc.renderBuffers().bufferSource()
  const out = { buffer: buffers.getBuffer(SP_DRAWN.lightning()), m: event.getPoseStack().last().pose(), x: eye.x(), y: eye.y(), z: eye.z() }
  global.EG_PRINTERS.forEach(one => {
    if (one.entity.isRemoved()) return global.EG_PRINTERS.remove(one)
    if (one.entity.getLevel() !== mc.level) return
    const p = one.entity.getBlockPos()
    const from = [p.getX() + 0.5, p.getY() + SP_HEAD, p.getZ() + 0.5]
    spNewBeams(one, now)
    Object.keys(one.beams).forEach(id => spBeam(out, from, one.beams[id], (now - one.beams[id].born) / SP_LASTS))
  })
  buffers.endBatch(SP_DRAWN.lightning())
}
// ---- the machines themselves
// The block is only what stands still. The rest are models of egsf:machine_part, drawn as in
// eg_rocket_stand.js (rkLight, BM_*). A part's front looks to -z, like the blocks.
const SP_SEEN = 96                  // blocks
const SP_TURNS = { north: 0, east: -90, south: 180, west: 90 }
const SP_FACING = Java.loadClass('net.minecraft.world.level.block.state.properties.BlockStateProperties').HORIZONTAL_FACING
const SP_BOX = Java.loadClass('net.minecraft.world.phys.AABB')
const SP_HINGE = 15.5 / 16          // HUB and TILT in the generator
const SP_TILT = -28
const SP_FOLDS = [74, 38]           // of a wing, with a panel one or two blocks beside it
const spStacks = {}

function spPart(at, part, spot, moves) {
  if (!spStacks[part]) {
    spStacks[part] = Item.of('egsf:machine_part')
    spStacks[part].getOrCreateTag().putInt('CustomModelData', global.EG_MACHINE_PARTS.indexOf(part) + 1)
  }
  at.pose.pushPose()
  at.pose.translate(spot[0] - at.eye.x(), spot[1] - at.eye.y(), spot[2] - at.eye.z())
  moves(at.pose)
  at.items.renderStatic(spStacks[part], BM_CONTEXT.NONE, at.light, BM_OVERLAY, at.pose, at.buffers, at.level, 0)
  at.pose.popPose()
}

function spSpot(at, one) {
  const p = one.entity.getBlockPos()
  if (!one.box) one.box = new SP_BOX(p.getX() - 1, p.getY(), p.getZ() - 1, p.getX() + 2, p.getY() + 2.4, p.getZ() + 2)
  if (!at.frustum.isVisible(one.box)) return null
  const spot = [p.getX() + 0.5, p.getY(), p.getZ() + 0.5]
  if (Math.abs(spot[0] - at.eye.x()) + Math.abs(spot[1] - at.eye.y()) + Math.abs(spot[2] - at.eye.z()) > SP_SEEN) return null
  at.light = BM_LEVEL.getLightColor(at.level, p.above())
  return spot
}

// The crystal takes ten seconds for a turn, the claws twenty the other way; at work five times as fast.
function spDrawPrinter(at, one) {
  const spot = spSpot(at, one)
  if (!spot) return
  const busy = one.beams && Object.keys(one.beams).length > 0
  const dt = Math.min(0.1, (at.now - (one.drawn || at.now)) / 1000)
  one.drawn = at.now
  one.haste = (one.haste || 1) + ((busy ? 5 : 1) - (one.haste || 1)) * Math.min(1, dt * 2.5)
  one.spin = (one.spin || 0) + dt * one.haste
  const yaw = Math.round(one.entity.defaultYaw / 90) * 90
  spPart(at, 'screen', spot, pose => pose.mulPose(BM_AXIS.YP.rotationDegrees(yaw)))
  spPart(at, 'claws', spot, pose => pose.mulPose(BM_AXIS.YP.rotationDegrees(yaw - one.spin * 18)))
  const float = [spot[0], spot[1] + 0.03 * Math.sin(at.now / 1100), spot[2]]
  spPart(at, 'heart', float, pose => pose.mulPose(BM_AXIS.YP.rotationDegrees(one.spin * -54)))
  at.glass.push([float, one.spin * 36, at.light])
}

// How far a wing has to fold: side 1 is the one to +x when the panel looks north.
function spCrowd(level, pos, yaw, side) {
  const a = yaw * 0.0174532925
  const dx = Math.round(Math.cos(a)) * side
  const dz = -Math.round(Math.sin(a)) * side
  const id = (n, up) => String(level.getBlockState(pos.offset(dx * n, up, dz * n)).getBlock().getDescriptionId())
  const near = id(1, 0)
  if (near === 'block.egsf.starlight_panel' || near === 'block.egsf.star_printer' || !level.getBlockState(pos.offset(dx, 1, dz)).isAir()) return SP_FOLDS[0]
  return id(2, 0) === 'block.egsf.starlight_panel' ? SP_FOLDS[1] : 0
}

function spDrawPanel(at, one, night) {
  const spot = spSpot(at, one)
  if (!spot) return
  const yaw = SP_TURNS[String(one.entity.getBlockState().getValue(SP_FACING))]
  if (!one.folds || at.now - one.looked > 500) {
    one.want = [1, -1].map(side => spCrowd(at.level, one.entity.getBlockPos(), yaw, side))
    one.looked = at.now
    if (!one.folds) one.folds = one.want.slice()
  }
  const dt = Math.min(0.1, (at.now - (one.drawn || at.now)) / 1000)
  one.drawn = at.now
  const time = night ? '_night' : '_day'
  spPart(at, 'core' + time, spot, pose => pose.mulPose(BM_AXIS.YP.rotationDegrees(yaw)))
  ;['wing_right', 'wing_left'].forEach((wing, i) => {
    one.folds[i] += (one.want[i] - one.folds[i]) * Math.min(1, dt * 4)
    spPart(at, wing + time, [spot[0], spot[1] + SP_HINGE, spot[2]], pose => {
      pose.mulPose(BM_AXIS.YP.rotationDegrees(yaw))
      pose.mulPose(BM_AXIS.XP.rotationDegrees(SP_TILT))
      pose.mulPose(BM_AXIS.ZP.rotationDegrees(i === 0 ? one.folds[i] : -one.folds[i]))
    })
  })
}

function spDrawAll(event) {
  const mc = SP_MC.getInstance()
  if (!mc.level) return
  const buffers = mc.renderBuffers().bufferSource()
  const at = { pose: event.getPoseStack(), eye: event.getCamera().getPosition(), items: mc.getItemRenderer(), buffers: buffers, level: mc.level, frustum: event.getFrustum(), light: 0, glass: [], now: Date.now() }
  const here = one => !one.entity.isRemoved() && one.entity.getLevel() === mc.level
  const night = mc.level.getDayTime() % 24000 >= 12000
  global.EG_PRINTERS.forEach(one => { if (here(one)) spDrawPrinter(at, one) })
  global.EG_PANELS.forEach(one => { if (here(one)) spDrawPanel(at, one, night) })
  buffers.endBatch()
  at.glass.forEach(g => {            // see-through, so after everything that is seen through it
    at.light = g[2]
    spPart(at, 'crystal', g[0], pose => pose.mulPose(BM_AXIS.YP.rotationDegrees(g[1])))
  })
  buffers.endBatch()
}

// Without Flywheel Create's renderer would draw the barrel. It leaves out what stands on air
// (SafeBlockEntityRenderer#isInvalid), so while block entities are drawn that is what it sees.
function spVeil(stage) {
  const hide = SP_STAGES.AFTER_ENTITIES.equals(stage)
  if (!hide && !SP_STAGES.AFTER_BLOCK_ENTITIES.equals(stage)) return
  global.EG_PRINTERS.forEach(one => {
    if (!one.state) one.state = one.entity.getBlockState()
    if (one.entity.getLevel() && one.entity.getLevel().isClientSide()) one.entity.setBlockState(hide ? SP_AIR : one.state)
  })
}

global.EG_PRINTER_DRAW = event => {
  if (global.EG_PRINTERS.isEmpty() && global.EG_PANELS.isEmpty()) return
  spTry(() => spVeil(event.getStage()))
  if (SP_STAGES.AFTER_BLOCK_ENTITIES.equals(event.getStage())) spTry(() => spDrawAll(event))
  if (SP_STAGE.equals(event.getStage())) spTry(() => spDraw(event))
}

function spQuiet(event) {
  if (String(event.getName()).indexOf('schematicannon_launch_block') < 0) return
  const mc = SP_MC.getInstance()
  const sound = event.getOriginalSound()
  const at = new SP_AT(Math.floor(sound.getX()), Math.floor(sound.getY()), Math.floor(sound.getZ()))
  if (!mc.level || String(mc.level.getBlockState(at).getBlock().getDescriptionId()) !== 'block.egsf.star_printer') return
  event.setSound(null)
  if (Date.now() - spChimed < 170) return          // twenty blocks a second are too many bells
  spChimed = Date.now()
  mc.level.playLocalSound(at.getX() + 0.5, at.getY() + 1, at.getZ() + 0.5, 'minecraft:block.amethyst_block.chime', 'blocks', 0.35, 1.5 + Math.random() * 0.4, false)
}
global.EG_PRINTER_SOUND = event => spTry(() => spQuiet(event))

// On a server's client nobody else clears these; see startup_scripts/eg_star_printer.js.
ClientEvents.tick(event => {
  if (Date.now() % 5000 > 60) return
  ;[global.EG_CANNONS, global.EG_PANELS].forEach(list => list.forEach(one => { if (one.entity.isRemoved()) list.remove(one) }))
})
JEIEvents.hideItems(event => event.hide('egsf:machine_part'))
