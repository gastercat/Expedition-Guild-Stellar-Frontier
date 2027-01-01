// Expedition Guild: what is said round the Harbinger, the last page of the journal, and the signal that turns away
//
// docs/design/12_EGSF_Chapter_Content.md §3 "先驅者與終章", 13 §3. Lines agreed with the Project Maintainer, 2027-01-02.
// The fight: eg_harbinger.js, the place: eg_harbinger_site.js.
//
// - Who has seen the outpost is told the way to the circle once it is grade C, no longer to the outpost (moTell).
// - The story is for everybody once (HR_DOWN, HR_GIVEN), the fight as often as wanted: 星音 at the counter on the moon plays the
//   recorded signal again, and the circle puts the Harbinger back together. So whoever comes late has it all too.
// - The last page is an item of its own, one for each. Lost before it was handed over: it lies in the circle again.
// - 澪 takes it at the reception and does not read it. What is on the back is for Ch11.
//
// npcShow, npcOpen: eg_guild_npc.js. voSend: eg_guild_radio.js.

const HR_FOUND = 'eg.found.harbinger'
const HR_DOWN = 'eg.harbinger.down'
const HR_GIVEN = 'eg.last_page.given'
const HR_PAGE = 'egsf:last_page'
const HR_NEAR = 32
const HR_FAR = 60
const HR_LATE = 30000                   // ms after it fell, before the page counts as lost
const HR_ROW = 1206                     // next to those of eg_orrery.js
const HR_REST = 600000                  // ms until the signal is played again
const HR_TEXT = [
  '第 52 天\n\n隊長以為牠是來接我們的。\n\n牠只會說一句話，隊長聽成了歡迎。',
  '門只開一下子，我把他推過去了。\n\n他一定會生氣。',
  '我把牠關掉了。\n\n站在這裡，看得到家。\n\n\n　　　　——阿特拉斯',
  '\n\n\n\n　　　給櫃台'
]
const hrTold = {}                       // player uuid -> told the way on this visit

function hrHas(player, tag) { return player.getTags().contains(tag) }

function hrAway(player, site) {
  const dx = site.x - player.getX(), dz = site.z - player.getZ()
  return [dx, dz, Math.sqrt(dx * dx + dz * dz)]
}

// ---- the way there. True: this took the place of the way to the outpost (moTell, eg_moon_outpost.js).
function hrTell(player, place) {
  const site = mtHas(place, 'c') && hrHas(player, MO_FOUND) ? hxRead(player.getServer()) : null
  if (!site || site.step !== 'done') return false
  const way = hrAway(player, site)
  if (way[2] < HR_NEAR) hrFinds(player, site)
  else if (!hrHas(player, HR_FOUND) && !hrTold[String(player.getStringUuid())] && way[2] > HR_FAR) hrWay(player, site, way)
  return true
}

function hrWay(player, site, way) {
  hrTold[String(player.getStringUuid())] = true
  const side = MO_WAYS[(Math.round(Math.atan2(-way[0], way[1]) / 0.7853982) + 8) % 8]
  asSay(player, '', `聽得很清楚。訊號在你的${side}邊，大概 ${Math.round(way[2] / 10) * 10} 格。座標 X ${site.x}、Z ${site.z}，我唸兩次。……還是抄下來比較好。`)
}

function hrFinds(player, site) {
  if (hrHas(player, HR_DOWN) && !hrHas(player, HR_GIVEN) && !hgFight && ccCount(player, HR_PAGE) === 0 && site.won && Date.now() - (site.fell || 0) > HR_LATE) hrPage(player)
  if (hrHas(player, HR_FOUND)) return
  player.addTag(HR_FOUND)
  if (site.won) return
  asSay(player, 'heard', '訊號是從牠身上出來的。可是牠……睡著了。')
  player.getServer().scheduleInTicks(130, () => { hgGuard('chief', () => voSend(player, 'one', [['晴楓', '關著的時候外殼是咬死的。要停掉訊號，得先讓牠醒。']], 'story')) })
}

// ---- it wakes
function hrWakes(player) {
  asSay(player, 'heard', '牠在說話。同一句，一直重複。……我聽不懂，可是不像歡迎。')
  if (ccSlot(player) < 0) return
  player.getServer().scheduleInTicks(110, () => {
    ccTick(player, 1)
    player.tell(Text.of({ text: '「喀……喀。牠也很冷。」', color: 'gray', italic: true }))
  })
}

// ---- it falls. players: who was there.
function hrFell(server, players) {
  const first = players.filter(player => !hrHas(player, HR_DOWN))
  players.forEach(player => { player.addTag(HR_DOWN) })
  if (first.length === 0) return
  const say = (ticks, face, words) => { server.scheduleInTicks(ticks, () => { first.forEach(player => { asSay(player, face, words) }) }) }
  server.scheduleInTicks(170, () => { first.forEach(player => { hgGuard('page', () => hrPage(player)) }) })
  say(230, 'heard', '……停了。')
  say(340, 'heard', '等一下。沒有停，只是不朝著我們了。現在朝著……一顆紅色的。')
}

function hrPage(player) {
  player.give(HR_PAGE)
  player.tell('§7牠胸口裡夾著一張紙，摺得很小。')
}

ItemEvents.rightClicked(HR_PAGE, event => {
  if (String(event.hand) === 'MAIN_HAND') hgGuard('read', () => npcShow(event.player, HR_TEXT.map(text => ['', { text: text }])))
})

// ---- to the reception (npcOpen), or null
function hrMeet(player, kind) {
  if (kind !== VO_DESK || hrHas(player, HR_GIVEN) || ccCount(player, HR_PAGE) === 0) return null
  ccTake(player, HR_PAGE, 1)
  player.addTag(HR_GIVEN)
  return { text: '「等你們都回來，我再看。」', face: 'pale' }
}

// ---- once more
function hrRows(player, kind) {
  const site = kind === OY_DESK ? hxRead(player.getServer()) : null
  if (!site || !site.won) return []
  return [{ errand: 1, index: HR_ROW, name: '把錄下來的訊號再放一次', icon: 'minecraft:nether_star', tag: '', note: '石圈會照著把牠拼回來', tip: '可以再打一次先驅者，不用地獄之星。第一次打倒牠的人一樣拿得到最後一頁。', need: 1, have: 1, done: false, wait: Math.max(0, (site.played || 0) + HR_REST - Date.now()), pay: [] }]
}

function hrClick(player) {
  const server = player.getServer()
  const site = hxRead(server)
  if (!site || !site.won) return null
  if (Date.now() - (site.played || 0) < HR_REST) return { text: '「剛剛才放過。讓那些石頭涼一下。」', face: '' }
  site.won = false
  site.played = Date.now()
  hxWrite(server, site)
  return { text: '「……好，我放了。石圈那邊會有點吵。」', face: 'heard' }
}

ServerEvents.tick(event => {
  if (event.server.getTickCount() % 40 === 27) event.server.getPlayers().forEach(player => { if (String(player.level.dimension) !== MO_MOON) delete hrTold[String(player.getStringUuid())] })
})
