// Expedition Guild: the hooks of the transform bench's discs
//
// docs/design/11_EGSF_Guild_Arsenal.md §10.
// Players cannot get the weapon yet: its quests come later.
// The discs: client_scripts/eg_transform_bench_scene.js, called through global
// as in eg_vanguard_forms_wheel.js. While they are up the rest of the HUD is not
// drawn, and the mouse belongs to them.
//
// Sources: RenderGuiEvent$Pre (cancelable: ForgeGui#render then draws nothing),
// InputEvent$MouseButton$Pre (cancelable) with getButton / getAction, GLFW's
// numbers (0 left, 1 right; 1 pressed): forge 47.4.10, javap.

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderGuiEvent$Pre', event => {
    if (!global.EG_DISCS_OPEN) return
    global.EG_DISCS_DRAW(event.getGuiGraphics())
    event.setCanceled(true)
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.InputEvent$MouseButton$Pre', event => {
    // letting go goes through: the button that opened the bench is still down, and
    // the game would take it for held and open the bench again afterwards
    if (!global.EG_DISCS_OPEN || event.getAction() !== 1) return
    global.EG_DISCS_CLICK(event.getButton())
    event.setCanceled(true)
  })
}
