// Expedition Guild: Arcanist Ch6 staff 霜淵聖諭 · 凜冬 (egsf:ice_dragonsteel_staff)
//
// docs/design/12 §2: ice dragonsteel goes to the Arcanist, for crowd
// control, slows, shields and frost spells. The Ch6 quest 鍛造部：冰龍鋼法器
// trades 日冕聖裁 · 焚天 (egsf:corona_judgment) and 2 ice dragonsteel ingots
// for this staff (function egsf:forge/ch6_ice_staff). Since 2026-12-28 it takes 凝天
// (egsf:corona_ice_staff) instead, see eg_arcanist_staffs.js.
//
// Stats (Project Maintainer, 2026-12-10: "about +20% all round", like the
// Vanguard's Ch6 sword at +21% DPS). Ch5 corona_judgment for comparison:
// - spell power +18% (Ch5 +12%)
// - ice spell power +20% (Ch5 had fire +15%; the fire bonus is not kept)
// - cast time reduction +12%, cooldown reduction +12% (Ch5 10% each)
// - attack damage 9 (+8 on the player's base 1; Ch5 8), attack speed -2.5
// Magic attributes use multiply_base like Iron's own staves, as Ch5.
// Its skill, a Frostwave when the holder casts a spell, is in
// kubejs/server_scripts/eg_frost_staff.js.
//
// Name: a gradient from 冰龍鋼藍 to 霜白, one colour per character, as Ch5
// (霜淵聖諭 · 凜冬, approved by the Project Maintainer, 2026-12-10).
//
// Since 2026-12-28 it has a new look, after a picture by Rei: eg_arcanist_staffs.js
// (winter) and scripts/art/build_winter_staff.py.
//
// Sources: as eg_corona_staff.js (kubejs-forge-2001.6.5, javap; confirmed in
// game for the Ch5 staff): StartupEvents.registry('item'), modifyAttribute,
// parentModel, unstackable, rarity, tooltip, formattedDisplayName, Text.of.
// irons_spellbooks:ice_spell_power: Iron's AttributeRegistry (3.16.4).
// Names are prefixed with frost because startup scripts share one scope.
//
// Item type irons_spells_js:staff (2026-12-13, Project Maintainer: hold it
// upright like Iron's blood staff): CustomStaff extends Iron's StaffItem, so
// the arm is raised (StaffArmPose) and right-click casts the selected spell,
// as with the Ch2-4 staves. setTier takes the attributes; modifyAttribute only
// works on KubeJS's own BasicItemJS. So does formattedDisplayName, so the name
// comes from the lang files and kubejs/client_scripts/eg_staff_names.js puts
// the gradient back in the tooltip. Source: irons_spells_js 6.5-3.16-r3,
// CustomStaff$Builder, javap. setEnchantmentValue(0): the enchanting table
// keeps refusing it, as before (the builder's default is 20).

const FROST_STAFF_ID = 'egsf:ice_dragonsteel_staff'
const FROST_STAFF_NAME = '霜淵聖諭 · 凜冬'
const FROST_STAFF_BLUE = [95, 211, 255]    // 冰龍鋼藍 #5FD3FF
const FROST_STAFF_WHITE = [242, 251, 255]  // 霜白 #F2FBFF

// Colours as RGB numbers: a colour string built in JS comes out #000000
// (eg_corona_staff.js, probe 2026-12-08).
function frostStaffRgb(rgb) {
  const c = rgb.map(v => Math.max(0, Math.min(255, Math.round(v))))
  return c[0] * 65536 + c[1] * 256 + c[2]
}

function frostStaffName() {
  const chars = FROST_STAFF_NAME.split('')
  const last = chars.length - 1
  const parts = chars.map((ch, i) => {
    const t = last > 0 ? i / last : 0
    const rgb = FROST_STAFF_BLUE.map((b, k) => b + (FROST_STAFF_WHITE[k] - b) * t)
    return { text: ch, color: frostStaffRgb(rgb) }
  })
  return Text.of({ text: '', italic: false, extra: parts })
}

global.EG_STAFF_NAMES = global.EG_STAFF_NAMES || {}
global.EG_STAFF_NAMES[FROST_STAFF_ID] = frostStaffName()

StartupEvents.registry('item', event => {
  event.create(FROST_STAFF_ID, 'irons_spells_js:staff')
    .modelJson(global.EG_ARCANIST_STAFF_ITEM('winter'))
    .unstackable()
    .rarity('epic')
    .tooltip(Text.of({ text: '冬天不是季節，是它下的命令。', color: 'aqua', italic: true }))
    .tooltip(Text.of({ text: '以冰龍鋼為骨、冰龍心為芯，', color: 'gray', italic: true }))
    .tooltip(Text.of({ text: '每念一道咒，腳下就結一圈霜。', color: 'gray', italic: true }))
    .setEnchantmentValue(0)
    .setTier(tier => tier
      .setDamage(8)
      .setSpeed(-2.5)
      .addAttribute('irons_spellbooks:spell_power', 0.18, 'multiply_base')
      .addAttribute('irons_spellbooks:ice_spell_power', 0.20, 'multiply_base')
      .addAttribute('irons_spellbooks:cast_time_reduction', 0.12, 'multiply_base')
      .addAttribute('irons_spellbooks:cooldown_reduction', 0.12, 'multiply_base'))
})
