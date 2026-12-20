// Expedition Guild: the hooks of the transform wheel
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵.
// Players cannot get the weapon yet: its quests come later.
// Client only. The wheel itself is in
// client_scripts/eg_vanguard_forms_wheel.js and is called through global:
// ForgeEvents and ForgeModEvents exist in startup scripts only, and vanilla
// method names may not resolve here.
//
// Sources: ForgeModEvents is bound to the mod event bus
// (BuiltinKubeJSForgePlugin, kubejs-forge-2001.6.5-build.26, javap);
// RegisterKeyMappingsEvent#register, RenderGuiEvent$Post#getGuiGraphics and
// InputEvent$MouseButton$Pre (cancelable), forge 47.4.10 (javap). First use of
// all of them: confirm in game.
//
// R by default, the same key as Iron's Spells' wheel. It can be changed in the
// controls screen.

const VW_KEY_R = 82    // GLFW_KEY_R

function vwRegisterKey(event) {
  const KeyMapping = Java.loadClass('net.minecraft.client.KeyMapping')
  global.EG_FORM_WHEEL_KEY = new KeyMapping('key.egsf.triform_wheel', VW_KEY_R, 'key.categories.egsf')
  event.register(global.EG_FORM_WHEEL_KEY)
}

if (Platform.isClientEnvironment()) {
  ForgeModEvents.onEvent('net.minecraftforge.client.event.RegisterKeyMappingsEvent', event => {
    try {
      vwRegisterKey(event)
    } catch (e) {
      console.error('[eg_vanguard_forms_wheel] ' + e)
    }
  })

  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderGuiEvent$Post', event => {
    if (global.EG_FORM_WHEEL_DRAW) global.EG_FORM_WHEEL_DRAW(event.getGuiGraphics())
  })

  // A click while the mouse is free would grab it again and swing the weapon.
  ForgeEvents.onEvent('net.minecraftforge.client.event.InputEvent$MouseButton$Pre', event => {
    if (global.EG_FORM_WHEEL_OPEN) event.setCanceled(true)
  })
}
