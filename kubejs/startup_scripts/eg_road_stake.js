// Expedition Guild: 工程部測路樁 (egsf:road_stake), the road-laying tool
//
// Behaviour: server_scripts/eg_road_stake.js. Texture drawn by
// scripts/art/build_road_stake.py, names in kubejs/assets/egsf/lang.
//
// The off hand holds the paving material. After a main-hand click the client
// also tries the off hand, which would place that block on the ground, so
// off-hand block clicks are cancelled while the stake is in the main hand.
// This runs on the client too, so no ghost block flashes up.
//
// Sources: StartupEvents.registry as in eg_star_coin.js; ForgeEvents.onEvent
// as in eg_weapon_penalty.js; PlayerInteractEvent$RightClickBlock is a
// cancelable Forge 47 event (getHand, getEntity).

StartupEvents.registry('item', event => {
  event.create('egsf:road_stake')
    .maxStackSize(1)
    .rarity('uncommon')
    .tooltip(Text.of({ text: '副手拿要鋪的方塊，背包裡放夠數量。', color: 'gray' }))
    .tooltip(Text.of({ text: '快捷欄緊接在樁右邊的方塊會混進路面，最多 4 種。', color: 'gray' }))
    .tooltip(Text.of({ text: '那裡再放柵欄和燈籠會立路燈，放樹葉或原木會佈置路邊。', color: 'gray' }))
    .tooltip(Text.of({ text: '右鍵地面：插樁。蹲下右鍵地面：開工（按兩次）。', color: 'yellow' }))
    .tooltip(Text.of({ text: '對空右鍵：換路寬。蹲下對空右鍵：拔掉上一根樁。', color: 'yellow' }))
})

function rsStopOffHand(event) {
  if (String(event.getHand()) !== 'OFF_HAND') return
  if (String(event.getEntity().getMainHandItem().getId()) !== 'egsf:road_stake') return
  event.setCanceled(true)
}

ForgeEvents.onEvent('net.minecraftforge.event.entity.player.PlayerInteractEvent$RightClickBlock', event => {
  try {
    rsStopOffHand(event)
  } catch (e) {
    console.error(`[Expedition Guild] Road stake off-hand error: ${e}`)
  }
})
