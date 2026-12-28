// Expedition Guild: spyglass tooltip for the Gunner weak point mark
//
// Keep the numbers in step with kubejs/server_scripts/eg_gunner_weak_point.js
// (sweep, 2026-12-08).
// Text.aqua / Text.gray / Text.darkGray and .italic(): KubeJS TextWrapper, as in
// eg_war_horn_tooltip.js.

ItemEvents.tooltip(event => {
  event.add('minecraft:spyglass', [
    Text.darkGray('公會銃士的老習慣：先看清楚，再開槍。').italic(),
    Text.aqua('銃士專用：弱點標記'),
    Text.gray('平常拿槍瞄準同一隻怪就會標記，不用換這個'),
    Text.gray('用觀測鏡掃描比較強，還能一次標好幾隻：'),
    Text.gray('按住右鍵，用準星掃過 48 格內的怪'),
    Text.gray('標到第一隻後 3 秒內，最多標 3 隻（每升一階 +1）'),
    Text.gray('被標記的怪發光、護甲 -50%、受到傷害 +15%'),
    Text.gray('（每升一階 +5%），持續 10 秒'),
    Text.gray('掃描結束後冷卻 20 秒，跟瞄準共用')
  ])
})
