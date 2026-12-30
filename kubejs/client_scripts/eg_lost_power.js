// Expedition Guild: what the client has to know about the cold outside
//
// server_scripts/eg_lost_power.js says when it changes. The shot itself is stopped in
// startup_scripts/eg_lost_power.js, which calls EG_COLD_CLICK: a dry click and why.

let lcSaid = 0
const LC_FORMS = ['sword', 'greatsword', 'spear', 'chain', 'banner', 'scythe', 'twin', 'crossbow']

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
    text.add(3, Text.gray(lcStarred(stack) ? '裡面有一顆星：帶著它，室外也會自己回魔，站在天空下每秒充 10 點。' : '在前哨站的導魔信標旁邊會自己充滿。'))
  })
  event.addAdvanced(global.EG_LUNAR_BOW, (stack, advanced, text) => {
    text.add(1, Text.gray('月球的重力小，箭幾乎是直直飛。'))
    text.add(2, lcStarred(stack) ? Text.aqua('星弦：傷害更高，箭會多穿過一隻怪。') : Text.of('軍械部趕工，能用，別問好不好看。').darkGray().italic())
  })
  LC_FORMS.forEach(form => event.addAdvanced('egsf:triform_' + form, (stack, advanced, text) => { if (lcStarred(stack)) text.add(1, Text.aqua('星火：沒有空氣也燒得起來。')) }))
})

function lcStarred(stack) { return !!stack.nbt && stack.nbt.getBoolean('EgStar') }
