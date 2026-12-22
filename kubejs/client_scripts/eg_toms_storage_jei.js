// Hides Tom's Simple Storage's wireless terminals from JEI: they have no recipe
// (server_scripts/eg_toms_storage.js). Same calls as eg_lc_simplify.js.

JEIEvents.hideItems(event => {
  event.hide('toms_storage:ts.wireless_terminal')
  event.hide('toms_storage:ts.adv_wireless_terminal')
})
