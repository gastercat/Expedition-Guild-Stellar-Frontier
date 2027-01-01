// Expedition Guild: the counter of the astral bureau
//
// Seiin (星音) listens at the antenna and keeps the bureau's copy of the licences
// (docs/design/13_EGSF_Story.md §7). One row in the window: which places are stamped and
// which is next, not the ones after that (as the paper itself, eg_astral_license.js). Who
// has a stamp and has lost the paper gets another for nothing. The first licence and every
// stamp come from quests, so nothing depends on this counter.
//
// Called by eg_guild_npc.js like rdRows and rdClick (eg_rocket_desk.js). abHolds looks at
// every slot, the other hand too; ccCount (eg_clockwork_core.js) does not.

const AB_ROW = 1202                     // next to RD_ROW
const AB_COUNTER = 'egsf:guild_counter_astral'
const AB_PAPER = 'egsf:astral_license'
const AB_AGAIN = [
  { text: '「弄丟的是紙，不是資格。底我都留著。……好了，這張還是熱的。」', face: 'smile' },
  { text: '「第幾張了？沒關係，我沒有在數。我只數拍子。」', face: '' }
]

function abStamps(player) { return global.EG_ASTRAL_STAMPS.filter(one => player.stages.has(one.stage)) }

function abNext(player) { return global.EG_ASTRAL_STAMPS.filter(one => !player.stages.has(one.stage))[0] || null }

function abHolds(player) {
  const bag = player.getInventory()
  for (let i = 0; i < bag.getContainerSize(); i++) if (String(bag.getItem(i).id) === AB_PAPER) return true
  return false
}

function abRows(player, talk) {
  if (talk.kind !== AB_COUNTER) return []
  const stamps = abStamps(player)
  if (stamps.length === 0) return []
  const lost = !abHolds(player)
  const next = abNext(player)
  const list = '已蓋章：' + stamps.map(one => one.name).join('、')
  return [{
    errand: 1, index: AB_ROW, name: '星界執照', icon: AB_PAPER, tag: '', note: lost ? '不在身上，點一下補發' : list,
    tip: list + '。' + (next ? '下一站：' + next.name + '，還沒蓋。' : '每一站都蓋過了。') + '弄丟了可以免費補發。', need: 1, have: lost ? 1 : 0, done: false, wait: 0, pay: []
  }]
}

function abClick(player, talk) {
  if (abRows(player, talk).length === 0) return null
  if (abHolds(player)) {
    if (oyAway(player.getServer())) return { text: OY_NOTE, face: '' }
    const next = abNext(player)
    return { text: next ? '「紀錄都在。下一站是' + next.name + '……章還沒刻好，先等我這邊的消息。」' : '「全部都蓋過了。……紙帶不夠長，我再去拿一捲。」', face: '' }
  }
  player.give(AB_PAPER)
  if (oyAway(player.getServer())) return { text: OY_DRAWER, face: '' }      // eg_orrery.js
  return AB_AGAIN[Math.floor(Math.random() * AB_AGAIN.length)]
}
