// Expedition Guild: name and set bonus lines of 曜星龍魂鎧甲
//
// The pieces are LesRaisins items made with createCustom, which has no KubeJS
// item builder, so the gradient name and the tooltip are added here. A renamed
// piece keeps the player's name. Numbers: eg_dragon_soul_armor.js (startup and
// server). Colours are numbers and texts plain strings, see
// eg_gear_tier_tooltip.js. text.set(0, ...) as in eg_staff_names.js.

const DST_NAMES = { helmet: '曜星龍魂盔', chestplate: '曜星龍魂鎧', leggings: '曜星龍魂護腿', boots: '曜星龍魂靴' }
const DST_STOPS = [[95, 196, 255], [176, 132, 255], [255, 154, 72]]   // ice, star, fire
const DST_GRAY = 0xAAAAAA

function dstColour(t) {
  const at = t * (DST_STOPS.length - 1)
  const i = Math.min(Math.floor(at), DST_STOPS.length - 2)
  const c = DST_STOPS[i].map((v, k) => Math.round(v + (DST_STOPS[i + 1][k] - v) * (at - i)))
  return c[0] * 65536 + c[1] * 256 + c[2]
}

function dstName(name) {
  const chars = name.split('')
  return Text.of({ text: '', italic: false, extra: chars.map((ch, i) => ({ text: ch, color: dstColour(i / (chars.length - 1)) })) })
}

function dstBonus(who, what) {
  return Text.of({ text: '', italic: false, extra: [{ text: who, color: 0xFFFFFF }, { text: what, color: DST_GRAY }] })
}

function dstLines() {
  return [
    Text.of({ text: '三條龍的心跳，聽起來像同一顆星。', color: 0xB084FF, italic: true }),
    Text.of({ text: '穿滿四件：', color: 0xFFD166, italic: false }),
    dstBonus('全員', '　受到的傷害 -15%'),
    dstBonus('前鋒', '　最大生命 +10'),
    dstBonus('銃士', '　移動速度 +10%'),
    dstBonus('奧術師', '　法術強度 +35%、法力 +500')
  ]
}

function dstApply(stack, text, slot) {
  const nbt = stack.nbt
  if (!nbt || String(nbt).indexOf('Name:') < 0) text.set(0, dstName(DST_NAMES[slot]))
  dstLines().forEach(line => text.add(line))
}

ItemEvents.tooltip(event => {
  Object.keys(DST_NAMES).forEach(slot => {
    event.addAdvanced('egsf:dragon_soul_' + slot, (stack, advanced, text) => dstApply(stack, text, slot))
  })
})
