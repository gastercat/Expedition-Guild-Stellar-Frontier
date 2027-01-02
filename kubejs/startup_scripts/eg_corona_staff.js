// Expedition Guild: Arcanist Ch5 staff 日冕聖裁 · 焚天 (egsf:corona_judgment)
//
// The last step of the Arcanist staff ladder (decided 2026-12-08 with the
// Project Maintainer): Ch2-4 use Iron's Spells' own staves, Ch5 is this
// guild-made fire dragon staff. It has to beat the Ch4 element staves
// (Iron's 3.16.4 StaffTier: one school +15%, spell power +5%, cast time or
// cooldown -10%):
// - spell power +12% (Project Maintainer: "a little more", up from 10%)
// - fire spell power +15%
// - cast time reduction +10%, cooldown reduction +10%
// - 8 attack damage and attack speed -2.5, the same as the Pyrium Staff
// Magic attributes use multiply_base like Iron's own staves (StaffTier,
// AttributeModifier$Operation.MULTIPLY_BASE). Attack damage is +7 on top of
// the player's base 1, so the tooltip reads +7 and a hit deals 8.
//
// Name: a gradient from 烈陽金 to 熾焰紅, one colour per character
// (Project Maintainer). formattedDisplayName keeps the colours; a lang entry
// would be plain text. The name is therefore the same in every language; the
// lang files still carry it for commands and JEI search.
//
// Since 2026-12-28 it has a new look, after a picture by Rei: eg_arcanist_staffs.js
// (corona_fire) and scripts/art/build_corona_new_staff.py.
//
// Sources (kubejs-forge-2001.6.5, javap):
// - StartupEvents.registry('item') and event.create, as in
//   eg_elemental_surge.js.
// - ItemBuilder.modifyAttribute(ResourceLocation, String, double, Operation):
//   BasicItemJS#getDefaultAttributeModifiers applies them in the main hand.
// - ItemBuilder.parentModel, unstackable, rarity, tooltip;
//   BuilderBase.formattedDisplayName(Component).
// - Text.of(map) reads text, color, italic and extra (TextWrapper.of).
// First use of all of these: confirm the name, lore and stats in game.
//
// Item type irons_spells_js:staff (2026-12-13, Project Maintainer: hold it
// upright like Iron's blood staff): CustomStaff extends Iron's StaffItem, so
// the arm is raised (StaffArmPose) and right-click casts the selected spell,
// as with the Ch2-4 staves. setTier takes the attributes; modifyAttribute only
// works on KubeJS's own BasicItemJS. So does formattedDisplayName, so the name
// comes from the lang files and kubejs/client_scripts/eg_weapon_names.js puts
// the colours back in the tooltip. Source: irons_spells_js 6.5-3.16-r3,
// CustomStaff$Builder, javap. setEnchantmentValue(0): the enchanting table
// keeps refusing it, as before (the builder's default is 20).

const CORONA_ID = 'egsf:corona_judgment'

StartupEvents.registry('item', event => {
  event.create(CORONA_ID, 'irons_spells_js:staff')
    .modelJson(global.EG_ARCANIST_STAFF_ITEM('corona_fire'))
    .unstackable()
    .rarity('epic')
    .tooltip(Text.of({ text: '日冕燃起之時，裁決便隨烈焰降下。', color: 'gold', italic: true }))
    .tooltip(Text.of({ text: '以火龍之心為芯、龍骨為杖、金冕為冠，', color: 'gray', italic: true }))
    .tooltip(Text.of({ text: '公會只把它交給親眼看著火龍墜落的奧術師。', color: 'gray', italic: true }))
    .setEnchantmentValue(0)
    .setTier(tier => tier
      .setDamage(7)
      .setSpeed(-2.5)
      .addAttribute('irons_spellbooks:spell_power', 0.12, 'multiply_base')
      .addAttribute('irons_spellbooks:fire_spell_power', 0.15, 'multiply_base')
      .addAttribute('irons_spellbooks:cast_time_reduction', 0.10, 'multiply_base')
      .addAttribute('irons_spellbooks:cooldown_reduction', 0.10, 'multiply_base'))
})
