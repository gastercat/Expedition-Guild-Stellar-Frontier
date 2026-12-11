// Hides the Lightman's Currency items that startup_scripts/eg_lc_simplify.js
// marks as hidden (global.egsfLcHidden) from JEI. JEIEvents.hideItems and
// HideJEIEventJS#hide come from kubejs-forge-2001.6.5
// (dev.latvian.mods.kubejs.integration.forge.jei); first use in this pack.

function lcHideInJei(event) {
  const ids = Ingredient.of('@lightmanscurrency').itemIds.filter(id => global.egsfLcHidden(id))
  ids.forEach(id => event.hide(id))
  console.info(`[EGSF] Lightman's simplify: hid ${ids.length} items in JEI`)
}

JEIEvents.hideItems(event => {
  try {
    lcHideInJei(event)
  } catch (e) {
    console.error(`[EGSF] Lightman's simplify (JEI) failed: ${e}`)
  }
})
