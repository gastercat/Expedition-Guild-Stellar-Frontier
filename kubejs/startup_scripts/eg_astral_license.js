// Expedition Guild: 星界執照 (egsf:astral_license)
//
// The paper the Astral Bureau hands out before the first launch, so that a player can
// see what is otherwise only a stage (Project Maintainer, 2026-12-29). It opens
// nothing by itself: eg_dimension_gates.js asks for the stages, so a lost or
// borrowed licence changes nothing. Its tooltip lists the stamps
// (client_scripts/eg_astral_license.js). The Ch7 quest that hands it out comes with
// the rocket quests; until then only /give has it.
//
// Name from kubejs/assets/egsf/lang; texture drawn by rena (license_a, picked by the
// Project Maintainer), alternatives in
// .claude/art-briefs/astral_license/.
//
// Source: StartupEvents.registry('item') and event.create, as in eg_building_voucher.js.

StartupEvents.registry('item', event => {
  event.create('egsf:astral_license')
    .rarity('uncommon')
    .maxStackSize(1)
})
