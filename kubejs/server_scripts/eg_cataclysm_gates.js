// Expedition Guild: Cataclysm weapons that belong to the stolen arms crate
//
// Why (docs/design/04 13.13; Project Maintainer, 2026-12-14): these weapons
// are crate rewards for the Vanguard and their damage was raised close to the
// guild's own weapons (config/cataclysm-common.toml, tool_config). The
// Incinerator could be crafted from Ignis' ignitium ingots, and the Gauntlet
// of Maelstrom from the Ch5 crate's Gauntlet of Guard, so both would skip the
// crate. Soul Render's materials come only from bosses that are switched off;
// its recipe goes too, as a safety net.
//
// Sources: recipe ids are the file paths under data/cataclysm/recipes in
// L_Enders_Cataclysm-3.31.jar. event.remove({ id }) as in eg_tacz_gates.js.
// Expect 3 removals from this script in latest.log.

const CATA_LOCKED_RECIPES = [
  'cataclysm:the_incinerator',
  'cataclysm:soul_render',
  'cataclysm:weapon_infusion/gauntlet_of_maelstrom'
]

ServerEvents.recipes(event => {
  CATA_LOCKED_RECIPES.forEach(id => event.remove({ id: id }))
})
