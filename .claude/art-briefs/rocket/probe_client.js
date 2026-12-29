const ZR_PARTS = ['engine', 'hull_1', 'bay_rp1', 'hull_2', 'bay_lox', 'hull_3', 'hull_4', 'tiles', 'nose', 'fin_1', 'fin_2', 'fin_3', 'fin_4']
// part: [start, ticks, how it comes, colour of its flash]
const ZR_SHOW = {
  engine: [10, 34, 'down'], hull_1: [50, 26, 'down'], bay_rp1: [80, 30, 'side'], hull_2: [114, 24, 'down'], bay_lox: [142, 30, 'side'],
  hull_3: [178, 26, 'down'], hull_4: [208, 26, 'down'], tiles: [240, 20, 'ring'], nose: [264, 34, 'turn'],
  fin_1: [304, 22, 'fin'], fin_2: [304, 22, 'fin'], fin_3: [304, 22, 'fin'], fin_4: [304, 22, 'fin']
}
const ZR_JOINT = { engine: 0.3, hull_1: 2.4, bay_rp1: 3.4, hull_2: 5.4, bay_lox: 6, hull_3: 8.25, hull_4: 9.1, tiles: 10.2, nose: 10.5, fin_1: 3 }
const ZR_FIRE = [350, 430]
const ZR_OUT = { fin_1: [0, -1], fin_2: [1, 0], fin_3: [0, 1], fin_4: [-1, 0] }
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
  const raw = (t - plan[0]) / plan[1]
  const k = zrEase(raw)
  const left = 1 - k
  if (plan[2] === 'side') return zrPart(at, part, x + (part === 'bay_lox' ? 9 : -9) * zrEase(1 - Math.min(1, raw * 1.3)), y + 1.2 * zrEase(1 - Math.max(0, (raw - 0.6) / 0.4)), z, null)
  if (plan[2] === 'fin') return zrPart(at, part, x + ZR_OUT[part][0] * 5 * left, y, z + ZR_OUT[part][1] * 5 * left, null)
  if (plan[2] === 'ring') return zrPart(at, part, x, y, z, pose => { pose.mulPose(BM_AXIS.YP.rotation(3 * left)); pose.scale(1 + 1.6 * left, 1, 1 + 1.6 * left) })
  zrPart(at, part, x, y + 9 * left, z, pose => pose.mulPose(BM_AXIS.YP.rotation((plan[2] === 'turn' ? 6.283 : 1.57) * left)))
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
      level.spawnParticles(ZR_PT.ELECTRIC_SPARK, true, zrShow.x + Math.cos(a) * 1.1, zrShow.y + ZR_JOINT[part], zrShow.z + Math.sin(a) * 1.1, Math.cos(a), 0.3 + off(0.5), Math.sin(a), 0, 0.5)
    }
  })
  if (t > ZR_FIRE[0] && t < ZR_FIRE[1]) {
    for (let i = 0; i < 14; i++) level.spawnParticles(ZR_PT.FLAME, true, zrShow.x + off(0.7), zrShow.y + 0.1 + Math.random() * 0.4, zrShow.z + off(0.7), off(1), 0.02, off(1), 0, 0.45)
    level.spawnParticles(ZR_PT.LAVA, true, zrShow.x, zrShow.y + 0.2, zrShow.z, 0, 0, 0, 0, 1)
    for (let i = 0; i < 7; i++) { let a = Math.random() * 6.283; let v = 0.35 + Math.random() * 0.4; level.spawnParticles(i < 3 ? ZR_PT.CAMPFIRE_COSY_SMOKE : ZR_PT.CLOUD, true, zrShow.x + Math.cos(a) * 1.4, zrShow.y + 0.2, zrShow.z + Math.sin(a) * 1.4, Math.cos(a), 0.1, Math.sin(a), 0, i < 3 ? v * 0.5 : v) }
  }
  if (t === 142 + 60) console.info('[zr] fps ' + SU_MC.getInstance().getFps())
}

NetworkEvents.dataReceived('zz_rocket', event => {
  const d = event.data
  zrShow = d.getBoolean('on') ? { x: d.getDouble('x'), y: d.getDouble('y'), z: d.getDouble('z'), born: zrClock } : null
})
ClientEvents.tick(event => { if (event.player) zrTry(() => zrTick(event.player)) })
global.ZZ_ROCKET = event => { if (BM_STAGE.equals(event.getStage())) zrTry(() => zrDraw(event)) }
