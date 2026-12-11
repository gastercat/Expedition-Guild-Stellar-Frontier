// Expedition Guild: the forge hands gems back before it takes old guild gear
//
// Project Maintainer 2026-12-11: when the guild forge evolves or swaps guild
// gear (kubejs/data/egsf/functions/forge/*.mcfunction), the old piece is
// removed with /clear and the new one is given. Gems socketed into the old
// piece (eg_guild_gear_sockets.js) would vanish with it, so each forge
// function runs
//   egsf_refund_gems <item predicate>
// right before its /clear of the same predicate. The command takes the gems
// off the first matching stack and puts them back in the player's inventory
// (dropped at the feet when it is full). Socketing a gem at the smithing table
// is free, so the player moves them to the new gear themselves; that also
// keeps working if a later chapter has fewer or more sockets.
//
// "First matching stack" follows /clear: Inventory#clearOrCountMatchingItems
// walks slots 0..getContainerSize() (main, armor, offhand) in order, and the
// argument is the same vanilla item predicate (ArgumentTypeWrappers
// .ITEM_PREDICATE, id plus partial NBT), so both pick the same stack.
//
// Sources: gems live in affix_data.gems as saved ItemStacks (Apotheosis
// 7.4.8 SocketHelper AFFIX_DATA / GEMS, javap); the command pattern is
// eg_gateways.js (egsf_warrant); placeItemBackInInventory is used the same
// way in eg_guild_gear_affix_lock.js. First use of ITEM_PREDICATE: confirm in
// game.

const GR_ITEM_STACK = Java.loadClass('net.minecraft.world.item.ItemStack')

// Hands back the gems of the first stack matching `test`; returns how many.
function grRefundGems(player, test) {
  let inv = player.getInventory()
  let stack = null
  let i = 0
  for (i = 0; i < inv.getContainerSize(); i++) {
    if (!inv.getItem(i).isEmpty() && test.test(inv.getItem(i))) {
      stack = inv.getItem(i)
      break
    }
  }
  if (stack == null) return 0
  let affix = stack.getTagElement('affix_data')
  if (affix == null || !affix.contains('gems')) return 0
  let list = affix.getList('gems', 10)
  let count = 0
  let gem = null
  for (i = 0; i < list.size(); i++) {
    gem = GR_ITEM_STACK.of(list.getCompound(i))
    if (gem.isEmpty()) continue
    inv.placeItemBackInInventory(gem)
    count++
  }
  // The stack is cleared next; removing the list keeps a failed clear from
  // leaving the gems in two places.
  affix.remove('gems')
  if (count > 0) {
    player.tell(Text.gold(`[鍛造部] 舊裝備上的 ${count} 顆寶石先拆下來還你了，拿去鍛造台鑲到新的上面就好，不收錢。`))
  }
  return count
}

ServerEvents.commandRegistry(event => {
  const { commands: Commands, arguments: Arguments } = event
  event.register(Commands.literal('egsf_refund_gems')
    .requires(source => source.hasPermission(2))
    .then(Commands.argument('item', Arguments.ITEM_PREDICATE.create(event))
      .executes(ctx => {
        try {
          return grRefundGems(ctx.source.getPlayerOrException(), Arguments.ITEM_PREDICATE.getResult(ctx, 'item'))
        } catch (e) {
          console.error(`[Expedition Guild] egsf_refund_gems error: ${e}`)
          return 0
        }
      })))
})
