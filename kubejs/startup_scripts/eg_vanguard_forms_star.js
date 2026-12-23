// Expedition Guild: 晨昏絕響, the twin swords' long move, on both sides
//
// docs/design/11_EGSF_Guild_Arsenal.md, 「晨昏絕響」.
// EG_STAR is the one timeline, in ticks from the click. The server hits by it
// (eg_vanguard_forms_skills.js), the client draws the slashes by it
// (eg_vanguard_forms_slash.js), and scripts/art/build_triform_poses.py reads
// the numbers from here and builds the move: after a change, run it again.
// - hits: right and left blade in turn. Four to open, six fast ones, four flat
//   ones, two to end.
// - free: the player can change the form again. After the last hit.
//
// The drawing hook is here because ForgeEvents exist in startup scripts only,
// as in eg_repair_bench_scene.js. RenderLevelStageEvent (getStage, getPoseStack,
// getCamera, getPartialTick): forge 47.4.10, javap. First use: confirm in game.

global.EG_STAR = {
  hits: [6, 9, 12, 16, 20, 22, 24, 26, 28, 30, 34, 37, 40, 43, 48, 53],
  end: 62,
  stop: 67,
  free: 56
}

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => {
    if (global.EG_SLASH_DRAW) global.EG_SLASH_DRAW(event)
  })
}
