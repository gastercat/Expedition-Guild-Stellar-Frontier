// Expedition Guild: Apprentice's Codex is only here for the rare 星紋
//
// Project Maintainer, 2026-12-13: the mod supplies the summoned blade, muskets,
// moon and fist of the three rare engravings (server_scripts/
// eg_rare_engravings.js). Everything else it adds (about 100 spells, staves,
// robes, curios, enchantments, a village house) would skip chapters, so none of
// it can be obtained:
// - spells: switched off here, so no scroll, loot or crafting table offers them
// - recipes: server_scripts/eg_apprentice_codex_gates.js
// - chest loot, the village house and its trades: kubejs/data/apprenticecodex
// - enchantments: config/apotheosis/enchantments.cfg
// - JEI: client_scripts/eg_apprentice_codex_jei.js
//
// Source (irons_spellbooks-1.20.1-3.16.4, javap): SpellConfigManager posts
// ModifyDefaultConfigValuesEvent(getSpell, setDefaultValue) on the Forge bus
// for every spell when it loads the spell config; IronConfigParameters.ENABLED.
// First use of this event.

// IronConfigParameters reads the school registry in its static block, so loading
// it while the startup scripts load throws ExceptionInInitializerError and breaks
// the class for Iron's too. It is loaded on the first event instead.
let acxParams = null

function acxDisable(event) {
  if (String(event.getSpell().getSpellId()).indexOf('apprenticecodex:') !== 0) return
  if (!acxParams) acxParams = Java.loadClass('io.redspace.ironsspellbooks.api.config.IronConfigParameters')
  event.setDefaultValue(acxParams.ENABLED, false)
}

ForgeEvents.onEvent('io.redspace.ironsspellbooks.api.config.ModifyDefaultConfigValuesEvent', event => {
  try {
    acxDisable(event)
  } catch (e) {
    console.error(`[Expedition Guild] Apprentice's Codex spell gate failed: ${e}`)
  }
})
