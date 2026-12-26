// Expedition Guild: buying with the quartermaster's coupon
//
// The item: startup_scripts/eg_shop_coupon.js. A shelf in the quartermaster's
// window starts with a row of its own while the player carries a coupon. One
// click takes it out (the prices on the shelf show what is left to pay), another
// puts it back; it is only used up by a purchase, one coupon for one thing.
// Not for the standard issue, whose price its own function takes.
//
// Called from eg_guild_npc.js; server scripts share one scope. The discount is
// added to the quest's task as if it had been paid in (TeamData#addProgress,
// ftb-quests javap), so the rest of the sale is as without a coupon.

const CP_ITEM = 'egsf:shop_coupon'
const CP_ROW = 900         // among the shop's rows, below ER_ROW
const CP_MOST = 5          // the text of the item says so too

function cpCount(player) {
  return player.getInventory().countItem(Item.of(CP_ITEM).getItem())
}

// What the coupon takes off this price: half, rounded down, so something is always left to pay.
function cpOff(player, talk, price) {
  return talk.coupon && cpCount(player) > 0 ? Math.min(CP_MOST, Math.floor(price / 2)) : 0
}

function cpRows(player, talk) {
  const count = cpCount(player)
  if (count === 0) return []
  return [{
    index: CP_ROW, name: talk.coupon ? '折扣券：拿出來了' : '拿出折扣券', icon: CP_ITEM, tag: '',
    note: talk.coupon ? '點一下收回去' : `有 ${count} 張，一張買一件`,
    tip: `下一件半價，最多折 ${CP_MOST} 枚。買了才會收走。`, need: 1, have: talk.coupon ? 1 : 0, done: false, wait: 0, pay: []
  }]
}

// Instead of "click to buy". Whoever is short or has to wait should read that.
function cpNote(player, data, quest, full, off) {
  if (off === 0 || Number(data.getMilliSecondsUntilRepeatable(quest)) > 0) return ''
  if (npcMoney(player, data, quest.getTasks().toArray()[0]) < full - off) return ''
  return `原價 ${full} 枚，折 ${off} 枚`
}

function cpClick(player, talk) {
  if (cpCount(player) === 0) return '「券呢？……沒有券，就照原價。」'
  talk.coupon = !talk.coupon
  return talk.coupon ? '「章是真的。……破例一件，別告訴討伐課長。」' : '「收好。折到就不算了。」'
}

// Right before the rest is paid; npcTooDear has made sure that it can be.
function cpPay(player, talk, quest, data) {
  if (data.isCompleted(quest)) return
  const task = quest.getTasks().toArray()[0]
  const off = cpOff(player, talk, Number(task.getMaxProgress()))
  talk.coupon = false
  if (off === 0) return
  const inventory = player.getInventory()
  for (let i = 0; i < inventory.getContainerSize(); i++) {
    if (String(inventory.getItem(i).id) !== CP_ITEM) continue
    inventory.removeItem(i, 1)
    data.addProgress(task, off)
    return
  }
}
