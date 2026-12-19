// Expedition Guild: PROBE, the key that switches a Vanguard weapon's form
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 單線三型態. Test branch only, not to
// be merged (Project Maintainer, 2026-12-19). Sneak + the swap-hands key (F)
// switches the weapon in the main hand. The switch itself is in
// server_scripts/eg_vanguard_forms.js, which puts its function in global:
// vanilla method names may not resolve in a startup script.
//
// Source: net.minecraftforge.event.entity.living.LivingSwapItemsEvent$Hands in
// forge-1.20.1-47.4.10-universal.jar; its parent is @Cancelable and
// ServerGamePacketListenerImpl posts it before the hands are swapped. Server
// side only, so nothing has to be undone on the client.

ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingSwapItemsEvent$Hands', event => {
  try {
    if (global.EG_FORM_SWITCH && global.EG_FORM_SWITCH(event.getEntity())) event.setCanceled(true)
  } catch (e) {
    console.error('[eg_vanguard_forms] ' + e)
  }
})
