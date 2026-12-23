// Expedition Guild: the hooks of the talk with a department head
//
// The window itself: client_scripts/eg_guild_talk_scene.js, called through
// global because ForgeEvents exist in startup scripts only. The camera is the
// repair bench's (eg_repair_bench_scene.js).
//
// Sources: RenderGuiEvent$Pre and InputEvent$MouseButton$Pre as in
// eg_transform_bench_scene.js. RenderNameTagEvent has a result (forge 47.4.10,
// javap): the head's name is in the window already. Gnetum's cache (javap of
// me.decce.gnetum.Gnetum, GnetumConfig#isEnabled) keeps drawing the last HUD
// after RenderGuiEvent$Pre is canceled, so it rests while the window is open;
// its config file is not written.

const TK_CACHED = Platform.isClientEnvironment() && Platform.isLoaded('gnetum')
const TK_GNETUM = TK_CACHED ? Java.loadClass('me.decce.gnetum.Gnetum') : null
const TK_SWITCH = TK_CACHED ? Java.loadClass('me.decce.gnetum.util.TwoStateBoolean') : null
const TK_VALUE = TK_CACHED ? Java.loadClass('me.decce.gnetum.util.AnyBooleanValue') : null
const TK_RESULT = Java.loadClass('net.minecraftforge.eventbus.api.Event$Result')
let tkWas = null

function tkCache(on) {
  if (!TK_CACHED || on === (tkWas === null)) return
  if (on) {
    TK_GNETUM.config.enabled = tkWas
    tkWas = null
  } else {
    tkWas = TK_GNETUM.config.enabled
    TK_GNETUM.config.enabled = new TK_SWITCH(TK_VALUE.OFF)
  }
}

global.EG_TALK_HUD = on => {
  try {
    tkCache(on)
  } catch (e) {
    console.error('[eg_guild_talk_scene] HUD cache: ' + e)
  }
}

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderNameTagEvent', event => {
    if (global.EG_TALK_OPEN) event.setResult(TK_RESULT.DENY)
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderGuiEvent$Pre', event => {
    if (!global.EG_TALK_OPEN) return
    global.EG_TALK_DRAW(event.getGuiGraphics())
    event.setCanceled(true)
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.InputEvent$MouseButton$Pre', event => {
    // letting go goes through, see eg_transform_bench_scene.js
    if (!global.EG_TALK_OPEN || event.getAction() !== 1) return
    global.EG_TALK_CLICK(event.getButton())
    event.setCanceled(true)
  })
}
