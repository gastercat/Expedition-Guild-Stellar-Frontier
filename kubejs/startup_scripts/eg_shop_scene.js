// Expedition Guild: the hooks of the floating shop screens
//
// The scene itself: client_scripts/eg_shop_scene.js, called through global
// because ForgeEvents exist in startup scripts only and vanilla names may not
// resolve here.
//
// Sources: ScreenEvent$Init$Pre / $Post, ScreenEvent$Render$Pre / $Post,
// ScreenEvent$BackgroundRendered, $Closing, $MouseButtonPressed$Pre (cancelable), RenderHighlightEvent$Block (cancelable),
// RenderPlayerEvent$Pre, RenderHandEvent (cancelable), RenderGuiEvent$Pre: forge 47.4.10, javap.

const EGX_SCREEN = 'net.minecraftforge.client.event.ScreenEvent$'

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent(EGX_SCREEN + 'Init$Pre', event => {
    if (global.EG_SHOP_INIT) global.EG_SHOP_INIT(event.getScreen(), true)
  })
  ForgeEvents.onEvent(EGX_SCREEN + 'Init$Post', event => {
    if (global.EG_SHOP_INIT) global.EG_SHOP_INIT(event.getScreen(), false)
  })
  ForgeEvents.onEvent(EGX_SCREEN + 'Render$Pre', event => {
    if (global.EG_SHOP_DRAW) global.EG_SHOP_DRAW(event.getScreen(), event.getGuiGraphics(), 'before')
  })
  ForgeEvents.onEvent(EGX_SCREEN + 'BackgroundRendered', event => {
    if (global.EG_SHOP_DRAW) global.EG_SHOP_DRAW(event.getScreen(), event.getGuiGraphics(), 'panel')
  })
  ForgeEvents.onEvent(EGX_SCREEN + 'Render$Post', event => {
    if (global.EG_SHOP_DRAW) global.EG_SHOP_DRAW(event.getScreen(), event.getGuiGraphics(), 'after')
  })
  // before the next screen is measured: the GUI scale goes back
  ForgeEvents.onEvent(EGX_SCREEN + 'Closing', event => {
    if (global.EG_SHOP_CLOSE) global.EG_SHOP_CLOSE(event.getScreen())
  })
  ForgeEvents.onEvent(EGX_SCREEN + 'MouseButtonPressed$Pre', event => {
    if (event.getButton() === 0 && global.EG_SHOP_CLICK && global.EG_SHOP_CLICK(event.getScreen(), event.getMouseX(), event.getMouseY())) event.setCanceled(true)
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderGuiEvent$Pre', event => {
    if (global.EG_SHOP_OPEN) event.setCanceled(true)
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderHighlightEvent$Block', event => {
    if (global.EG_SHOP_OPEN) event.setCanceled(true)
  })
  // the portable ATM is in the hand, right behind the panel
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderHandEvent', event => {
    if (global.EG_SHOP_OPEN) event.setCanceled(true)
  })
  // the camera leaves the player's head: in third person they would stand in the picture
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderPlayerEvent$Pre', event => {
    if (global.EG_SHOP_HIDE && global.EG_SHOP_HIDE(event.getEntity())) event.setCanceled(true)
  })
}
