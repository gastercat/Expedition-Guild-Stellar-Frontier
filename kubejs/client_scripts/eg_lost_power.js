// Expedition Guild: what the client has to know about the cold outside
//
// server_scripts/eg_lost_power.js says when it changes. The shot itself is stopped in
// startup_scripts/eg_lost_power.js, which calls EG_COLD_CLICK: a dry click and why.

let lcSaid = 0

NetworkEvents.dataReceived('egsf_cold', event => { global.EG_COLD_HERE = event.data.getBoolean('cold') })
ClientEvents.loggedOut(event => { global.EG_COLD_HERE = false })

global.EG_COLD_CLICK = () => {
  const now = Date.now()
  if (now - lcSaid < 900) return
  lcSaid = now
  Client.player.playSound('minecraft:block.dispenser.fail', 0.6, 1.4)
  Client.player.setStatusMessage(Text.aqua('喀。太冷了，底火打不著。先用弓。'))
}

ItemEvents.tooltip(event => {
  event.addAdvanced(global.EG_BATTERY.id, (stack, advanced, text) => {
    text.add(1, Text.aqua(`魔力 ${global.EG_BATTERY_MANA(stack)} / ${global.EG_BATTERY.holds}`))
    text.add(2, Text.gray('帶在身上，魔力不會自己回來的地方，它每秒補 3 點。'))
    text.add(3, Text.gray('在前哨站的導魔信標旁邊會自己充滿。'))
  })
  event.add(global.EG_LUNAR_BOW, [Text.gray('月球的重力小，箭幾乎是直直飛。'), Text.of('軍械部趕工，能用，別問好不好看。').darkGray().italic()])
})
