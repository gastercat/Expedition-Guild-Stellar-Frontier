// Expedition Guild: guild tier lines on class gear tooltips
//
// The frame round the slot (eg_tier_slots.js) has one picture for each letter, so the chapters in between share
// a colour (E and E★ are both orange). Two lines say what the gear is and who
// may use it at full strength (Project Maintainer, 2026-12-08):
//   裝備等級：D · 弦月                 the rank of the chapter that hands it out
//   公會權限要求：前鋒 · E★ · 餘燼 以上   class and rank needed (one chapter
//                                       earlier: you get it while playing
//                                       that chapter)
// The rule itself is kubejs/startup_scripts/eg_weapon_penalty.js; its tables
// come through global.EG_GEAR, so the tooltip cannot drift from the penalty.
//
// GT_* below keep in step with kubejs/server_scripts/eg_guild_tier.js
// (all twelve; 墜星 is the first above C★). A rank with a gradient has one
// colour per letter; color is what its loot beam takes.
// Colours are numbers and every text part is a plain string, never one built
// with +: a string built in JS is a Rhino ConsString, and inside Text.of a
// built colour string turned black (VERIFIED_FORMATS.md, KubeJS 註冊自訂法杖).
//
// Sources (kubejs-forge-2001.6.5, javap): ItemTooltipEventJS#add(Ingredient,
// Object) and #addAdvanced(Ingredient, StaticTooltipHandlerFromJS), whose
// handler gets (ItemStack, boolean advanced, List<Object> text). Guns are one
// item, tacz:modern_kinetic_gun, told apart by the GunId tag
// (kubejs/data/egsf/functions/class/grant/gunner.mcfunction).
// First use of addAdvanced in this repo: confirm in game.

const GT_TOOLTIP_RANKS = [
  { letter: 'F', stars: '', title: '微塵', color: 0xA0A5B1, star: 0xFFD700 },
  { letter: 'E', stars: '', title: '餘燼', color: 0xE06D3B, star: 0xFFD700 },
  { letter: 'E', stars: '★', title: '餘燼', color: 0xE06D3B, star: 0xFFD700 },
  { letter: 'D', stars: '', title: '弦月', color: 0x5CE1E6, star: 0xFFD700 },
  { letter: 'D', stars: '★', title: '弦月', color: 0x5CE1E6, star: 0xFFD700 },
  { letter: 'C', stars: '', title: '曜星', color: 0xFFD166, star: 0xFFFFFF },
  { letter: 'C', stars: '★', title: '曜星', color: 0xFFD166, star: 0xFFFFFF },
  { letter: 'B', stars: '', title: '輝日', color: 0xFF4D6D, star: 0xFFD700 },
  { letter: 'B', stars: '★', title: '輝日', color: 0xFF4D6D, star: 0xFFD700 },
  { letter: 'A', stars: '', title: '超新星', color: 0xC77DFF, gradient: [0xC77DFF, 0xFF70A6] },
  { letter: 'A', stars: '★', title: '超新星', color: 0xC77DFF, gradient: [0xC77DFF, 0xFF70A6] },
  { letter: 'S', stars: '', title: '奇點', color: 0x00F5D4, gradient: [0x9D4EDD, 0x00F5D4, 0xFFE66D] }  // the purple lighter than on the name tag: #7B2CBF is too dark on a tooltip
]
const GT_TOOLTIP_CLASSES = { vanguard: '前鋒', gunner: '銃士', arcanist: '奧術師', all: '全職業' }
const GT_TOOLTIP_GRAY = 0xAAAAAA
const GT_TOOLTIP_WHITE = 0xFFFFFF

// The colour at t (0 to 1) along the stops.
function gtTooltipBlend(stops, t) {
  const at = Math.min(Math.floor(t * (stops.length - 1)), stops.length - 2)
  const k = t * (stops.length - 1) - at
  return [16, 8, 0].reduce((sum, shift) => {
    let from = stops[at] >> shift & 255
    let to = stops[at + 1] >> shift & 255
    return sum + (Math.round(from + (to - from) * k) << shift)
  }, 0)
}

function gtTooltipGradient(text, stops) {
  return text.split('').map((letter, i) => ({ text: letter, color: gtTooltipBlend(stops, i / (text.length - 1)), bold: true }))
}

function gtTooltipRankParts(chapter) {
  const rank = GT_TOOLTIP_RANKS[Math.max(0, Math.min(chapter, GT_TOOLTIP_RANKS.length - 1))]
  if (rank.gradient) return gtTooltipGradient(`${rank.letter}${rank.stars} · ${rank.title}`, rank.gradient)
  const parts = [{ text: rank.letter, color: rank.color }]
  if (rank.stars) parts.push({ text: rank.stars, color: rank.star })
  parts.push({ text: ' · ', color: rank.color })
  parts.push({ text: rank.title, color: rank.color })
  return parts
}

function gtTooltipLines(cls, chapter) {
  const level = [{ text: '裝備等級：', color: GT_TOOLTIP_GRAY }].concat(gtTooltipRankParts(chapter))
  const need = [{ text: '公會權限要求：', color: GT_TOOLTIP_GRAY },
    { text: GT_TOOLTIP_CLASSES[cls], color: GT_TOOLTIP_WHITE },
    { text: ' · ', color: GT_TOOLTIP_WHITE }]
    .concat(gtTooltipRankParts(chapter - 1))
    .concat([{ text: ' 以上', color: GT_TOOLTIP_GRAY }])
  return [
    Text.of({ text: '', italic: false, extra: level }),
    Text.of({ text: '', italic: false, extra: need })
  ]
}

function gtTooltipScaleLine(scale) {
  return Text.of({ text: '', italic: false, extra: [
    { text: '公會限制：', color: GT_TOOLTIP_GRAY },
    { text: '實際傷害是面板的 ', color: GT_TOOLTIP_WHITE },
    { text: String(Math.round(scale * 100)), color: GT_TOOLTIP_WHITE },
    { text: '%', color: GT_TOOLTIP_WHITE }
  ] })
}

// 落日 is a gun and has no durability bar; its wear waits for the other forms.
function gtTooltipRepairLine() {
  return Text.of({ text: '', italic: false, extra: [
    { text: '維修：', color: GT_TOOLTIP_GRAY },
    { text: '先變成別的型態，再拿去公會維修台', color: GT_TOOLTIP_WHITE }
  ] })
}

// 墜星: the number everybody sees, and for the creative one that it is meant.
function gtTooltipForceLine(meant) {
  const label = meant ? '實際威力：' : '標示威力：'
  const parts = [{ text: label, color: GT_TOOLTIP_GRAY }].concat(gtTooltipGradient('1.6×10²²', [0xFF9DEB, 0xFFE66D]))
  if (meant) parts.push({ text: '（只在創造模式有效）', color: 0xFF5A5A })
  return Text.of({ text: '', italic: false, extra: parts })
}

// The rest of what the guild has to say about it (Project Maintainer, 2026-12-24).
// Its category, 星界工程奇蹟, is TaCZ's own line: tacz.type.egsf_wonder.name.
function gtTooltipWonderLines(meant) {
  const line = (label, rest) => Text.of({ text: '', italic: false, extra: [{ text: label, color: GT_TOOLTIP_GRAY }].concat(rest) })
  return [
    line('建議使用場所：', [{ text: '其他維度', color: GT_TOOLTIP_WHITE }]),
    gtTooltipForceLine(meant),
    Text.of({ text: '「公會不承擔任何因天體消失而產生的賠償責任。」', italic: true, color: GT_TOOLTIP_GRAY })
  ]
}

ItemEvents.tooltip(event => {
  const gear = global.EG_GEAR
  if (!gear) return
  // addAdvanced so gear.gearOf can read the NBT: EgGear, or a weapon's step.
  // Items that only count as gear with an EgGear tag (the Ch6 dragonbone bow)
  // are registered too.
  const ids = Object.keys(gear.items)
  Object.keys(gear.nbtItems || {}).forEach(tag => {
    const item = gear.nbtItems[tag].item
    if (item && ids.indexOf(item) < 0) ids.push(item)
  })
  ids.forEach(id => {
    event.addAdvanced(id, (stack, advanced, text) => {
      const g = gear.gearOf ? gear.gearOf(stack) : gear.items[id]
      if (!g) return
      gtTooltipLines(g.cls, g.chapter).forEach(line => text.add(line))
    })
  })
  // Not guild gear, only held back until a chapter: no gear level, just the rank.
  const limited = gear.limited || {}
  Object.keys(limited).forEach(id => {
    event.addAdvanced(id, (stack, advanced, text) => text.add(gtTooltipLines(limited[id].cls, limited[id].chapter)[1]))
  })
  event.addAdvanced('tacz:modern_kinetic_gun', (stack, advanced, text) => {
    const gun = gear.gunOf(stack)
    if (!gun || gun.chapter === undefined) return
    gtTooltipLines(gun.cls, gun.chapter).forEach(line => text.add(line))
    if (gun.id === 'egsf:setting_sun') text.add(gtTooltipRepairLine())
    if (gun.id === 'egsf:falling_star') gtTooltipWonderLines(global.EG_FALLING_STAR.isTrue(stack)).forEach(line => text.add(line))
    // TaCZ's tooltip shows the gun pack's damage, before the guild's scale.
    const scale = gear.gunScale ? gear.gunScale[gun.id] : undefined
    if (scale !== undefined) text.add(gtTooltipScaleLine(scale))
  })
})
