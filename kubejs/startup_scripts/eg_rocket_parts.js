// Expedition Guild: the six subsystems of the Chapter 7 rocket
//
// docs/design/12_EGSF_Chapter_Content.md §3 "發射場". The players build three of them on
// the belt line they made dragonsteel blanks on in Ch6 (engine, hull sections, propellant
// bays); the other three come from the guild and are only registered here, until the Ch7
// quests hand them out. Recipes: server_scripts/eg_rocket_parts.js.
// egsf:incomplete_<part> is what sits on the belt between two steps.
//
// The textures are placeholders drawn by Claude (2026-12-29); rena draws the real ones.
// Names are in kubejs/assets/egsf/lang. Syntax: eg_dragonsteel_items.js.

const RP_BUILT = {
  rocket_engine: ['銅板包住燃燒室，冷卻的煤油就從裡面流過去。', '工程部：所以才不能燒柴油，會堵。'],
  rocket_hull: ['鐵板夾安山合金，再用黃銅鉚緊。一架火箭要四段。', null],
  propellant_bay: ['一艙裝煤油，一艙裝液氧，所以一架要兩個。', '工程部：跟你說過，分開放。']
}
const RP_ISSUED = {
  nav_gyro: '不管火箭怎麼轉，它都記得哪一邊是上面。',
  rune_circuit: '精密機構負責計算，奧術院的符文負責記住答案。',
  heat_tile: '龍鋼不怕龍火，摩擦出來的那點熱不算什麼。'
}

StartupEvents.registry('item', event => {
  Object.keys(RP_BUILT).forEach(id => {
    const item = event.create('egsf:' + id).tooltip(Text.of({ text: RP_BUILT[id][0], color: 'gray' }))
    if (RP_BUILT[id][1]) item.tooltip(Text.of({ text: RP_BUILT[id][1], color: 'dark_gray', italic: true }))
    event.create('egsf:incomplete_' + id)
      .tooltip(Text.of({ text: '還在工程部的組裝線上。', color: 'gray', italic: true }))
  })
  Object.keys(RP_ISSUED).forEach(id => {
    event.create('egsf:' + id).tooltip(Text.of({ text: RP_ISSUED[id], color: 'gray' }))
  })
})
