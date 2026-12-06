// Expedition Guild: spyglass tooltip for the Gunner weak point mark
//
// Keep the numbers in step with kubejs/server_scripts/eg_gunner_weak_point.js.
// Text.aqua / Text.gray / Text.darkGray and .italic(): KubeJS TextWrapper, as in
// eg_war_horn_tooltip.js.

ItemEvents.tooltip(event => {
  event.add('minecraft:spyglass', [
    Text.darkGray('公會銃士的老習慣：先看清楚，再開槍。').italic(),
    Text.aqua('銃士專用：弱點標記'),
    Text.gray('瞄準 48 格內的一隻怪按右鍵'),
    Text.gray('牠發光、護甲 -50%，持續 10 秒'),
    Text.gray('冷卻 20 秒')
  ])
})
