if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => { if (global.ZZ_ROCKET) global.ZZ_ROCKET(event) })
}
