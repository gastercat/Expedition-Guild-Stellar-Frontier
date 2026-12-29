// Expedition Guild: the three rocket parts the departments make
//
// docs/design/12_EGSF_Chapter_Content.md §3 "發射場" (prices agreed with the Project
// Maintainer, 2026-12-29). Everybody flies a rocket of their own, so these can be had again
// and again, one for one payment. The first gyro is the one from the locked room, a team
// reward of the first quest of Chapter 7; the counter only makes copies.
//
// One row in the window of each of the three counters, from the first quest of the chapter
// on. It also shows while the counter is still closed (npcClosed): moving in is a side
// quest, the rocket is not.
//
// Called by eg_guild_npc.js (npcRows, npcWindow, npcPage) like ccRows and ccClick, whose
// ccCount and ccTake this uses. Items: startup_scripts/eg_rocket_parts.js.

const RD_ROW = 1201                     // next to CC_ROW, before CD_ROW
const RD_OPEN = '7710000000000001'      // 月球在回話
const RD_DESKS = {
  'egsf:guild_counter_engineering': {
    item: 'egsf:nav_gyro', name: '導航陀螺儀', face: 'serious', tip: '1 個精密構件。', need: [[['create:precision_mechanism'], 1]],
    ask: '「原件只有一顆，我不敢拆，照著外面量的。帶 1 個精密構件來，我仿一顆給你。」',
    done: '「轉起來一樣穩。……但是我做的，內側沒有字。」'
  },
  'egsf:guild_counter_arcane': {
    item: 'egsf:rune_circuit', name: '符文電路板', face: '', tip: '1 個精密構件、2 瓶普通墨水。', need: [[['create:precision_mechanism'], 1], [['irons_spellbooks:common_ink'], 2]],
    ask: '「機器負責算，符文負責記。我需要 1 個精密構件和 2 瓶普通墨水。這件事我只用一點就說明完了，很難得。」',
    done: '「好了。每一筆我都檢查過三次。……第四次是因為我喜歡看。」'
  },
  'egsf:guild_counter_forge': {
    item: 'egsf:heat_tile', name: '龍鋼隔熱瓦', face: 'listen', tip: '1 塊龍鋼錠，火、冰、雷都可以。',
    need: [[['iceandfire:dragonsteel_fire_ingot', 'iceandfire:dragonsteel_ice_ingot', 'iceandfire:dragonsteel_lightning_ingot'], 1]],
    ask: '「龍鋼一塊，哪一種都行。瓦要打得薄，薄到聽得出來。」',
    done: '「敲敲看。……對，就是這個聲音。龍火燒不穿，天也燒不穿。」'
  }
}

function rdHas(player, need) {
  return need[0].reduce((sum, id) => sum + ccCount(player, id), 0) >= need[1]
}

function rdReady(player, desk) { return desk.need.every(need => rdHas(player, need)) }

function rdPay(player, need) {
  let left = need[1]
  need[0].forEach(id => {
    const take = Math.min(left, ccCount(player, id))
    if (take > 0) ccTake(player, id, take)
    left -= take
  })
}

function rdRows(player, talk, data) {
  const desk = RD_DESKS[talk.kind]
  if (!desk || talk.shelf >= 0 || !data.isCompleted(npcQuest(RD_OPEN))) return []
  const ready = rdReady(player, desk)
  return [{ errand: 1, index: RD_ROW, name: desk.name, icon: desk.item, tag: '', note: ready ? '點一下交出材料' : '火箭零件，每架一個', tip: desk.tip, need: 1, have: ready ? 1 : 0, done: false, wait: 0, pay: [] }]
}

function rdClick(player, talk) {
  const desk = RD_DESKS[talk.kind]
  if (rdRows(player, talk, npcData(player)).length === 0) return null
  if (!rdReady(player, desk)) return { text: desk.ask, face: desk.face }
  desk.need.forEach(need => rdPay(player, need))
  player.give(desk.item)
  return { text: desk.done, face: desk.face }
}
