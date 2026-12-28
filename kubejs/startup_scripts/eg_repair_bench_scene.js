// Expedition Guild: the hooks of the repair bench's scene
//
// docs/design/11_EGSF_Guild_Arsenal.md §10.
// Repairing at the guild repair bench plays a short scene: the camera leans in,
// the weapon lies on the bench and the player hammers it. The idea of working
// at a bench with one's own hands is that of Cinematic Interactions (All Rights
// Reserved); nothing of that mod is used or was opened for this.
// The scene itself: client_scripts/eg_repair_bench_scene.js. It is called
// through global, as in eg_vanguard_forms_wheel.js: ForgeEvents exist in startup
// scripts only, and vanilla names may not resolve here.
//
// egsf:repair_hammer is only ever drawn in the player's hand, nobody gets one.
// Its model: scripts/art/build_repair_scene.py.
//
// Sources: ViewportEvent$ComputeCameraAngles (setYaw / setPitch, getCamera),
// RenderPlayerEvent$Pre / $Post, RenderGuiEvent$Post,
// RenderHandEvent and InputEvent$InteractionKeyMappingTriggered (cancelable): forge 47.4.10, javap.
// First use of the first, second and last: confirm in game.

StartupEvents.registry('item', event => {
  event.create('egsf:repair_hammer').maxStackSize(1)
    .tooltip(Text.of({ text: '工程部的鎚子，用完要放回維修台。', color: 'gray', italic: true }))
})

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.ViewportEvent$ComputeCameraAngles', event => {
    if (global.EG_BENCH_CAMERA) global.EG_BENCH_CAMERA(event)
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderPlayerEvent$Pre', event => {
    if (global.EG_BENCH_HAMMER) global.EG_BENCH_HAMMER(event.getEntity(), true)
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderPlayerEvent$Post', event => {
    if (global.EG_BENCH_HAMMER) global.EG_BENCH_HAMMER(event.getEntity(), false)
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderGuiEvent$Post', event => {
    if (global.EG_BENCH_BARS) global.EG_BENCH_BARS(event.getGuiGraphics())
  })
  // the weapon lies on the bench, so it is not in the first-person hand, whether
  // or not the hammering plays
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderHandEvent', event => {
    if (global.EG_BENCH_BUSY) event.setCanceled(true)
  })
  // TaCZ draws a gun before that event is ours. It tells before the hands are drawn
  // at all, with their pose, which is put back after: off behind the eye with it
  // (ItemInHandRendererMixin, BeforeRenderHandEvent, tacz 1.2.0-hotfix, javap).
  ForgeEvents.onEvent('com.tacz.guns.api.client.event.BeforeRenderHandEvent', event => {
    if (global.EG_BENCH_BUSY) event.getPoseStack().translate(0, 0, 1000)
  })
  // no swing of the weapon that lies on the bench
  ForgeEvents.onEvent('net.minecraftforge.client.event.InputEvent$InteractionKeyMappingTriggered', event => {
    if (!global.EG_BENCH_BUSY || !event.isAttack()) return
    event.setSwingHand(false)
    event.setCanceled(true)
  })
}
