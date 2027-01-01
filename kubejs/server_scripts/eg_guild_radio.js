// Expedition Guild: the badge that carries voices
//
// docs/design/13_EGSF_Story.md §9. Rei gives it to whoever signs up for a class; from then on
// the guild's people speak to them wherever they are. The words: eg_guild_radio_lines.js. The
// window: client_scripts/eg_guild_radio.js.
//
// - It is kept by the player, not by the item: a lost badge changes nothing. A right click with
//   it turns the small talk off and on.
// - What happened (VO_STORY) is told once. It is found by looking at the quest book every two
//   seconds, so nothing in the book has to know. Who gets the badge late has heard it all.
// - Small talk (VO_CARE) comes again after its rest, never two within VO_GAP, and not while
//   something large is near.
// - No voice reaches the planets of Ad Astra: up there is only 星音 (eg_astral_comms.js), until the
//   orrery of the outpost gives light (eg_orrery.js). Then the moon hears them again: G7 first, once
//   for everybody, E3 back at the house, F3 on the way out after that.
//
// Kept in server.persistentData, for every player a text: { home, heard, said, turn, ... }.
//
// Sources: npcData, npcQuest, NPC_STAFF (eg_guild_npc.js), Level#isRainingAt, canSeeSky
// (Minecraft 1.20.1), Team#isPartyTeam, getMembers (ftb-teams 2001.3.2).

const VO_STORE = 'egsfGuildRadio'
const VO_BADGE = 'egsf:radio_badge'
const VO_DESK = 'egsf:guild_counter_reception'
const VO_MINUTE = 60000
const VO_GAP = 4 * VO_MINUTE
const VO_AWAY = 48                      // blocks from the counter that are out of the house
const VO_FAR = 64                       // who takes part in a fight
const VO_LARGE = 200                    // health
// [what it is: quest, stage or item; its id; what is said, in this order]
const VO_STORY = [
  ['quest', '1A0000000000001B', ['G1', 'D1']],
  ['quest', '2A0000000000001D', ['D2']],
  ['quest', '3E0000000000000E', ['G2']],
  ['quest', '3C00000000000001', ['C1']],
  ['stage', 'eg.chapter.3.first_hunt', ['D3']],
  ['quest', '4A00000000000040', ['C2']],
  ['stage', 'eg.chapter.4.first_defense', ['D4']],
  ['quest', '222D5CC7873F2922', ['G4', 'C3']],
  ['stage', 'eg.chapter.5.calamity_foreshadowing', ['D5']],
  ['item', 'iceandfire:ice_dragon_heart', ['C4_1']],
  ['item', 'iceandfire:lightning_dragon_heart', ['C4_2']],
  ['quest', '4F00000000000230', ['G5']],
  ['quest', '771000000000000F', ['D6']]
]
const VO_KILLS = { 'cataclysm:ignis': 'C4_3', 'cataclysm:netherite_monstrosity': 'C4_4' }
const VO_KING = 'irons_spellbooks:dead_king'
// Minutes until the same may be said again.
const VO_CARE = { B1: 8, B2: 30, B3: 15, B4: 40, B5: 180, B6: 0, B7: 90, B8: 0, E3: 30 }
const VO_LONG = 3 * 24 * 60 * VO_MINUTE // away from the server
const VO_VISIT = 180                    // minutes played without seeing Rei
const voBooks = {}                      // player uuid -> what is in the store
const voNow = {}                        // player uuid -> { deaths, low, health, calm }
let voHalved = {}                       // uuid of a monster -> the hunters have spoken

function voId(player) { return String(player.getStringUuid()) }

function voShelf(server) {
  const data = server.persistentData
  if (!data.contains(VO_STORE)) data.put(VO_STORE, {})
  return data.getCompound(VO_STORE)
}

// null: has no badge yet.
function voBook(player) {
  const id = voId(player)
  if (voBooks[id]) return voBooks[id]
  const text = String(voShelf(player.getServer()).getString(id))
  if (text) voBooks[id] = JSON.parse(text)
  return voBooks[id] || null
}

function voKeep(player) { voShelf(player.getServer()).putString(voId(player), JSON.stringify(voBooks[voId(player)])) }

function voLive(player) {
  const id = voId(player)
  if (!voNow[id]) voNow[id] = { deaths: [], low: false, health: 20, calm: 0 }
  return voNow[id]
}

// ---- saying it
function voReaches(player) {
  const where = String(player.level.dimension)
  return where.indexOf('ad_astra:') !== 0 || where === MO_MOON && oyLinked(player.getServer())
}

function voColour(name) {
  const staff = Object.keys(NPC_STAFF).map(id => NPC_STAFF[id]).filter(one => one.name === name)[0]
  return staff ? staff.color : '#7A5540'
}

// lines: [who, words, face, sound]. Together they are one group, or the pages of one person.
// weight: story (also in the chat), small, or now, which small talk makes way for.
function voSend(player, kind, lines, weight) {
  if (!voReaches(player)) return
  const part = i => lines.map(line => line[i] || '').join('|')
  player.sendData('egsf_radio', { kind: kind, weight: weight, who: part(0), words: part(1), face: part(2), sound: part(3), colour: lines.map(line => voColour(line[0])).join('|') })
  if (weight === 'story') lines.forEach(line => { if (line[1] !== '……') player.tell(Text.of(`「${line[0]}」：${line[1]}`).gray()) })
}

function voTell(player, key) {
  if (VO_GROUPS[key]) return voSend(player, 'group', VO_GROUPS[key], 'story')
  const lines = VO_LINES[key].map(line => ['澪'].concat(line))
  voSend(player, 'one', VO_PAGES.indexOf(key) >= 0 ? lines : lines.slice(0, 1), 'story')
}

function voOnce(player, keys) {
  const book = voBook(player)
  if (!book || !voReaches(player)) return
  keys.filter(key => !book.heard[key]).forEach(key => {
    book.heard[key] = 1
    voTell(player, key)
  })
  voKeep(player)
}

// Small talk: one of its lines, in turn. True when it was said.
function voCare(player, key, gap) {
  const book = voBook(player)
  const now = Date.now()
  if (!book || book.quiet || !voReaches(player) || now - (book.spoke || 0) < gap || now - (book.said[key] || 0) < VO_CARE[key] * VO_MINUTE) return false
  const lines = VO_LINES[key]
  const turn = book.turn[key] || 0
  book.said[key] = now
  book.spoke = now
  book.turn[key] = (turn + 1) % lines.length
  voSend(player, 'one', [['澪'].concat(lines[turn])], 'small')
  voKeep(player)
  return true
}

// ---- what happened
function voDone(player, team, what) {
  if (what[0] === 'stage') return player.stages.has(what[1])
  if (what[0] === 'item') return ccCount(player, what[1]) > 0            // eg_clockwork_core.js
  const quest = npcQuest(what[1])
  return !!quest && team.isCompleted(quest)
}

function voStory(player, book) {
  const open = VO_STORY.filter(what => what[2].some(key => !book.heard[key]))
  if (open.length === 0) return
  const team = npcData(player)
  open.filter(what => voDone(player, team, what)).forEach(what => voOnce(player, what[2]))
}

// The badge, for whoever has signed up. What was done before that is old news.
function voGive(player) {
  const p = player.blockPosition()
  const book = { home: [String(player.level.dimension), p.getX(), p.getZ()], heard: {}, said: {}, turn: {}, played: 0, seen: Date.now() }
  const team = npcData(player)
  VO_STORY.filter(what => voDone(player, team, what)).forEach(what => what[2].forEach(key => { book.heard[key] = 1 }))
  if (voParty(player)) book.heard.B8 = 1
  voBooks[voId(player)] = book
  player.give(VO_BADGE)
  voOnce(player, ['A1'])
}

function voParty(player) {
  const team = FTBTeamsAPI.api().getManager().getTeamForPlayer(player)
  return team.isPresent() && team.get().isPartyTeam() && team.get().getMembers().size() > 1
}

function voAway(player, book, far) {
  if (String(player.level.dimension) !== book.home[0]) return true
  return Math.abs(player.getX() - book.home[1]) > far || Math.abs(player.getZ() - book.home[2]) > far
}

// Back from the moon. Said at the house, where the words belong.
function voMoon(player, book, live) {
  const moon = String(player.level.dimension) === MO_MOON
  if (moon) {
    if (!book.heard.G7) voOnce(player, ['G7'])
    live.back = true
    return
  }
  const near = !voAway(player, book, 24)
  if (live.back && near && book.heard.G7) {
    live.back = false
    if (book.heard.E3) voCare(player, 'E3', 0)
    else {
      book.turn.E3 = 1
      voOnce(player, ['E3'])
    }
  } else if (near && book.heard.E3) live.home = true
  else if (live.home && !book.heard.F3 && voAway(player, book, 24)) voOnce(player, ['F3'])
}

// ---- something large
function voLargeNear(player) {
  return player.level.getEntitiesWithin(player.getBoundingBox().inflate(40)).filter(one => one.isLiving() && !one.isPlayer() && one.isAlive() && one.getMaxHealth() >= VO_LARGE && one.isMonster())
}

function voHalf(player, book) {
  const all = player.level.getEntitiesWithin(player.getBoundingBox().inflate(48)).filter(one => one.isLiving() && !!VO_HALF[String(one.getType())])      // the coils of the Naga are not
  all.forEach(one => {
    const id = voId(player) + one.getStringUuid()
    if (voHalved[id] || !one.isAlive() || one.getHealth() > one.getMaxHealth() / 2) return
    voHalved[id] = true
    if (!book.quiet) voSend(player, 'one', [['朔夜', VO_HALF[String(one.getType())]]], 'now')
  })
}

EntityEvents.death(event => {
  const key = VO_KILLS[String(event.entity.getType())]
  if (key) npcGuard('radio kill', () => voNear(event.entity).forEach(player => { voOnce(player, [key]) }))
})

EntityEvents.spawned(VO_KING, event => { npcGuard('radio king', () => voNear(event.entity).forEach(player => { voOnce(player, ['G3']) })) })

function voNear(entity) {
  return entity.getServer().getPlayers().filter(player => player.level === entity.level && player.distanceToEntity(entity) < VO_FAR)
}

// ---- small talk
function voOutside(player, book) { return voAway(player, book, VO_AWAY) && player.level.canSeeSky(player.blockPosition()) }

function voWatch(player, book, live) {
  const health = player.getHealth() / player.getMaxHealth()
  if (health <= 0.2 && player.isAlive()) live.low = true
  live.calm = health < live.health ? 0 : live.calm + 2
  live.health = health
  if (live.low && live.calm >= 6 && player.isAlive()) {
    live.low = false
    if (health < 0.8) return voCare(player, 'B3', VO_MINUTE)
  }
}

function voChat(player, book) {
  if (voLargeNear(player).length > 0) return
  const time = Number(player.level.getDayTime()) % 24000
  const out = voOutside(player, book)
  if (!book.heard.B8 && voParty(player)) {
    book.heard.B8 = 1
    if (voCare(player, 'B8', 0)) return
  }
  if (out && String(player.level.dimension) === 'minecraft:overworld') {
    if (time >= 14000 && time < 22500 && voCare(player, 'B4', VO_GAP)) { book.night = Math.floor(Number(player.level.getDayTime()) / 24000); return voKeep(player) }
    if (player.level.isRainingAt(player.blockPosition()) && voCare(player, 'B7', VO_GAP)) return
  }
  if ((book.played || 0) >= VO_VISIT && voCare(player, 'B5', VO_GAP)) book.played = 0
}

PlayerEvents.respawned(event => { npcGuard('radio death', () => voFell(event.player)) })

function voFell(player) {
  const live = voLive(player)
  const now = Date.now()
  live.low = false
  live.deaths = live.deaths.filter(t => now - t < 10 * VO_MINUTE).concat([now])
  player.getServer().scheduleInTicks(50, () => { npcGuard('radio fell', () => live.deaths.length < 3 || !voCare(player, 'B2', VO_MINUTE) ? voCare(player, 'B1', VO_MINUTE) : true) })
}

PlayerEvents.loggedIn(event => { event.server.scheduleInTicks(160, () => { npcGuard('radio back', () => voBack(event.player)) }) })

function voBack(player) {
  const book = voBook(player)
  if (!book) return
  const away = Date.now() - book.seen
  book.seen = Date.now()
  if (away > VO_LONG) voCare(player, 'B6', 0)
  voKeep(player)
}

// ---- at the counter. A line for the hello there, or null (npcOpen, eg_guild_npc.js).
function voHello(player) {
  const book = voBook(player)
  if (!book) return null
  book.played = 0
  const time = Number(player.level.getDayTime())
  const late = book.night !== undefined && Math.floor(time / 24000) === book.night && time % 24000 < 23500
  const key = late ? 'F2' : book.heard.F1 ? '' : 'F1'
  if (key === 'F1') book.heard.F1 = 1
  if (late) delete book.night
  voKeep(player)
  return key ? { text: `「${VO_LINES[key][0][0]}」`, face: '' } : null
}

// ---- the start of a rocket (eg_rocket_fuel.js)
function voLaunch(player) {
  if (String(player.level.dimension) === 'minecraft:overworld') voOnce(player, ['G6'])
}

// ---- the badge in the hand
ItemEvents.rightClicked(VO_BADGE, event => { npcGuard('radio badge', () => voSwitch(event.player)) })

function voSwitch(player) {
  const book = voBook(player)
  if (!book) return player.setStatusMessage(Text.gray('它還不認得你。先去總部櫃台找澪登記職業。'))
  book.quiet = !book.quiet
  voKeep(player)
  player.setStatusMessage(book.quiet ? Text.gray('徽章轉小聲了。閒聊先不播，重要的事還是會說。') : Text.gold('徽章轉回來了，聽得到大家閒聊。'))
}

ServerEvents.recipes(event => {
  event.shapeless(VO_BADGE, ['minecraft:lapis_lazuli', 'minecraft:gold_nugget', 'minecraft:string']).id('egsf:radio_badge')
})

// ---- every two seconds
function voLook(player, tick) {
  if (!player.isAlive()) return
  const book = voBook(player)
  if (!book) return cdSigned(player) && voReaches(player) ? voGive(player) : null
  if (!voReaches(player)) return
  voStory(player, book)
  voMoon(player, book, voLive(player))
  if (!book.heard.A2 && voAway(player, book, 24)) voOnce(player, ['A2'])
  voHalf(player, book)
  voWatch(player, book, voLive(player))
  if (tick % 600 < 40) voChat(player, book)
  if (tick % 1200 < 40) {
    book.played = (book.played || 0) + 1
    book.seen = Date.now()
    voKeep(player)
  }
}

ServerEvents.tick(event => {
  const tick = event.server.getTickCount()
  if (tick % 40 !== 21) return
  event.server.getPlayers().forEach(player => { npcGuard('radio', () => voLook(player, tick)) })
  if (tick % 72000 < 40) voHalved = {}
})
