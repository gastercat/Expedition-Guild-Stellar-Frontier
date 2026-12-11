// Removes the recipes of the Lightman's Currency items that
// startup_scripts/eg_lc_simplify.js marks as hidden (global.egsfLcHidden).
// Ingredient.of('@modid') is KubeJS' ModIngredient and itemIds comes from
// IngredientKJS#getItemIds (kubejs-forge-2001.6.5); remove({ output }) as in
// the other *_gates.js scripts. The count is logged so a smoke test can check
// it against the number of recipes expected.

function lcRemoveHiddenRecipes(event) {
  const ids = Ingredient.of('@lightmanscurrency').itemIds.filter(id => global.egsfLcHidden(id))
  ids.forEach(id => event.remove({ output: id }))
  console.info(`[EGSF] Lightman's simplify: removed recipes for ${ids.length} hidden items`)
}

ServerEvents.recipes(event => {
  try {
    lcRemoveHiddenRecipes(event)
  } catch (e) {
    console.error(`[EGSF] Lightman's simplify failed: ${e}`)
  }
})
