// Expedition Guild: what the people behind the counters ask for themselves
//
// Every head has one errand of two or three steps, told in the talk window
// (Project Maintainer, 2026-12-24; the stories are docs/design/13 §7). What has to
// be done, when it opens and what it pays is in scripts/build_errands.py: hidden
// quests, so the team's progress is kept by FTB Quests. Here is what is said, and
// the four things a quest cannot check itself:
//   goods   brought to the counter
//   go      kills and places: FTB Quests sees those, here they are only reported
//   ask     talk to somebody else at their counter
//   pick    an answer in the window; right: the only one that counts, else all do
//   watch   stay at the warehouse counter for a minute at night
//   gift    nothing to do
//
// eg_guild_npc.js calls erRows, erClick, erMeet and erPages. A step is two quests,
// accepted and done: a kill or a place counts only once it was accepted. The steps
// are the team's, the rewards are for everybody in it.
//
// No pronouns for whoever has none yet (see NPC_STAFF).
//
// Sources: as eg_guild_npc.js. TeamData#hasUnclaimedRewards: ftb-quests-forge-
// 2001.4.22, javap.

const ER_ROW = 1000                     // rows from here on belong to an errand
const ER_PICK = 1100                    // and from here on they are answers
const ER_WATCH = { range: 6, seconds: 60, from: 13000, to: 23000, knocks: [15, 40] }
const ER_KNOCKS = [0, 9, 18, 54, 63, 72]   // ticks: three, a pause, three

const ER_ERRANDS = {
  'egsf:guild_counter_kitchen': { n: 1, steps: [
    { way: 'goods', ask: '「日誌第 9 天那排菜，你也看過吧？外面的野菜長得太整齊了，我懷疑就是它。幫我整株帶回來！」',
      thanks: '「你看，每一株的間距都一樣……真的有人種過。每天去看三次，看到它自己跑出門了。」' },
    { way: 'goods', ask: '「我種回去，它長得好好的！換你也種一輪給我看。要種整齊喔，他會看。」',
      thanks: { text: '「好甜！……這才不是雜草。誰說的，出來跟我道歉！」', face: 'puff' } },
    { way: 'goods', ask: '「煮成菜湯吧，每個人都喝得到的那種。菜名我想好了，煮好再告訴你。」',
      thanks: '「就叫『第 9 天的菜湯』。菜單上寫著：炊事推薦。……不是我，是隊上的那位炊事。」' }
  ] },
  'egsf:guild_counter_engineering': { n: 2, steps: [
    { way: 'goods', ask: '「那頭到處吞鐵的機械獸，我想知道是誰造的。先給我 4 個精密構件，我做一組拆它的工具。」',
      thanks: '「夠細。接下來只差一頭肯讓我拆的。」' },
    { way: 'goods', ask: '「工具好了。帶 2 組供彈機來，我保證……盡量裝得回去。」',
      thanks: '「漂亮！每一根彈簧都能換，連螺絲都編了號。做它的人，我想請他吃頓飯。」' },
    { way: 'goods', ask: '「編號太多，我抄到手痠。幫我帶一塊剪貼板，我一個一個對。」',
      thanks: { text: '「……對完了。最早的那一批，比公會還老。做它的人早就下班了，它還在上班。」', face: 'serious' } }
  ] },
  'egsf:guild_counter_forge': { n: 3, steps: [
    { way: 'goods', ask: '「這裡暗。不是我的問題，是燈的問題。帶 4 盞燈籠來。」',
      thanks: '「嗯，亮了。……字怎麼還是這麼小。」' },
    { way: 'pick', ask: '「這張圖拿去，唸一次。我看得懂，我是在考你。……柄長多少？」', question: '「柄長多少？大聲一點。」',
      picks: ['柄長三十一', '柄長三十七', '柄長十三'], right: 0, wrong: '「……不對吧。你再看一次。看清楚一點。」',
      thanks: '「三十一。對，我就說是三十一。……我剛剛說三十七？沒有。」' },
    { way: 'goods', ask: '「帶一支望遠鏡來。給學徒用的。學徒的眼睛不好，不是我。」',
      thanks: '「……喔。原來火星是有顏色的。咳，我替學徒試一下而已。」' }
  ] },
  'egsf:guild_counter_arcane': { n: 4, steps: [
    { way: 'goods', ask: '「鐵片上那個字，我想換個方向查。帶 4 個書櫃來，什麼書都好，越不相干越好。」',
      thanks: { text: '「食譜、船務、怎麼養羊……都沒有。不過羊那本寫得很好，我看完了。」', face: 'stuck' } },
    { way: 'goods', ask: '「也許要找會發光的書。附魔書，2 本，哪一種都可以。」',
      thanks: { text: '「會發光，但是一樣看不懂。現在我有兩種看不懂的東西了。」', face: 'stuck' } },
    { way: 'pick', ask: '「書都翻完了，換問你。不用學問，看第一眼就好：這個字，像什麼？」', question: '「不用想太久。像什麼？」',
      picks: ['像一扇門', '像有人在揮手', '像寫錯字'],
      thanks: ['「……門。開著的，還是關著的？算了，這題我自己想。」', '「揮手可以是打招呼，也可以是叫人別過來。……我把這句記下來。」', '「七年來，你是第一個敢這樣說的。……其實我也想過。」'] }
  ] },
  'egsf:guild_counter_armory': { n: 5, steps: [
    { way: 'ask', of: 'egsf:guild_counter_warehouse', ask: '「少一顆。一排十二顆，現在十一顆。……倉庫借過那一盤，麻煩你去問。」',
      there: '「亮亮的那顆？喔……我看它滾來滾去很可憐，就送給廚房了。」',
      thanks: '「廚房。……彈殼，在廚房。好。我沒有生氣。」' },
    { way: 'ask', of: 'egsf:guild_counter_kitchen', ask: '「再麻煩你跑一趟。就說……我只是想知道它好不好。」',
      there: { text: '「這顆嗎？它壓菜單剛剛好耶！……好啦好啦，拿回去。我有洗過喔。」', face: 'puff' },
      thanks: { text: '「……有湯的味道。編號對，是它。歡迎回來。」', face: 'aim' } }
  ] },
  'egsf:guild_counter_hunt': { n: 6, steps: [
    { way: 'go', ask: '「臉上這道是蜘蛛抓的。不痛！但是我想討回來。15 隻，你打，我在旁邊喊加油！」',
      thanks: { text: '「爽快！你看，我完全沒事，一點都不——（碰）嗚。」', face: 'ouch' } },
    { way: 'goods', ask: '「……好啦，有一點點痛。不要跟別人說。幫我帶 8 塊白羊毛和 2 瓶蜂蜜，要包紮。」',
      thanks: { text: '「輕、輕一點！嘶……好了。這也算打贏一場，對吧？」', face: 'ouch' } }
  ] },
  'egsf:guild_counter_appraisal': { n: 7, steps: [
    { way: 'goods', ask: { text: '「你剛剛有看到花瓶嗎？沒有？很好。……那你有沒有黏的東西？史萊姆球，4 顆。」', face: 'careful' },
      thanks: '「黏住了。歪了一點點。只要站在這個角度，就看不出來。」' },
    { way: 'goods', ask: '「裂縫還是很明顯。書上說，用金子把縫填起來，反而會變貴。4 個金錠。」',
      thanks: '「……比原本好看。這樣我說它本來就長這樣，也不算說謊了。」' },
    { way: 'goods', ask: { text: '「花瓶裡沒有花，會被懷疑。矢車菊 3 朵，藍色的，跟旁邊這團比較配。」', face: 'careful' },
      thanks: '「完美。謝謝你，什麼都沒有看到。」' }
  ] },
  'egsf:guild_counter_warehouse': { n: 8, steps: [
    { way: 'goods', ask: { text: '「今晚我想再值一次夜班。你陪我，好不好？先帶 2 杯熱可可，我怕睡著。」', face: 'yawn' },
      thanks: '「好燙。……天黑以後來找我，我們一起聽。」' },
    { way: 'watch', ask: '「天黑以後站在櫃台旁邊就好，聽一分鐘。不管聽到什麼，都不要去開門。」',
      thanks: '「三下，停一下，再三下。你也聽到了，對吧。……太好了，不是只有我。等等，這樣不太好。」' }
  ] },
  'egsf:guild_counter_quartermaster': { n: 9, steps: [
    { way: 'goods', ask: '「月底盤點，有六份口糧要換新的。帶 6 個麵包來。……不用問是誰的，帳上寫誤差。」',
      thanks: { text: '「六份，齊了。換下來的還能吃，你拿去。每個月都是這樣。」', face: 'worry' } },
    { way: 'pick', ask: { text: '「上面說，太久沒人領的要結案。……這六份，你覺得呢？」', face: 'worry' }, question: '「你覺得呢？我只是問問。」',
      picks: ['結案吧', '再留一個月', '我來簽收'],
      thanks: ['「……好。下個月再結。這個月的印泥剛好乾了。」', '「嗯。盤點誤差。寫起來也比較順手。」', { text: '「筆跡不對。……不過，謝謝你。會問的人不多。」', face: 'worry' }] }
  ] },
  'egsf:guild_counter_exploration': { n: 10, steps: [
    { way: 'go', ask: '「地圖要重畫！先補近的：一座村莊、一座廢棄礦坑。你走進去，我就知道了。」',
      thanks: '「村莊畫好了，礦坑也畫好了。你走路好直喔，我都是用繞的。」' },
    { way: 'go', ask: '「下面也要畫！去下界站一下就好，太熱的話可以馬上回來。」',
      thanks: '「下界很好畫，整張塗紅。省了好多顏料！」' },
    { way: 'goods', ask: '「最後一頁！帶 8 張紙來，我這次一定……奇怪，又是這一頁。」',
      thanks: { text: '「……好啦，不是印壞。是櫃台請我們別印的。問 Rei？不要啦，她那天笑得好奇怪。」', face: 'oops' } }
  ] },
  'egsf:guild_counter_reception': { n: 11, steps: [
    { way: 'gift', ask: '「大家都跟我說了，你這陣子幫了好多忙。……坐一下吧，茶剛泡好。」',
      thanks: '「這次沒有忘記喝。……趁熱，好嗎？」' }
  ] }
}
const erWatching = {}                   // player uuid -> seconds listened

function erId(n, step, kind) {
  return '4E00000000' + [n, step, kind].map(v => (v < 16 ? '0' : '') + v.toString(16).toUpperCase()).join('')
}

function erSaid(line) {
  return line.text ? line : { text: line, face: '' }
}

// Where this player is in the errand of that counter, or null: the first step that
// is not done, or whose reward they have not taken.
function erNow(player, kind, data) {
  const errand = ER_ERRANDS[kind]
  if (!errand) return null
  for (let i = 0; i < errand.steps.length; i++) {
    let done = npcQuest(erId(errand.n, i + 1, 1))
    let accept = npcQuest(erId(errand.n, i + 1, 0))
    if (data.isCompleted(done) && !data.hasUnclaimedRewards(player.getUuid(), done)) continue
    return data.isCompleted(accept) || data.canStartTasks(accept) ? { step: errand.steps[i], accept: accept, done: done } : null
  }
  return null
}

// ---- the window
function erHave(player, data, task) {
  return Math.min(Number(task.getMaxProgress()), Number(data.getProgress(task)) + npcCarried(player, task))
}

function erNote(player, now, data) {
  if (!data.isCompleted(now.accept)) return '點一下聽聽看'
  if (data.isCompleted(now.done)) return '做完了，點一下回報'
  if (now.step.way === 'pick') return '點一下回答'
  if (now.step.way === 'gift') return '點一下收下'
  const tasks = now.done.getTasks().toArray()
  if (now.step.way !== 'goods' && Number(tasks[0].getMaxProgress()) === 1 && tasks.length === 1) return '還沒完成'
  const count = `${tasks.reduce((sum, task) => sum + erHave(player, data, task), 0)} / ${tasks.reduce((sum, task) => sum + Number(task.getMaxProgress()), 0)}`
  return now.step.way === 'goods' && tasks.some(task => npcCarried(player, task) > 0) ? `${count}　點一下交出去` : count
}

function erRows(player, talk, data) {
  const now = erNow(player, talk.kind, data)
  if (!now) return []
  if (talk.pick === 'answer') {
    return now.step.picks.map((text, i) => ({ index: ER_PICK + i, name: text, icon: 'minecraft:paper', tag: '', note: '點一下這樣回答', need: 1, have: 0, done: false, wait: 0, pay: [] }))
  }
  const icon = npcStepIcon(now.done)
  return [{
    errand: 1, index: ER_ROW, name: String(now.done.getRawTitle()), icon: icon[0], tag: icon[1], note: erNote(player, now, data),
    tip: data.isCompleted(now.accept) ? npcTip(now.done) : '', need: 1, have: data.isCompleted(now.done) ? 1 : 0, done: false, wait: 0, pay: []
  }]
}

// The same for the book, when the window does not open.
function erPages(player, talk, data) {
  return erRows(player, talk, data).reduce((all, row) => all.concat([npcText('\n\n'), npcLink(`▶ ${row.name}`, `give ${row.index}`, row.tip || row.note)]), [])
}

// ---- a click
function erClick(player, talk, index) {
  const data = npcData(player)
  const now = erNow(player, talk.kind, data)
  if (!now) return null
  if (index >= ER_PICK) return erPicked(player, talk, now, data, index - ER_PICK)
  if (!data.isCompleted(now.accept)) {
    npcRead(now.accept, data)
    npcPay(player, now.accept, data)
    return erSaid(now.step.ask)
  }
  npcPay(player, now.accept, data)       // somebody else of the team accepted: the papers are for everybody
  if (data.isCompleted(now.done)) return erReport(player, now, data, 0)
  return erTry(player, talk, now, data)
}

function erTry(player, talk, now, data) {
  if (now.step.way === 'pick') {
    talk.pick = 'answer'
    return erSaid(now.step.question)
  }
  if (now.step.way === 'gift') return erFinish(player, now, data, 0)
  if (now.step.way !== 'goods') return erSaid(now.step.ask)
  const tasks = now.done.getTasks().toArray()
  if (tasks.every(task => npcCarried(player, task) === 0)) return erSaid(now.step.ask)
  // one kind that is all in already must not take more
  tasks.filter(task => !data.isCompleted(task)).forEach(task => task.submitTask(data, player))
  if (data.isCompleted(now.done)) return erReport(player, now, data, 0)
  return erSaid('「先收下了，還差一點。不急。」')
}

function erPicked(player, talk, now, data, pick) {
  if (now.step.way !== 'pick' || !data.isCompleted(now.accept) || pick >= now.step.picks.length) return null
  if (now.step.right !== undefined && pick !== now.step.right) return erSaid(now.step.wrong)
  talk.pick = ''
  return erFinish(player, now, data, pick)
}

function erFinish(player, now, data, pick) {
  npcRead(now.done, data)
  return erReport(player, now, data, pick)
}

function erReport(player, now, data, pick) {
  npcPay(player, now.done, data)
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound minecraft:entity.experience_orb.pickup player @s ~ ~ ~ 0.6 0.7`)
  return erSaid(Array.isArray(now.step.thanks) ? now.step.thanks[pick] : now.step.thanks)
}

// Whoever is asked at this counter for somebody else's errand, or null.
function erMeet(player, kind) {
  const data = npcData(player)
  const now = Object.keys(ER_ERRANDS).map(home => erNow(player, home, data))
    .filter(n => n && n.step.of === kind && data.isCompleted(n.accept) && !data.isCompleted(n.done))[0]
  if (!now) return null
  npcRead(now.done, data)
  return erSaid(now.step.there)
}

// ---- the night watch
function erNearCounter(player, kind) {
  let near = false
  npcEach(player.getServer(), (server, key, here) => {
    const place = npcPlace(server, key)
    if (here === kind && place.level === player.level && npcFar(player, place.x + 0.5, place.y, place.z + 0.5) < ER_WATCH.range * ER_WATCH.range) near = true
  })
  return near
}

function erListens(player) {
  const hour = Number(player.level.getDayTime()) % 24000
  if (hour < ER_WATCH.from || hour > ER_WATCH.to || !erNearCounter(player, 'egsf:guild_counter_warehouse')) return null
  const data = npcData(player)
  const now = erNow(player, 'egsf:guild_counter_warehouse', data)
  return now && now.step.way === 'watch' && data.isCompleted(now.accept) && !data.isCompleted(now.done) ? now : null
}

// Only for that player, from behind the counter's wall: nobody is there.
function erKnock(player) {
  ER_KNOCKS.forEach(ticks => player.getServer().scheduleInTicks(ticks + 1, () => {
    player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound minecraft:block.wood.hit block @s ~ ~ ~-7 1.4 0.55 0.5`)
  }))
}

function erListen(player) {
  const id = String(player.getStringUuid())
  const now = erListens(player)
  if (!now) {
    if (erWatching[id]) player.setStatusMessage(Text.gray('你走開了。要重新聽一次。'))
    delete erWatching[id]
    return
  }
  erWatching[id] = (erWatching[id] || 0) + 1
  if (erWatching[id] === 1) player.setStatusMessage(Text.gray('你安靜下來，仔細聽。'))
  if (ER_WATCH.knocks.indexOf(erWatching[id]) >= 0) erKnock(player)
  if (erWatching[id] < ER_WATCH.seconds) return
  delete erWatching[id]
  npcRead(now.done, npcData(player))
  player.setStatusMessage(Text.gold('一分鐘了。跟管理員說一聲吧。'))
}

ServerEvents.tick(event => {
  if (event.server.getTickCount() % 20 !== 0) return
  event.server.getPlayerList().getPlayers().forEach(player => npcGuard('watch', () => erListen(player)))
})
