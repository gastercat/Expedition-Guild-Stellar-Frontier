// Expedition Guild: shows the 星紋 on an engraved weapon's tooltip
//
// The tag and the texts come from kubejs/startup_scripts/eg_engravings.js
// (global.EG_ENGRAVING), so nothing is written into the weapon's Lore and a
// new engraving over an old one needs no clean-up.
// Source: addAdvanced with a (stack, advanced, text) handler, as in
// eg_gear_tier_tooltip.js.

const ET_ITEMS = ['iceandfire:dragonbone_bow', 'tacz:modern_kinetic_gun', 'egsf:ice_dragonsteel_staff', 'egsf:starfall_staff', 'egsf:moonprayer_staff', 'egsf:yuheng_staff', 'celestisynth:rainfall_serenity']
// and every form of the transforming weapon
global.EG_FORM_SETS.forEach(set => set.forEach(form => ET_ITEMS.push(form.id)))

function etLines(stack, text) {
  const key = global.EG_ENGRAVING ? global.EG_ENGRAVING.of(stack) : null
  if (!key) return
  const e = global.EG_ENGRAVING.list[key]
  text.add(Text.of({ text: '', italic: false, extra: [{ text: '星紋：', color: 'gray' }, { text: e.name, color: e.rare ? 'gold' : 'light_purple' }] }))
  text.add(Text.of({ text: e.desc, color: 'dark_purple', italic: true }))
  const gun = global.EG_GEAR ? global.EG_GEAR.gunOf(stack) : null
  if (gun && gun.id === 'egsf:setting_sun') text.add(Text.of({ text: '落日的箭不會觸發，換成別的型態才會。', color: 'dark_gray' }))
}

ItemEvents.tooltip(event => {
  ET_ITEMS.forEach(id => {
    event.addAdvanced(id, (stack, advanced, text) => etLines(stack, text))
  })
})
