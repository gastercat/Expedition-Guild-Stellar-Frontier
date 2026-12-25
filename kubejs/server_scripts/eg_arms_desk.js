// Expedition Guild: the stolen arms at the counter of the hunting office
//
// The head of the office writes the warrants for the two leaders and trades ten
// vouchers for a piece of the player's own class (Project Maintainer, 2026-12-25;
// both were quests in the book). What the leaders carry is forged by the old
// master, eg_forge_orders.js.
//
// No second set of books: prices and rewards are read from the hidden quests of
// config/ftbquests/quests/chapters/stolen_arms.snbt (scripts/build_stolen_arms.py).
// Those are never done, so the book cannot pay them out and nothing is claimed or
// started over here: the price is taken and the reward handed out, as often as
// somebody pays.
//
// eg_guild_npc.js calls adHead, adRows, adClick, adBack and adPages for the
// counter of the hunting office. talk.pick: 'arms', 'arms:<quest>' (pick a piece).
//
// Sources: as eg_guild_npc.js and eg_class_desk.js. Reward#claim(player, notify):
// ftb-quests-forge-2001.4.22, as in npcIssue.

const AD_COUNTER = 'egsf:guild_counter_hunt'
const AD_ROW = 1700
const AD_LIST = 1710                    // + the place in AD_LISTED
const AD_PICK = 1750                    // + the place in the reward table
const AD_NOTICE = '5B00000000000001'
const AD_LISTED = ['5B00000000010000', '5B00000000020000',
  '5B00000005010000', '5B00000005020000', '5B00000005030000', '5B00000006010000', '5B00000006020000', '5B00000006030000']

// [[item, count]], from the tasks that take something.
function adPrice(quest) {
  return quest.getTasks().toArray().filter(npcIsGoods).map(task => [String(task.getItemStack().getId()), Number(task.getMaxProgress())])
}

function adPaid(player, quest) {
  return adPrice(quest).every(price => ccCount(player, price[0]) >= price[1])
}

function adTake(player, quest) {
  adPrice(quest).forEach(price => ccTake(player, price[0], price[1]))
}

// What it waits for is done, and it is for this class or for everybody.
function adMay(player, data, quest) {
  const job = cdClassOf(quest)
  const now = cdNow(player)
  return (!job || (!!now && now.id === job))
    && quest.streamDependencies().toArray().every(before => String(before.getCodeString()) === CD_HIDER || data.isCompleted(before))
}

// ---- what the window lists
function adPage(talk) {
  return talk.kind === AD_COUNTER && talk.pick.indexOf('arms') === 0
}

// Coming here is reading the notice: it opens with the end of Chapter 5.
function adOpen(talk, data) {
  if (talk.kind !== AD_COUNTER) return false
  const notice = npcQuest(AD_NOTICE)
  return data.isCompleted(notice) || data.canStartTasks(notice)
}

function adHead(talk, data) {
  return adOpen(talk, data) ? [cdRow(AD_ROW, '失竊軍械', 'egsf:arms_crate_ch5', '申請討伐令、換特許券', { errand: 1, tip: '公會的軍械被搶了。申請討伐令把箱子搬回來，湊滿 10 張特許券可以直接挑一件。' })] : []
}

function adRow(player, id, index) {
  const quest = npcQuest(id)
  const icon = npcStepIcon(quest)
  const price = adPrice(quest)[0]
  const short = price[1] - ccCount(player, price[0])
  const what = quest.getRewards().toArray().some(reward => String(reward.getType().getTypeId()) === 'ftbquests:choice') ? '張' : '枚'
  return cdRow(AD_LIST + index, String(quest.getRawTitle()), icon[0], short > 0 ? `還差 ${short} ${what}` : what === '張' ? '點一下挑款式' : '點一下申請', { tag: icon[1], tip: npcTip(quest), pay: [price], have: short > 0 ? 0 : 1 })
}

function adPicks(quest) {
  return cdPicks(npcChoice(quest))
}

function adNow(talk) {
  return talk.pick.indexOf('arms:') === 0 ? npcQuest(talk.pick.slice(5)) : null
}

function adRows(player, talk, data) {
  const quest = adNow(talk)
  if (quest) return adPicks(quest).map((reward, i) => npcPickRow(quest, reward, AD_PICK + i))
  return AD_LISTED.map((id, i) => [id, i]).filter(entry => adMay(player, data, npcQuest(entry[0]))).map(entry => adRow(player, entry[0], entry[1]))
}

// ---- a click
function adClick(player, talk, index) {
  const data = npcData(player)
  if (!adOpen(talk, data)) return null
  if (index >= AD_PICK) return adPicked(player, talk, data, index - AD_PICK)
  if (index === AD_ROW) {
    npcRead(npcQuest(AD_NOTICE), data)
    talk.pick = 'arms'
    return cdSaid('「搬回來一箱是一箱！誰搬的歸誰開，我不搶。……看一眼總可以吧？」')
  }
  const quest = AD_LISTED[index - AD_LIST] ? npcQuest(AD_LISTED[index - AD_LIST]) : null
  if (!quest || talk.pick !== 'arms' || !adMay(player, data, quest)) return null
  if (!adPaid(player, quest)) return cdSaid(npcChoice(quest) ? '「券不夠啊。再打幾場就有了，我陪你數！」' : '「錢不夠。門票我也想免費，軍需官不肯。」')
  if (npcChoice(quest)) {
    talk.pick = 'arms:' + String(quest.getCodeString())
    return cdSaid('「挑一件！選了就收券，不能退的喔。」')
  }
  return adWarrant(player, quest)
}

function adWarrant(player, quest) {
  adTake(player, quest)
  quest.getRewards().toArray().forEach(reward => reward.claim(player, false))
  cdRun(player, 'playsound minecraft:item.book.page_turn player @s ~ ~ ~ 0.8 0.9')
  return cdSaid('「拿去！找塊平地開門。記得活著回來，箱子很重，我一個人搬不動。」')
}

function adPicked(player, talk, data, at) {
  const quest = adNow(talk)
  const picked = quest && adMay(player, data, quest) ? adPicks(quest)[at] : null
  if (!picked) return null
  if (!adPaid(player, quest)) return cdSaid('「券不夠啊。再打幾場就有了，我陪你數！」')
  adTake(player, quest)
  picked.claim(player, false)
  cdRun(player, 'playsound minecraft:entity.item.pickup player @s ~ ~ ~ 0.7 0.9')
  talk.pick = 'arms'
  return cdSaid('「好眼光！換我也挑那件。」')
}

function adBack(talk) {
  if (!adPage(talk)) return false
  talk.pick = talk.pick === 'arms' ? '' : 'arms'
  return true
}
