// Expedition Guild: what a dish does, on the dish (startup_scripts/eg_guild_dishes.js)
//
// The bento says it itself. Source: ItemEvents.tooltip as in eg_soul_lantern.js.
const GD_NAMES = { 'minecraft:speed': '移動速度', 'minecraft:regeneration': '回復', 'minecraft:resistance': '抗性' }

function gdTime(seconds) {
  return seconds % 60 === 0 ? `${seconds / 60} 分鐘` : seconds > 60 ? `${Math.floor(seconds / 60)} 分 ${seconds % 60} 秒` : `${seconds} 秒`
}

ItemEvents.tooltip(event => {
  Object.keys(global.EG_DISHES).filter(id => !id.startsWith('egsf:')).forEach(id => {
    const says = global.EG_DISHES[id].map(part => `${GD_NAMES[part[0]]} I ${gdTime(part[1])}`).join('、')
    event.add(id, Text.of({ text: `出征料理：${says}。後吃的會蓋掉前一道。`, color: 'gold', italic: false }))
  })
})
