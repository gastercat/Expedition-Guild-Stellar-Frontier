// Expedition Guild: the half-built extended mag
//
// egsf:incomplete_extended_mag is the Sequenced Assembly transitional item for
// every mag upgrade and special ammo recipe in server_scripts/eg_tacz_mags.js
// (decided with the Project Maintainer on 2026-12-18). Create needs one item
// that sits on the belt between steps, like create:incomplete_precision_mechanism;
// it is not a tacz:attachment, so a mag taken off the belt halfway is useless.
// The 16x16 texture is drawn by scripts/art/build_incomplete_mag.py.
//
// Source: StartupEvents.registry('item') and event.create, as in
// eg_dragonsteel_items.js.

StartupEvents.registry('item', event => {
  event.create('egsf:incomplete_extended_mag')
    .tooltip(Text.of({ text: '還在工程部的組裝線上。', color: 'gray', italic: true }))
})
