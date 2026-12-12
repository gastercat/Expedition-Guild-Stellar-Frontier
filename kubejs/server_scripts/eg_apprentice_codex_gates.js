// Expedition Guild: no recipes from Apprentice's Codex
//
// Why, and the other gates: kubejs/startup_scripts/eg_apprentice_codex.js.
// The mod filter matches the namespace of the recipe id, as in
// eg_simplyswords_gates.js.

ServerEvents.recipes(event => {
  event.remove({ mod: 'apprenticecodex' })
})
