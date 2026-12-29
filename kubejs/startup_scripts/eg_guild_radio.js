// Expedition Guild: the badge that carries voices, and the hook for its window
//
// What it does: server_scripts/eg_guild_radio.js. Its picture is rena's (.claude/art-briefs/guild_radio).

StartupEvents.registry('item', event => {
  event.create('egsf:radio_badge').unstackable().texture('egsf:item/radio_badge')
    .tooltip(Text.of({ text: '公會的人想說話時，就從這裡出來。', color: 'gray' }))
    .tooltip(Text.of({ text: '右鍵：閒聊開關。弄丟了也聽得到，它認的是人。', color: 'dark_gray' }))
})

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderGuiEvent$Post', event => { if (global.EG_RADIO_DRAW) global.EG_RADIO_DRAW(event.getGuiGraphics()) })
}
