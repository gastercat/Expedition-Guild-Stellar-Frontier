// Hides the Apprentice's Codex items from JEI: none of them can be obtained
// (kubejs/startup_scripts/eg_apprentice_codex.js). Same calls as
// eg_lc_simplify.js.

function acxHideInJei(event) {
  const ids = Ingredient.of('@apprenticecodex').itemIds
  ids.forEach(id => event.hide(id))
  console.info(`[EGSF] Apprentice's Codex: hid ${ids.length} items in JEI`)
}

JEIEvents.hideItems(event => {
  try {
    acxHideInJei(event)
  } catch (e) {
    console.error(`[EGSF] Apprentice's Codex (JEI) failed: ${e}`)
  }
})
