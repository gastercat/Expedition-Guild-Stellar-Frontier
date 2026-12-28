// Expedition Guild: Vanguard war horn tooltip
//
// Lore line plus what the war cry does, so a Vanguard does not have to find the
// Ch1 quest again. Numbers must match the constants in
// kubejs/server_scripts/eg_vanguard_war_cry.js (TAUNT_RADIUS, TAUNT_SECONDS,
// RALLY_RADIUS, RALLY_SECONDS, COOLDOWN_TICKS); a client script cannot read them.
// Client side only: this changes nothing on the server.
//
// Sources (kubejs-forge-2001.6.5-build.26, javap):
// - ItemEvents.tooltip -> item/ItemTooltipEventJS#add(Ingredient, Object); the
//   Object can be a list of lines, each added under the item's own tooltip.
// - Text.gold / Text.gray / Text.darkGray and .italic(): KubeJS TextWrapper and
//   ComponentKJS.
// First use of ItemEvents.tooltip in this repo: confirm the lines in game.

ItemEvents.tooltip(event => {
  event.add('minecraft:goat_horn', [
    Text.darkGray('公會配給的戰號角。吹得越響，怪越討厭你。').italic(),
    Text.gold('前鋒專用：戰吼'),
    Text.gray('不用拿在手上，按職業技能鍵（預設 X）就會吼'),
    Text.gray('12 格內的敵人鎖定你 6 秒，你獲得抗性 I'),
    Text.gray('20 格內的隊友（含自己）獲得回復 II 5 秒'),
    Text.gray('冷卻 12 秒，吹號角跟按鍵共用')
  ])
})
