// Expedition Guild: what is written on the Arcanist's staffs
//
// One line of flavour under each, and from 啟明 on what the staff can do besides
// casting (startup_scripts/eg_star_mark.js). 焚天 and 凜冬 have their own lines from
// eg_corona_staff.js and eg_frost_staff.js. The arcanist's other weapons of the
// guild can do it as well and get the same lines.
//
// Source: ItemEvents.tooltip and event.add as in eg_story_tooltip.js.

const AT_SAYS = {
  'egsf:first_light_staff': '第一天上班就發的。院長說它最大的優點是不會炸。',
  'egsf:daystar_staff': '天亮以前，最早亮起來的那一顆。',
  'egsf:star_law_staff': '星星照規矩走，法術也是。',
  'egsf:fire_law_staff': '火的規矩很簡單：先燒遠的，再燒近的。',
  'egsf:ice_law_staff': '兩片冰翼合起來，剛好擋得住一陣風。',
  'egsf:thunder_law_staff': '打雷以前會先亮一下，那是禮貌。',
  'egsf:corona_ice_staff': '龍骨之間結了一層冰，怎麼曬都不化。',
  'egsf:corona_thunder_staff': '四根矛尖，雷自己會挑一根。',
  'egsf:starfall_staff': '摘了一顆星下來，碎片還跟著它。',
  'egsf:moonprayer_staff': '外圈八顆珠子，剛好是月亮走完一圈。',
  'egsf:yuheng_staff': '三條路走到這裡，合成一條。環還有兩段是暗的。'
}
// what a staff of Ch6 does of itself (server_scripts/eg_ch6_staff_skills.js)
const AT_SKILLS = {
  'egsf:starfall_staff': ['星墜：', '星痕滿五顆，天上會砸下一顆隕星'],
  'egsf:yuheng_staff': ['三種星光：', '火點星墜，冰點霜環，雷與神聖點接力星。一次亮一種'],
  'egsf:moonprayer_staff': ['接力星：', '引星吃到第一顆，怪身上留一顆銀星，下一個打中的人接走']
}
const AT_CASTS = [
  Text.gold('按住左鍵：').append(Text.gray('引星，吃掉怪身上的星痕，回魔')),
  Text.gold('按住職業技能鍵（預設 X）：').append(Text.gray('元素刃，最多燒掉一半魔力'))
]

ItemEvents.tooltip(event => {
  Object.keys(AT_SAYS).forEach(id => event.add(id, Text.darkGray(AT_SAYS[id]).italic()))
  Object.keys(AT_SKILLS).forEach(id => event.add(id, Text.gold(AT_SKILLS[id][0]).append(Text.gray(AT_SKILLS[id][1]))))
  const items = global.EG_GEAR.items
  Object.keys(items).filter(id => items[id].cls === 'arcanist' && !items[id].armor && items[id].chapter >= global.EG_STARMARK.first && id !== 'egsf:broken_staff')
    .forEach(id => event.add(id, AT_CASTS))
})
