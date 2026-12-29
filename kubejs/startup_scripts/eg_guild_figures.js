// Expedition Guild: the guild's people as figures of their own
//
// A counter's person is a villager without AI (server_scripts/eg_guild_npc.js).
// On the client the villager is not drawn; client_scripts/eg_guild_figures.js
// draws our own models where it stands. egsf:npc_part only carries those models,
// one for each CustomModelData; nobody gets one.
//
// Models and textures: scripts/art/build_npc_<name>.py.
//
// Sources: RenderLivingEvent$Pre (cancelable; getPoseStack, getMultiBufferSource,
// getPackedLight, getPartialTick): forge 47.4.10, javap. ItemBuilder#modelJson:
// kubejs-forge-2001.6.5. custom_model_data overrides: VERIFIED_FORMATS.md.

// In this order they are the CustomModelData: add new ones at the end.
const FG_PARTS = [
  'rei_head', 'rei_head_blink', 'rei_head_pale', 'rei_hair', 'rei_body', 'rei_arm_right', 'rei_arm_left',
  'engineer_head', 'engineer_head_blink', 'engineer_head_serious', 'engineer_body', 'engineer_arm_right', 'engineer_arm_left',
  'cook_head', 'cook_head_blink', 'cook_head_puff', 'cook_hair', 'cook_body', 'cook_arm_right', 'cook_arm_left',
  'smith_head', 'smith_head_blink', 'smith_head_listen', 'smith_body', 'smith_arm_right', 'smith_arm_left',
  'keeper_head', 'keeper_head_blink', 'keeper_head_yawn', 'keeper_hair', 'keeper_body', 'keeper_arm_right', 'keeper_arm_left',
  'dean_head', 'dean_head_blink', 'dean_head_stuck', 'dean_hair', 'dean_body', 'dean_arm_right', 'dean_arm_left',
  'hunt_head', 'hunt_head_blink', 'hunt_head_ouch', 'hunt_hair', 'hunt_body', 'hunt_arm_right', 'hunt_arm_left',
  'appraiser_head', 'appraiser_head_blink', 'appraiser_head_careful', 'appraiser_hair', 'appraiser_body', 'appraiser_arm_right', 'appraiser_arm_left',
  'gunsmith_head', 'gunsmith_head_blink', 'gunsmith_head_aim', 'gunsmith_body', 'gunsmith_arm_right', 'gunsmith_arm_left',
  'quartermaster_head', 'quartermaster_head_blink', 'quartermaster_head_worry', 'quartermaster_top', 'quartermaster_body', 'quartermaster_arm_right', 'quartermaster_arm_left',
  'guide_head', 'guide_head_blink', 'guide_head_oops', 'guide_body', 'guide_arm_right', 'guide_arm_left',
  'listener_head', 'listener_head_blink', 'listener_head_heard', 'listener_head_smile', 'listener_hair', 'listener_body', 'listener_arm_right', 'listener_arm_left'
]
global.EG_FIGURE_PARTS = FG_PARTS

StartupEvents.registry('item', event => {
  event.create('egsf:npc_part').unstackable().modelJson({
    parent: 'minecraft:item/generated',
    textures: { layer0: 'egsf:item/iron_shard' },
    overrides: FG_PARTS.map((part, i) => ({ predicate: { custom_model_data: i + 1 }, model: 'egsf:item/npc/' + part }))
  })
})

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLivingEvent$Pre', event => {
    if (global.EG_FIGURE_DRAW && global.EG_FIGURE_DRAW(event)) event.setCanceled(true)
  })
}
