const ZR_PARTS = ['engine', 'hull_1', 'bay_rp1', 'bay_lox', 'hull_2', 'hull_3', 'hull_4', 'tiles', 'nose', 'wing_right', 'wing_left', 'fin_right', 'fin_left']
// part: [start, ticks, where it comes from, in blocks]
const ZR_SHOW = {
  engine: [8, 32, [0, 8, 0]], hull_1: [44, 28, [0, 8, 0]], bay_rp1: [76, 30, [0, 9, 0]], bay_lox: [110, 30, [0, 9, 0]],
  hull_2: [146, 46, [-6, 0, 0]], hull_3: [146, 46, [6, 0, 0]], hull_4: [198, 30, [0, 8, 0]], tiles: [232, 28, [0, 0, 5]], nose: [264, 28, [0, 6, 0]],
  wing_right: [296, 24, [5, 0, 0]], wing_left: [296, 24, [-5, 0, 0]], fin_right: [324, 22, [0, 0, -4]], fin_left: [324, 22, [0, 0, -4]]
}
const ZR_JOINT = { engine: 0.2, hull_1: 1.3, bay_rp1: 2.6, bay_lox: 5.6, hull_2: 5, hull_4: 7.8, tiles: 4, nose: 10.3, wing_right: 2.5, fin_right: 2.6 }
const ZR_FIRE = [366, 446]
const ZR_PT = Java.loadClass('net.minecraft.core.particles.ParticleTypes')
let zrStacks = null
let zrClock = 0
let zrShow = null
let zrOff = false
let zrNote = {}

function zrTry(run) { if (zrOff) return; try { run() } catch (e) { zrOff = true; console.error('[zr] off ' + e) } }
function zrEase(k) { k = Math.max(0, Math.min(1, k)); return 1 - Math.pow(1 - k, 3) }

function zrPart(at, part, x, y, z, how) {
  at.pose.pushPose()
  at.pose.translate(x - at.eye.x(), y - at.eye.y(), z - at.eye.z())
  if (how) how(at.pose)
  at.items.renderStatic(zrStacks[part], BM_CONTEXT.NONE, at.light, BM_OVERLAY, at.pose, at.buffers, at.level, 0)
  at.pose.popPose()
}

function zrCome(at, part, x, y, z, t) {
  const plan = ZR_SHOW[part]
  if (t < plan[0]) return
  const left = 1 - zrEase((t - plan[0]) / plan[1])
  zrPart(at, part, x + plan[2][0] * left, y + plan[2][1] * left, z + plan[2][2] * left, null)
}

function zrDraw(event) {
  const mc = SU_MC.getInstance()
  if (!mc.level || !mc.player) return
  if (!zrStacks) { zrStacks = {}; ZR_PARTS.forEach((p, i) => { zrStacks[p] = Item.of('minecraft:structure_void', `{CustomModelData:${i + 1}}`) }) }
  const buffers = mc.renderBuffers().bufferSource()
  const at = { pose: event.getPoseStack(), eye: event.getCamera().getPosition(), items: mc.getItemRenderer(), buffers: buffers, level: mc.level, light: 15728640 }
  const f = event.getPartialTick()
  if (zrShow) ZR_PARTS.forEach(p => zrCome(at, p, zrShow.x, zrShow.y, zrShow.z, zrClock + f - zrShow.born))
  mc.level.entitiesForRendering().forEach(e => {
    if (String(e.type) !== 'ad_astra:tier_1_rocket') return
    if (!zrNote.e) { zrNote.e = true; console.info('[zr] rocket entity seen, y ' + e.y) }
    const p = e.getPosition(f)
    ZR_PARTS.forEach(part => zrPart(at, part, p.x(), p.y(), p.z(), null))
  })
  buffers.endBatch()
}

function zrTick(player) {
  zrClock++
  if (!zrShow) return
  const t = zrClock - zrShow.born
  const level = player.level
  const off = s => (Math.random() - 0.5) * s
  Object.keys(ZR_JOINT).forEach(part => {
    if (t !== ZR_SHOW[part][0] + ZR_SHOW[part][1] - 2) return
    for (let i = 0; i < 26; i++) {
      let a = i / 26 * 6.283
      level.spawnParticles(ZR_PT.ELECTRIC_SPARK, true, zrShow.x + Math.cos(a) * (part === "nose" ? 0.7 : 2), zrShow.y + ZR_JOINT[part], zrShow.z + Math.sin(a) * (part === "nose" ? 0.7 : 2), Math.cos(a), 0.3 + off(0.5), Math.sin(a), 0, 0.5)
    }
  })
  if (t > ZR_FIRE[0] && t < ZR_FIRE[1]) {
    for (let i = 0; i < 14; i++) level.spawnParticles(ZR_PT.FLAME, true, zrShow.x + off(3), zrShow.y + 0.1 + Math.random() * 0.4, zrShow.z + off(0.7), off(1), 0.02, off(1), 0, 0.45)
    level.spawnParticles(ZR_PT.LAVA, true, zrShow.x, zrShow.y + 0.2, zrShow.z, 0, 0, 0, 0, 1)
    for (let i = 0; i < 7; i++) { let a = Math.random() * 6.283; let v = 0.35 + Math.random() * 0.4; level.spawnParticles(i < 3 ? ZR_PT.CAMPFIRE_COSY_SMOKE : ZR_PT.CLOUD, true, zrShow.x + Math.cos(a) * 2.4, zrShow.y + 0.2, zrShow.z + Math.sin(a) * 1.4, Math.cos(a), 0.1, Math.sin(a), 0, i < 3 ? v * 0.5 : v) }
  }
  if (t === 340) console.info('[zr] fps ' + SU_MC.getInstance().getFps())
}

NetworkEvents.dataReceived('zz_rocket', event => {
  const d = event.data
  zrShow = d.getBoolean('on') ? { x: d.getDouble('x'), y: d.getDouble('y'), z: d.getDouble('z'), born: zrClock } : null
})
ClientEvents.tick(event => { if (event.player) zrTry(() => zrTick(event.player)) })
global.ZZ_ROCKET = event => { if (BM_STAGE.equals(event.getStage())) zrTry(() => zrDraw(event)) }
