// Expedition Guild: PROBE, the hooks of the heavy crossbow
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵. Test branch only, not to
// be merged. Shooting is in server_scripts/eg_vanguard_forms_shoot.js, the
// click in client_scripts/eg_vanguard_forms_shoot.js; both are called through
// global: ForgeEvents exists in startup scripts only.
//
// Better Combat leaves the left click alone for a weapon with a pose but no
// attacks (data/egsf/weapon_attributes/triform_crossbow.json, as its own
// crossbow_two_handed_heavy.json), so vanilla would punch and mine with it.
//
// Sources: ProjectileImpactEvent#setCanceled/getProjectile/getRayTraceResult
// and InputEvent$InteractionKeyMappingTriggered#isAttack/setSwingHand
// (cancelable), forge 47.4.10 (javap). First use: confirm in game.

ForgeEvents.onEvent('net.minecraftforge.event.entity.ProjectileImpactEvent', event => {
  if (global.EG_FORM_BOLT && global.EG_FORM_BOLT(event.getProjectile(), event.getRayTraceResult())) event.setCanceled(true)
})

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.InputEvent$InteractionKeyMappingTriggered', event => {
    if (!event.isAttack() || !global.EG_FORM_TRIGGER || !global.EG_FORM_TRIGGER()) return
    event.setSwingHand(false)
    event.setCanceled(true)
  })
}
