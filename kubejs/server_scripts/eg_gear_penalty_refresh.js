// Expedition Guild: check gear penalties again when a stage changes
//
// kubejs/startup_scripts/eg_weapon_penalty.js applies the armor and held-item
// penalties when equipment changes. A player who finishes a chapter or
// changes class while wearing the gear would keep the old penalty until they
// took a piece off, so this calls the startup script again
// (global.EG_GEAR.refresh) one tick after a class or chapter stage changes,
// like syncClassBonuses in eg_classes.js.
//
// Sources: GameStageEvents.stageAdded / stageRemoved, event.player,
// event.stage and scheduleInTicks as in eg_classes.js. Sharing a function
// through global between startup and server scripts is a first use in this
// repo: confirm in game that the penalty lifts after /gamestage add.

function gearRefreshOnStage(event) {
  const stage = String(event.stage)
  if (stage.indexOf('eg.class.') !== 0 && stage.indexOf('eg.chapter.') !== 0) return
  if (!global.EG_GEAR || !global.EG_GEAR.refresh) return
  const player = event.player
  player.getServer().scheduleInTicks(1, () => global.EG_GEAR.refresh(player))
}

GameStageEvents.stageAdded(event => gearRefreshOnStage(event))
GameStageEvents.stageRemoved(event => gearRefreshOnStage(event))
