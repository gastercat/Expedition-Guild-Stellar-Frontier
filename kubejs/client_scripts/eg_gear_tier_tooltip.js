// Expedition Guild: guild tier lines on class gear tooltips
//
// Item Borders colours gear by its chapter, but the chapters in between share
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
// (chapters 0-6: the Ch6 Fire Dragonsteel Star-Forged is the first Ch6 gear).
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
  { letter: 'C', stars: '★', title: '曜星', color: 0xFFD166, star: 0xFFFFFF }
]
const GT_TOOLTIP_CLASSES = { vanguard: '前鋒', gunner: '銃士', arcanist: '奧術師', all: '全職業' }
const GT_TOOLTIP_GRAY = 0xAAAAAA
const GT_TOOLTIP_WHITE = 0xFFFFFF

function gtTooltipRankParts(chapter) {
  const rank = GT_TOOLTIP_RANKS[Math.max(0, Math.min(chapter, GT_TOOLTIP_RANKS.length - 1))]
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
    // TaCZ's tooltip shows the gun pack's damage, before the guild's scale.
    const scale = gear.gunScale ? gear.gunScale[gun.id] : undefined
    if (scale !== undefined) text.add(gtTooltipScaleLine(scale))
  })
})
