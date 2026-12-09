// Expedition Guild: Ch6 dragonsteel infusion items
//
// The Create half of the dragonsteel line (docs/design/04 §13.3, decided
// 2026-12-09 with the Project Maintainer). Recipes and the dragonforge power
// are in server_scripts/eg_dragonsteel.js.
// - egsf:dragonbone_dust: crushed dragon bone, goes into every blank.
// - egsf:dragonsteel_blank_<element>: replaces the iron ingot in Ice and
//   Fire's dragonforge recipes, one per element so each class has its own line.
// - egsf:incomplete_dragonsteel_blank_<element>: the Sequenced Assembly
//   transitional item (Create needs one item that sits on the belt between
//   steps, like create:incomplete_precision_mechanism).
// Names come from kubejs/assets/egsf/lang. Textures are drawn by GPT from a
// brief by the Project Maintainer (2026-12-09), cut out of the 1536x1024
// mockup and sampled down to 16x16 cell by cell with a transparent background;
// edit the PNGs directly (KubeJS uses egsf:item/<id> by default).
//
// Source: StartupEvents.registry('item') and event.create, as in
// eg_corona_staff.js; rarity and tooltip from the same ItemBuilder.

const DRAGONSTEEL_ELEMENTS = ['fire', 'ice', 'lightning']

StartupEvents.registry('item', event => {
  event.create('egsf:dragonbone_dust')
    .tooltip(Text.of({ text: '龍骨磨成的粉，鍛造部拿來把龍鱗黏在鐵板上。', color: 'gray', italic: true }))
  DRAGONSTEEL_ELEMENTS.forEach(element => {
    event.create(`egsf:dragonsteel_blank_${element}`)
      .rarity('rare')
      .tooltip(Text.of({ text: '放進同元素的龍爐，和龍血一起灌注成龍鋼。', color: 'gray', italic: true }))
    event.create(`egsf:incomplete_dragonsteel_blank_${element}`)
      .tooltip(Text.of({ text: '還在工程部的組裝線上。', color: 'gray', italic: true }))
  })
})
