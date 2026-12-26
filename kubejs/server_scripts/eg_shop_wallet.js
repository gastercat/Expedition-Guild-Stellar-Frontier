// Expedition Guild: the quartermaster takes money from the wallet too
//
// Project Maintainer, 2026-12-26. A Lightman's Currency wallet picks up 星輝幣 by
// itself, so somebody with money may have none in the inventory. The coins in the
// inventory go first, the wallet pays what is missing. Its own handler does that:
// it breaks larger coins and gives change (IWalletHandler#extractMoney, whose
// answer is what it could not take; lightmanscurrency 2.3.0.6, javap).
//
// Called from eg_guild_npc.js; server scripts share one scope. In the shop the
// part from the wallet is added to the quest's task as if it had been paid in, as
// eg_shop_coupon.js does. The standard issue counts coins in the inventory itself
// (data/egsf/functions/quartermaster/pay), so there they move over first.

const SW_COIN = 'egsf:star_coin'
const SW_WALLETS = Java.loadClass('io.github.lightman314.lightmanscurrency.common.capability.wallet.WalletCapability')
const SW_VALUES = Java.loadClass('io.github.lightman314.lightmanscurrency.api.money.value.builtin.CoinValue')

// Of the guild's own chain (config/lightmanscurrency/MasterCoinList.json), one 星輝幣 is worth 1.
function swValue(count) {
  return SW_VALUES['fromNumber(java.lang.String,long)']('main', count)
}

// What the wallet the player wears is worth, in 星輝幣.
function swWorth(player) {
  const wallet = SW_WALLETS.lazyGetWalletHandler(player)
  return wallet ? Number(wallet.getStoredMoney().valueOf(swValue(1).getUniqueName()).getCoreValue()) : 0
}

// All of it or nothing.
function swTake(player, count) {
  if (count <= 0) return true
  const wallet = SW_WALLETS.lazyGetWalletHandler(player)
  if (!wallet || !wallet.extractMoney(swValue(count), true).isEmpty()) return false
  return wallet.extractMoney(swValue(count), false).isEmpty()
}

// What the wallet adds to a price in 星輝幣; other prices are not its business.
function swFor(player, task) {
  return npcIsGoods(task) && String(task.getItemStack().getId()) === SW_COIN ? swWorth(player) : 0
}

// Right before the inventory pays the rest of this task. off: what a coupon will take off.
function swPay(player, data, task, off) {
  const missing = Number(task.getMaxProgress()) - Number(data.getProgress(task)) - off - npcCarried(player, task)
  if (missing <= 0) return true
  if (swFor(player, task) < missing || !swTake(player, missing)) return false
  data.addProgress(task, missing)
  return true
}

function swPutBack(player, count) {
  if (count > 0) SW_WALLETS.lazyGetWalletHandler(player).insertMoney(swValue(count), false)
}

// Puts what is missing for the price into the inventory and says how much that
// was. price: as npcIssuePrice.
function swPocket(player, price) {
  if (!price.length || price[0][0] !== SW_COIN) return 0
  const inventory = player.getInventory()
  const missing = price[0][1] - swCarried(player)
  if (missing <= 0 || swWorth(player) < missing || !swTake(player, missing)) return 0
  const coins = Item.of(SW_COIN, missing)
  inventory.add(coins)
  const left = coins.isEmpty() ? 0 : coins.getCount()      // no room for them
  swPutBack(player, left)
  return missing - left
}

function swCarried(player) {
  return player.getInventory().countItem(Item.of(SW_COIN).getItem())
}

// Nothing was sold after all. Only what really left the inventory goes back into
// the wallet, so no coin is made or lost. `clear` does not take a uuid, and
// `execute` answers with successes, not with the number of coins.
function swUnpocket(player, count) {
  if (count <= 0) return
  const before = swCarried(player)
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} run clear @s ${SW_COIN} ${count}`)
  swPutBack(player, before - swCarried(player))
}
