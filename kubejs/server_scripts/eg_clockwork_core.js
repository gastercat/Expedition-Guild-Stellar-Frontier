// Expedition Guild: mending the clockwork core
//
// Everybody finds one in Ch1 (config/ftbquests/quests/chapters/1.snbt, the public
// chests). The head of engineering mends it at the counter: once after Ch3, once
// after Ch5. How far it is belongs to the player, not to the item, so a lost one
// is handed out again in the state it was in (Project Maintainer, 2026-12-25; the
// story is docs/design/13 §5). Nothing depends on it.
//
// eg_guild_npc.js calls ccRows and ccClick for the engineering counter.
//
// Sources: as eg_guild_npc.js. ItemEvents.rightClicked: kubejs-forge-2001.6.5.

const CC_ROW = 1200                     // the row in the window, after those of eg_guild_errands.js
const CC_FOUND = '31550D7DB56FA83C'
const CC_STAGE = 'eg.core.'             // eg.core.1, eg.core.2
const CC_ITEMS = ['egsf:clockwork_core', 'egsf:clockwork_core_ticking', 'egsf:clockwork_core_glowing']
const CC_STEPS = [
  { after: '3C00000000000001', need: [['minecraft:clock', 1], ['create:andesite_alloy', 4]], tip: '1 個時鐘、4 個安山合金。',
    early: '「星象儀的心臟？難得。……我現在沒有零件配它。等你們從暮色森林回來再說。」',
    ask: '「它還在走？七年沒上油了。帶 1 個時鐘、4 個安山合金來，我幫它接回去。」',
    done: '「聽，齒輪咬上了。……等一下。它剛剛是不是說話了？」' },
  { after: '5D00000000000001', need: [['create:precision_mechanism', 1], ['minecraft:amethyst_shard', 4]], tip: '1 個精密構件、4 個紫水晶碎片。',
    early: '「會走了，但是走不遠。剩下的零件要更細。等龍的事忙完再來。」',
    ask: '「最裡面那一圈是空的。1 個精密構件、4 個紫水晶碎片，我想辦法補上。」',
    done: '「……亮了。我沒有幫它裝燈。」' }
]
const CC_LOST = '「弄丟了？……它比你想的認路，我這裡撿到一顆。拿去，這次收好。」'
const CC_SAYS = [
  ['喀……喀……', '……好冷。', '喀……喀……。停了。'],
  ['喀、喀、喀。', '……有人？', '暖。……喀。'],
  ['喀噠、喀噠。', '好高。……好多光。', '天……空？', '不要……停。']
]
const ccSpoke = {}                      // player uuid -> when it last spoke

function ccStep(player) {
  return player.stages.has(CC_STAGE + 2) ? 2 : player.stages.has(CC_STAGE + 1) ? 1 : 0
}

// The slot it is in, or -1: the inventory and the other hand.
function ccSlot(player) {
  const inventory = player.getInventory()
  for (let i = 0; i < inventory.getContainerSize(); i++) if (CC_ITEMS.indexOf(String(inventory.getItem(i).id)) >= 0) return i
  return -1
}

function ccCount(player, id) {
  const inventory = player.getInventory()
  let count = 0
  for (let i = 0; i < 36; i++) if (String(inventory.getItem(i).id) === id) count += inventory.getItem(i).getCount()
  return count
}

function ccTake(player, id, count) {
  const inventory = player.getInventory()
  let left = count
  for (let i = 0; i < 36 && left > 0; i++) {
    let stack = inventory.getItem(i)
    let take = String(stack.id) === id ? Math.min(left, stack.getCount()) : 0
    if (take > 0) stack.shrink(take)
    left -= take
  }
}

function ccReady(player, data, step) {
  return data.isCompleted(npcQuest(step.after)) && step.need.every(need => ccCount(player, need[0]) >= need[1])
}

function ccRow(player, name, note, tip, ready) {
  return { errand: 1, index: CC_ROW, name: name, icon: CC_ITEMS[ccStep(player)], tag: '', note: note, tip: tip, need: 1, have: ready ? 1 : 0, done: false, wait: 0, pay: [] }
}

function ccRows(player, data) {
  if (player.stages.has('eg.core.home')) return []        // it stays on the moon: eg_orrery.js
  const found = npcQuest(CC_FOUND)
  // not taken out of the quest book yet: then it is not lost either
  if (!data.isCompleted(found) || data.hasUnclaimedRewards(player.getUuid(), found)) return []
  if (ccSlot(player) < 0) return [ccRow(player, '發條核心不見了', '點一下再拿一顆', '', false)]
  const step = CC_STEPS[ccStep(player)]
  if (!step) return []
  const ready = ccReady(player, data, step)
  return [ccRow(player, '發條核心', ready ? '點一下交給部長修' : '點一下給部長看看', data.isCompleted(npcQuest(step.after)) ? step.tip : '', ready)]
}

// What the head of engineering says to it.
function ccClick(player) {
  const data = npcData(player)
  if (ccRows(player, data).length === 0) return null
  const slot = ccSlot(player)
  if (slot < 0) {
    player.give(CC_ITEMS[ccStep(player)])
    return { text: CC_LOST, face: '' }
  }
  const step = CC_STEPS[ccStep(player)]
  if (!data.isCompleted(npcQuest(step.after))) return { text: step.early, face: 'serious' }
  if (!ccReady(player, data, step)) return { text: step.ask, face: '' }
  step.need.forEach(need => ccTake(player, need[0], need[1]))
  player.stages.add(CC_STAGE + (ccStep(player) + 1))
  player.getInventory().setItem(slot, Item.of(CC_ITEMS[ccStep(player)]))
  ccTick(player, ccStep(player))
  return { text: step.done, face: 'serious' }
}

// ---- in the hand: it ticks, and says a little
function ccTick(player, step) {
  const sound = (name, volume, pitch) => player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound ${name} player @s ~ ~ ~ ${volume} ${pitch}`)
  const beat = [14, 9, 6][step]
  for (let i = 0; i < 3; i++) player.getServer().scheduleInTicks(1 + i * beat, () => sound('minecraft:block.comparator.click', 0.35, 1.5 + step * 0.2))
  if (step === 2) player.getServer().scheduleInTicks(3 * beat, () => sound('minecraft:block.amethyst_block.chime', 0.6, 1.1))
}

CC_ITEMS.forEach((id, step) => ItemEvents.rightClicked(id, event => {
  const who = String(event.player.getStringUuid())
  if (String(event.hand) !== 'MAIN_HAND' || Date.now() - (ccSpoke[who] || 0) < 2500) return
  ccSpoke[who] = Date.now()
  const lines = CC_SAYS[step]
  ccTick(event.player, step)
  event.player.setStatusMessage(Text.of({ text: lines[Math.floor(Math.random() * lines.length)], color: 'gray', italic: true }))
}))
