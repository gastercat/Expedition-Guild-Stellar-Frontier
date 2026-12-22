// Expedition Guild: Tom's Simple Storage without the wireless terminals
//
// The guild warehouse is a place you walk to (docs/design/04, section 3), so
// the two wireless terminals have no recipe. Everything else keeps the mod's
// own recipes. JEI hides them in client_scripts/eg_toms_storage_jei.js.
//
// Sources: recipe ids are the file names in toms_storage-1.20-1.7.1.jar
// (data/toms_storage/recipes); event.remove({ id }) as in eg_tacz_ammo.js.

const TOMS_REMOVED_RECIPES = ['toms_storage:wireless_terminal', 'toms_storage:adv_wireless_terminal']

ServerEvents.recipes(event => {
  TOMS_REMOVED_RECIPES.forEach(id => event.remove({ id: id }))
  console.info(`[EGSF] Tom's Storage: removed ${TOMS_REMOVED_RECIPES.length} wireless recipes`)
})
