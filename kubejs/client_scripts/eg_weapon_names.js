// Expedition Guild: the first lines of a guild weapon's tooltip
//
// 星律 · 炎 C★        the series in its colours, and the guild tier of the weapon
// 「星殞」            the title of this step
//
// Names: startup_scripts/eg_weapon_series.js. The tier is that of the line 裝備等級 (eg_gear_tier_tooltip.js). A weapon that
// was handed out before 2027-01-03 has its old name written into it and is shown by the new one all the same: what the
// guild writes is letter by letter ("extra"), what a player writes at an anvil is not, and that stays.
// An Apotheosis affix makes a name of its own; it is left alone, it already has the series in it (the lang files).
// The transforming weapon keeps the names of its forms, and only the tier is put behind them.
//
// Source: addAdvanced, as in eg_gear_tier_tooltip.js; text is a Java List (ItemTooltipEventJS), so set(0, ...) is the name.
// StaffItem ignores KubeJS's formattedDisplayName, which is why staffs are named here at all.

function wnTier(chapter) {
  const rank = GT_TOOLTIP_RANKS[Math.max(0, Math.min(chapter, GT_TOOLTIP_RANKS.length - 1))]
  const parts = [{ text: ' ', bold: false }]
  if (rank.gradient) return parts.concat(gtTooltipGradient(`${rank.letter}${rank.stars || ' '}`, rank.gradient))
  parts.push({ text: rank.letter, color: rank.color, bold: true })
  if (rank.stars) parts.push({ text: rank.stars, color: rank.star })
  return parts
}

function wnBlend(one, t) { return [16, 8, 0].reduce((sum, shift, i) => sum + (Math.round(one.from[i] + (one.to[i] - one.from[i]) * t) << shift), 0) }

function wnName(one, chapter) {
  const letters = one.name.split('')
  const parts = letters.map((letter, i) => ({ text: letter, color: wnBlend(one, i / (letters.length - 1)) }))
  return Text.of({ text: '', italic: false, extra: parts.concat(wnTier(chapter)) })
}

// Whether the name is the player's, or has an affix in it.
function wnTaken(stack) {
  const nbt = stack.nbt
  if (!nbt) return false
  const name = nbt.contains('display') ? String(nbt.getCompound('display').getString('Name')) : ''
  return name !== '' && name.indexOf('"extra"') < 0 || nbt.contains('affix_data') && nbt.getCompound('affix_data').contains('name')
}

// What a title is for this very stack: the cat in the lantern has its own (eg_soul_lantern.js).
function wnTitle(stack, one) { return one.title === '歸魂' && stack.nbt && stack.nbt.getBoolean('EgCat') ? '喵魂' : one.title }

function wnShow(stack, text) {
  const one = global.EG_SERIES_OF(stack)
  const gear = global.EG_GEAR.gunOf(stack) || global.EG_GEAR.gearOf(stack)
  if (!gear || gear.chapter === undefined) return
  const title = one ? wnTitle(stack, one) : null
  if (one && !wnTaken(stack)) text.set(0, wnName(one, gear.chapter))
  if (title) text.add(1, Text.of({ text: `「${title}」`, color: 'gray', italic: true }))
}

// The forms: whatever the name is, the tier goes behind it.
function wnForm(stack, text) {
  const gear = global.EG_GEAR.gunOf(stack) || global.EG_GEAR.gearOf(stack)
  if (!gear || gear.chapter === undefined) return
  const line = Text.of({ text: '', extra: wnTier(gear.chapter) })
  text.set(0, Text.empty().append(text.get(0)).append(line))
}

const WN_FORM_GUN = 'egsf:setting_sun'

ItemEvents.tooltip(event => {
  const ids = Object.keys(global.EG_SERIES).filter(key => !key.startsWith('gun:') && !key.startsWith('gear:'))
  ids.concat(['iceandfire:dragonbone_bow']).forEach(id => event.addAdvanced(id, (stack, advanced, text) => wnShow(stack, text)))
  event.addAdvanced('tacz:modern_kinetic_gun', (stack, advanced, text) => (stack.nbt && String(stack.nbt.getString('GunId')) === WN_FORM_GUN ? wnForm : wnShow)(stack, text))
  const items = global.EG_GEAR.items
  Object.keys(items).filter(id => items[id].form).forEach(id => event.addAdvanced(id, (stack, advanced, text) => wnForm(stack, text)))
  // rank S: the whole name in its colours (eg_broken_staff_item.js)
  Object.keys(global.EG_STAFF_NAMES || {}).filter(id => !global.EG_SERIES[id]).forEach(id => {
    event.addAdvanced(id, (stack, advanced, text) => { if (!wnTaken(stack)) text.set(0, global.EG_STAFF_NAMES[id]) })
  })
})
