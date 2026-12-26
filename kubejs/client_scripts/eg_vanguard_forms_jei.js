// Expedition Guild: hides the transforming weapon's stand-in items from JEI.
// egsf:triform_sweep_cooldown only holds 碎星's sweep cooldown, egsf:triform_guard_cooldown its guard's
// (startup_scripts/eg_vanguard_forms_model.js); nobody ever holds it.
// JEIEvents.hideItems as in eg_lc_simplify.js.
JEIEvents.hideItems(event => {
  event.hide('egsf:triform_sweep_cooldown')
  event.hide('egsf:triform_guard_cooldown')
})
