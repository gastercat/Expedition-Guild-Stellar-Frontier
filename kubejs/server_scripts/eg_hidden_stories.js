// Expedition Guild: stories the quest book does not tell until they have happened
//
// docs/design/13_EGSF_Story.md §8 (spoilers; Project Maintainer, 2026-12-25). Each
// is one quest in chapters/hidden_stories.snbt, invisible until completed, and is
// completed here:
//   the knock    after the stolen arms came back, late at night beside a chest with
//                a door near: somebody knocks for a minute. Nobody may open.
//   the garden   the three wild plants of Ch0 side by side at a ruined portal
// Two hints each, none in a quest: on a keepsake (scripts/build_errands.py) and in
// what somebody says at a counter (NPC_STAFF, talk with a quest).
//
// Missed it: the knock comes again the next night, the garden can be planted any
// time. No reward is worth fighting with.
//
// Sources: as eg_guild_npc.js; BlockEvents.placed / rightClicked as in
// eg_dragonsteel.js.

const HS_KNOCK = '4F00000000000330'
const HS_GARDEN = '4F00000000000331'
const HS_ARMS = 'eg.story.arms_back'    // given by eg_stolen_arms.js when a crate is opened
const HS_NIGHT = { from: 17000, to: 19500, seconds: 60, beats: [2, 14, 26, 38, 50], chest: 4, door: 8, far: 14 }
const HS_PLANTS = ['farmersdelight:wild_cabbages', 'farmersdelight:wild_onions', 'farmersdelight:wild_tomatoes']
const HS_GATE = { near: 5, wide: 8, high: 5, obsidian: 4, nether: 4 }
const HS_MEET = [
  { kind: 'egsf:guild_counter_warehouse', quest: HS_KNOCK, told: 'eg.story.knock_told',
    line: { text: '「你沒有開。……謝謝。原來那天晚上，我也可以不開的。」', face: '' } },
  { kind: 'egsf:guild_counter_kitchen', quest: HS_GARDEN, told: 'eg.story.garden_told',
    line: { text: '「門旁邊那排菜，是你種的吧？間距剛剛好。……他每天去看三次。今天開始，換我去看。」', face: '' } }
]
const hsListening = {}                  // player uuid -> { door, day, seconds, over }

function hsDone(player, id) {
  return npcData(player).isCompleted(npcQuest(id))
}

// By force, as npcUnlock does: nothing in the book can be ticked.
function hsTell(player, id) {
  const quest = npcQuest(id)
  quest.forceProgress(npcData(player), new NPC_CHANGE(NPC_TEAMS.INSTANCE, quest, player.getUuid()).setReset(false).withNotifications())
}

// The first block in a box round the player that fits: [x, y, z] or null.
function hsLook(level, x, y, z, wide, high, fits) {
  for (let dy = -high; dy <= high; dy++) {
    for (let dx = -wide; dx <= wide; dx++) {
      for (let dz = -wide; dz <= wide; dz++) {
        if (fits(String(level.getBlock(x + dx, y + dy, z + dz).id))) return [x + dx, y + dy, z + dz]
      }
    }
  }
  return null
}

const hsChest = id => id.endsWith('chest') || id.endsWith('barrel') || id.endsWith('shulker_box')
const hsDoor = id => id.endsWith('_door')

// ---- the knock
function hsMayHear(player) {
  const time = Number(player.level.getDayTime())
  if (String(player.level.dimension) !== 'minecraft:overworld' || time % 24000 < HS_NIGHT.from || time % 24000 > HS_NIGHT.to) return false
  if (!player.stages.has(HS_ARMS)) return false
  const last = hsListening[String(player.getStringUuid())]
  return !(last && last.day === Math.floor(time / 24000)) && !hsDone(player, HS_KNOCK)
}

function hsBegin(player) {
  if (!hsMayHear(player)) return
  const at = [player.getX(), player.getY(), player.getZ()].map(v => Math.floor(v))
  if (!hsLook(player.level, at[0], at[1], at[2], HS_NIGHT.chest, 2, hsChest)) return
  const door = hsLook(player.level, at[0], at[1], at[2], HS_NIGHT.door, 2, hsDoor)
  if (door) hsListening[String(player.getStringUuid())] = { door: door, day: Math.floor(Number(player.level.getDayTime()) / 24000), seconds: 0, over: false }
}

// Three, a pause, three (ER_KNOCKS): the same as in the warehouse.
function hsKnock(player, door) {
  ER_KNOCKS.forEach(ticks => player.getServer().scheduleInTicks(ticks + 1, () => {
    player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} run playsound minecraft:block.wood.hit block @s ${door.join(' ')} 1.6 0.55 0.3`)
  }))
}

function hsListen(player) {
  const now = hsListening[String(player.getStringUuid())]
  if (!now || now.over) return
  if (npcFar(player, now.door[0], now.door[1], now.door[2]) > HS_NIGHT.far * HS_NIGHT.far) {
    now.over = true
    return
  }
  now.seconds++
  if (now.seconds === HS_NIGHT.beats[0] + 4) player.setStatusMessage(Text.gray('有人在敲門。'))
  if (HS_NIGHT.beats.indexOf(now.seconds) >= 0) hsKnock(player, now.door)
  if (now.seconds < HS_NIGHT.seconds) return
  now.over = true
  player.setStatusMessage(Text.gray('敲門聲停了。'))
  hsTell(player, HS_KNOCK)
}

// Whoever opens, it is over for everybody who listens at that door.
function hsOpened(event) {
  const block = event.block
  if (!/_(door|trapdoor|fence_gate)$/.test(String(block.id))) return
  event.level.getPlayers().forEach(player => {
    const now = hsListening[String(player.getStringUuid())]
    if (!now || now.over || now.seconds === 0) return
    if (Math.abs(block.x - now.door[0]) + Math.abs(block.y - now.door[1]) + Math.abs(block.z - now.door[2]) > HS_NIGHT.far) return
    now.over = true
    player.setStatusMessage(Text.gray('外面沒有人。'))
  })
}

BlockEvents.rightClicked(event => { if (String(event.hand) === 'MAIN_HAND') npcGuard('door', () => hsOpened(event)) })

ServerEvents.tick(event => {
  const now = event.server.getTickCount()
  if (now % 20 !== 0) return
  event.server.getPlayerList().getPlayers().forEach(player => npcGuard('knock', () => {
    hsListen(player)
    if (now % 100 === 0) hsBegin(player)
  }))
})

// ---- the garden
function hsCount(level, x, y, z, ids) {
  let count = 0
  hsLook(level, x, y, z, HS_GATE.wide, HS_GATE.high, id => {
    if (ids.indexOf(id) >= 0) count++
    return false
  })
  return count
}

function hsPlanted(event) {
  const player = event.player
  if (!player || hsDone(player, HS_GARDEN)) return
  const at = event.block
  if (!HS_PLANTS.every(plant => hsLook(event.level, at.x, at.y, at.z, HS_GATE.near, 2, id => id === plant))) return
  if (hsCount(event.level, at.x, at.y, at.z, ['minecraft:obsidian', 'minecraft:crying_obsidian']) < HS_GATE.obsidian) return
  if (hsCount(event.level, at.x, at.y, at.z, ['minecraft:netherrack', 'minecraft:magma_block']) < HS_GATE.nether) return
  player.setStatusMessage(Text.gray('風從那扇門吹過來。三種菜，排得整整齊齊。'))
  hsTell(player, HS_GARDEN)
}

HS_PLANTS.forEach(plant => BlockEvents.placed(plant, event => event.server.scheduleInTicks(1, () => npcGuard('garden', () => hsPlanted(event)))))

// ---- what is said about it at the counter, once to everybody
function hsMeet(player, kind) {
  const news = HS_MEET.filter(meet => meet.kind === kind && !player.stages.has(meet.told) && hsDone(player, meet.quest))[0]
  if (!news) return null
  player.stages.add(news.told)
  return news.line
}
