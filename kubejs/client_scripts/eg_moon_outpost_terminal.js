// Expedition Guild: what floats over the repair terminal of the outpost on the moon
//
// server_scripts/eg_moon_outpost_terminal.js tells who is near, once a second, how far it is:
// 'egsf_outpost' { x, y, z, given, power, panels, grade }. Everything faces the player.
// Drawing: renderStatic and the camera as in eg_rocket_stand.js, text: flText of
// eg_falling_star.js. Client scripts share one scope (BM_*, FL_*).

const OT_FAR = 14
const OT_SMALL = 0.014
const OT_BOARD = 0.85
const OT_LIVE = 60                  // ticks without word
const OT_GOLD = 0xFFFFD65C | 0
const OT_CYAN = 0xFF8FF4FA | 0
const OT_WHITE = 0xFFF2F6FF | 0
const OT_GREEN = 0xFFA8FFC8 | 0
let otNews = null
let otClock = 0
let otOff = false
const otStacks = {}

function otTry(run) {
  if (otOff) return
  try { run() } catch (e) {
    otOff = true
    console.error('[eg_moon_outpost_terminal] off: ' + e)
  }
}

NetworkEvents.dataReceived('egsf_outpost', event => {
  const d = event.data
  otNews = { x: d.getInt('x'), y: d.getInt('y'), z: d.getInt('z'), given: String(d.getString('given')).split(',').map(Number), power: d.getInt('power'), panels: d.getInt('panels'), grade: String(d.getString('grade')), work: String(d.getString('work')), fight: d.getBoolean('fight'), held: d.getBoolean('held'), sphere: d.getBoolean('sphere'), cell: d.getInt('cell'), at: otClock }
})

ClientEvents.tick(event => { otClock++ })

function otWords(at, text, x, y, size, colour) {
  at.pose.pushPose()
  at.pose.translate(x, y, 0.02)
  at.pose.scale(OT_SMALL * size, -OT_SMALL * size, OT_SMALL)
  flText(at, text, -at.font.width(text) / 2, 0, 1, colour)
  at.pose.popPose()
}

function otNeed(at, need, have, i) {
  const x = (i % 4) * 0.48 - 0.72
  const y = i < 4 ? 0.62 : 0.12
  if (!otStacks[need.item]) otStacks[need.item] = Item.of(need.item)
  at.pose.pushPose()
  at.pose.translate(x, y + 0.14, 0)
  at.pose.scale(0.3, 0.3, 0.06)
  at.items.renderStatic(otStacks[need.item], BM_CONTEXT.GUI, 15728880, BM_OVERLAY, at.pose, at.buffers, at.level, 0)
  at.pose.popPose()
  otWords(at, have >= need.count ? '齊了' : `${have}/${need.count}`, x, y - 0.03, 0.9, have >= need.count ? OT_GREEN : OT_WHITE)
}

function otBoard(at) {
  if (otNews.grade === 'building') return otWords(at, '修復中……', 0, 0.5, 2, OT_CYAN)
  if (otNews.fight) return otWords(at, otNews.grade === 'p' || otNews.grade === 'c' ? '守住三邊' : '守住供氧', 0, 0.5, 2, OT_GOLD)
  if (!otNews.work) return otCalm(at)
  const work = global.EG_OUTPOST_WORKS[otNews.work]
  const needs = work.needs
  const share = Math.min(1, otNews.power / work.power)
  if (share >= 1 && needs.every((need, i) => otNews.given[i] >= need.count)) return otWords(at, '點一下，啟動', 0, 0.5 + 0.03 * Math.sin(Date.now() / 300), 2.4, OT_GOLD)
  otWords(at, work.title, 0, 1.28, 1.3, OT_GOLD)
  otWords(at, `電力 ${Math.floor(share * 100)}%　星光板 ${otNews.panels}/4`, 0, 1.08, 1, share >= 1 ? OT_GREEN : OT_CYAN)
  needs.forEach((need, i) => otNeed(at, need, otNews.given[i], i))
}

function otCalm(at) {
  otWords(at, '供氧正常　20 度', 0, 0.35, 1.4, OT_CYAN)
  otWords(at, otNews.sphere && otNews.grade === 'p' ? '星象儀缺一顆核心　去東邊倉庫找' : otNews.grade === 'p' || otNews.grade === 'c' ? (otNews.held ? `電池 ${otNews.cell}%　警報正常` : `電池 ${otNews.cell}%　點兩下開始守備戰`) : '外面有動靜　點兩下開始守備戰', 0, 0.12, 1, OT_GOLD)
}

function otDraw(event) {
  const mc = BM_MC.getInstance()
  if (!mc.level || !otNews || otClock - otNews.at > OT_LIVE || String(mc.level.dimension) !== 'ad_astra:moon') return
  const camera = event.getCamera()
  const eye = camera.getPosition()
  const spot = [otNews.x + 0.5 - eye.x(), otNews.y + 1.5 - eye.y(), otNews.z + 0.5 - eye.z()]
  if (Math.sqrt(spot[0] * spot[0] + spot[1] * spot[1] + spot[2] * spot[2]) > OT_FAR) return
  const buffers = mc.renderBuffers().bufferSource()
  const at = { pose: event.getPoseStack(), items: mc.getItemRenderer(), font: mc.font, buffers: buffers, level: mc.level }
  at.pose.pushPose()
  at.pose.translate(spot[0], spot[1], spot[2])
  at.pose.mulPose(BM_AXIS.YP.rotationDegrees(180 - camera.getYRot()))
  at.pose.scale(OT_BOARD, OT_BOARD, OT_BOARD)
  otBoard(at)
  at.pose.popPose()
  buffers.endBatch()
}
global.EG_OUTPOST_DRAW = event => { if (BM_STAGE.equals(event.getStage())) otTry(() => otDraw(event)) }
