// Expedition Guild: God Wand is only here for one spell of the 斷杖, so its items
// stay out of JEI. PROTOTYPE, test branch only. As eg_apprentice_codex_jei.js.

JEIEvents.hideItems(event => {
  Ingredient.of('@godwand').itemIds.forEach(id => event.hide(id))
})
