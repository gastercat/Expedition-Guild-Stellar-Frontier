// Expedition Guild: some people get a hello of their own at the reception
//
// Asked once each time the talk opens (npcOpen in eg_guild_npc.js); null means
// the usual hello. The first line that fits is said, from the top down, and
// each rests for a while afterwards.
//
// Who: never a name or a UUID, this repository is public. RH_WHO keeps the
// fingerprint of one: rhPrint(player.getUuid()). To add somebody, print theirs
// from a test script.
//
// Sources: UUIDUtil#createOfflinePlayerUUID (Minecraft 1.20.1, javap), an MD5
// of any text. persistentData as in eg_guild_npc.js. TeamData calls as there.

const RH_UUIDS = Java.loadClass('net.minecraft.core.UUIDUtil')
const RH_WHO = ['c96cd13e-1d23-3563-96d2-9af7c941bb02']
const RH_STORE = 'egsfReiHello'
const RH_MINUTE = 60000
const RH_OFTEN = [3, 2 * RH_MINUTE]     // so many visits within so long
const RH_HURT = 0.4                     // of full health
const RH_NIGHT = [14000, 23000]         // time of the Minecraft day
const RH_BOSS_HEALTH = 200              // or in BOSS_MEDALS (eg_boss_medals.js)
const RH_BOSS_RANGE = 48

// when: from rhState. rest: minutes until it may be said again.
const RH_LINES = [
  { id: 'hurt', when: s => s.health <= RH_HURT, rest: 3, face: 'pale', text: '「怎麼又把自己弄得傷痕累累的……先去休息一下，好嗎？」' },
  { id: 'june', when: s => s.date === '6-15', rest: 720, text: '「謝謝 Yoi，讓姐姐在這個世界也有了一個位置。」' },
  { id: 'july', when: s => s.date === '7-7', rest: 720, text: '「Nanase Sister Day 快樂，妹妹。」' },
  { id: 'boss', when: s => s.boss, rest: 0, text: '「做得很好呢。不過下次也要平安回來喔。」' },
  { id: 'quest', when: s => s.quests > s.questsBefore, rest: 5, text: '「辛苦了，妹妹。剩下的文書工作就交給姐姐吧。」' },
  { id: 'often', when: s => s.visits >= RH_OFTEN[0], rest: 5, text: '「嗯？想姐姐了？」' },
  { id: 'night', when: s => s.time >= RH_NIGHT[0] && s.time < RH_NIGHT[1], rest: 10, text: '「都這麼晚了，還要接委託嗎？Work Debt: NONE，記得嗎？」' },
  { id: 'hello', when: s => true, rest: 10, text: '「歡迎回來，Yoi 妹妹。今天想去哪裡冒險呢？」' }
]
const rhVisits = {}                     // player uuid -> times of the last visits

function rhPrint(uuid) {
  return String(RH_UUIDS.createOfflinePlayerUUID('egsf:' + uuid))
}

function rhKnows(player) {
  return RH_WHO.indexOf(rhPrint(player.getUuid())) >= 0
}

function rhStore(player) {
  const data = player.getPersistentData()
  if (!data.contains(RH_STORE)) data.put(RH_STORE, {})
  return data.getCompound(RH_STORE)
}

// Finished quests, and repeatable ones that are waiting to open again.
function rhQuests(team) {
  let count = 0
  NPC_TEAMS.INSTANCE.getAllChapters().toArray().forEach(chapter => {
    chapter.getQuests().toArray().forEach(quest => {
      if (team.isCompleted(quest) || (quest.canBeRepeated() && Number(team.getMilliSecondsUntilRepeatable(quest)) > 0)) count++
    })
  })
  return count
}

function rhState(player, store, now) {
  const id = String(player.getStringUuid())
  rhVisits[id] = (rhVisits[id] || []).filter(t => now - t < RH_OFTEN[1]).concat([now])
  const today = new Date(now)
  const quests = rhQuests(npcData(player))
  return {
    health: player.getHealth() / player.getMaxHealth(), date: `${today.getMonth() + 1}-${today.getDate()}`,
    boss: store.getBoolean('boss'), quests: quests, questsBefore: store.contains('quests') ? store.getInt('quests') : quests,
    visits: rhVisits[id].length, time: Number(player.level.getDayTime()) % 24000
  }
}

function rhPick(state, store, now) {
  return RH_LINES.filter(line => line.when(state) && now - Number(store.getLong('said_' + line.id)) >= line.rest * RH_MINUTE)[0] || null
}

// { text, face } or null. What was praised is not praised twice.
function rhHello(player, now) {
  if (!rhKnows(player)) return null
  const store = rhStore(player)
  const state = rhState(player, store, now)
  const line = rhPick(state, store, now)
  if (!store.contains('quests') || (line && line.id === 'quest')) store.putInt('quests', state.quests)
  if (!line) return null
  store.putLong('said_' + line.id, now)
  if (line.id === 'boss') store.putBoolean('boss', false)
  return { text: line.text, face: line.face || '' }
}

EntityEvents.death(event => {
  const boss = event.entity
  if (boss.isPlayer() || (!BOSS_MEDALS[String(boss.getType())] && boss.getMaxHealth() < RH_BOSS_HEALTH)) return
  // the server's players: somebody who fell in the fight is no longer in the level's
  npcGuard('boss', () => boss.getServer().getPlayers().forEach(player => {
    if (player.level === boss.level && player.distanceToEntity(boss) <= RH_BOSS_RANGE && rhKnows(player)) rhStore(player).putBoolean('boss', true)
  }))
})
