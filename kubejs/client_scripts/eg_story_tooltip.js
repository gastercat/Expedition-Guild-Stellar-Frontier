// Expedition Guild: one line of story under some guild gear
//
// Only what somebody can see on the item, never what it means
// (docs/design/13_EGSF_Story.md §3 and §5, spoilers).
//
// Source: ItemEvents.tooltip and event.add as in eg_war_horn_tooltip.js.

ItemEvents.tooltip(event => {
  const soul = ['helmet', 'chestplate', 'leggings', 'boots'].map(slot => 'egsf:dragon_soul_' + slot)
  event.add(soul, Text.darkGray('鱗片內側有很整齊的烙印。鍛造部說，那不是自己長出來的。').italic())
  event.add('egsf:triform_chain', [
    Text.darkGray('柄的內側刻著一行小字：').italic(),
    Text.darkGray('「給總愛衝在最前面的傻小子，別讓盾牌比你先碎。」').italic()
  ])
  event.add('egsf:broken_staff', [Text.darkGray('上半截是蒼穹聖扉，下半截是緘默之翼。').italic(), Text.darkGray('斷口很整齊，是自己折的。').italic(), Text.darkGray('不用念咒。它聽得懂安靜。').italic()])
  event.add('egsf:corona_judgment', Text.darkGray('握住它時，偶爾聽得到風箱的聲音。').italic())
})
