// Expedition Guild: 失竊軍械 (stolen arms), opening crates and rare fragments
//
// The items and why: kubejs/startup_scripts/eg_stolen_arms.js. The contents:
// data/egsf/loot_tables/stolen_arms, built by scripts/build_stolen_arms.py.
//
// The table is rolled here and not with "loot give", so the player can be told
// what came out, and a rare draw can be told to the whole server like the rare
// engravings (eg_rare_engravings.js).
//
// The event is always cancelled, so vanilla never goes on with the click. When
// the last crate is used up, the gear lands in the hand slot; in creative,
// ServerPlayerGameMode#useItem then sets whatever is in the hand back to the
// count it read after the event, which is 0, and the gear is gone (Project
// Maintainer, 2026-12-14; reproduced on a local server, survival is not
// affected). event.cancel() throws EventExit, so it stays outside the try.
//
// Sources: ItemEvents.rightClicked as in eg_engravings.js. Rolling a table
// with LootParams: .claude/skills/loot-gate/probe_loot.js. The tables have the
// type minecraft:command, whose parameter set is LootContextParamSets.COMMAND
// (needs ORIGIN, may have THIS_ENTITY). placeItemBackInInventory, which drops
// what does not fit: eg_guild_gear_affix_lock.js.

const SA_USES = {
  'egsf:arms_crate_ch5': { table: 'egsf:stolen_arms/crate_ch5', cost: 1 },
  'egsf:arms_crate_ch6': { table: 'egsf:stolen_arms/crate_ch6', cost: 1 },
  'egsf:rare_arms_shard': { table: 'egsf:stolen_arms/rare', cost: 3, rare: true }
}
const SA_LOCATION = Java.loadClass('net.minecraft.resources.ResourceLocation')
const SA_BUILDER = Java.loadClass('net.minecraft.world.level.storage.loot.LootParams$Builder')
const SA_PARAMS = Java.loadClass('net.minecraft.world.level.storage.loot.parameters.LootContextParams')
const SA_SETS = Java.loadClass('net.minecraft.world.level.storage.loot.parameters.LootContextParamSets')

// The items of one roll, the gear first (a gun comes with its ammo after it).
function saRoll(player, table) {
  const params = new SA_BUILDER(player.level)
    .withParameter(SA_PARAMS.ORIGIN, player.position())
    .withParameter(SA_PARAMS.THIS_ENTITY, player)
    .create(SA_SETS.COMMAND)
  const found = []
  player.getServer().getLootData().getLootTable(new SA_LOCATION(table)).getRandomItems(params).forEach(stack => {
    found.push(stack)
  })
  return found
}

function saTellEveryone(player, name) {
  const server = player.getServer()
  server.players.forEach(p => {
    p.tell(Text.gold('[公會快報] ')
      .append(Text.aqua(player.getName().getString()))
      .append(Text.yellow(' 用三枚碎片拼出了稀有軍械 '))
      .append(name)
      .append(Text.yellow('。軍械部表示，這本來就是公會的東西。')))
  })
  server.runCommandSilent('execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.2')
}

// Takes the cost only after something came out of the table.
function saOpen(player, held, use) {
  if (held.getCount() < use.cost) {
    player.tell(Text.gold(`[軍械部] 要 ${use.cost} 枚才拼得起來，你手上只有 ${held.getCount()} 枚。`))
    return
  }
  const found = saRoll(player, use.table)
  if (found.length === 0) {
    player.tell(Text.red('[軍械部] 箱子是空的？這不對勁，先別丟，回報給公會。什麼都沒收。'))
    console.error(`[Expedition Guild] stolen arms: ${use.table} gave nothing`)
    return
  }
  // A component, not a string: the server only knows English names, the client
  // translates it and shows the item on hover. Read before the stack moves
  // into the inventory: moving empties it.
  const name = found[0].getDisplayName()
  held.shrink(use.cost)
  player.stages.add(HS_ARMS)      // eg_hidden_stories.js
  const inventory = player.getInventory()
  let dropped = false
  found.forEach(stack => {
    if (inventory.getFreeSlot() < 0 && inventory.getSlotWithRemainingSpace(stack) < 0) dropped = true
    inventory.placeItemBackInInventory(stack)
  })
  if (dropped) player.tell(Text.red('[軍械部] 你的背包滿了，放不下的掉在腳邊，記得撿。'))
  if (use.rare) {
    saTellEveryone(player, name)
    return
  }
  player.tell(Text.gold('[軍械部] 封條撕開，裡面是 ').append(name).append(Text.gold('。')))
  player.getServer().runCommandSilent(`execute as ${player.getName().getString()} at @s run playsound minecraft:block.chest.open player @s ~ ~ ~ 0.8 1`)
}

Object.keys(SA_USES).forEach(id => {
  ItemEvents.rightClicked(id, event => {
    try {
      saOpen(event.player, event.getItem(), SA_USES[id])
    } catch (e) {
      console.error(`[Expedition Guild] stolen arms: opening ${id} failed: ${e}`)
    }
    event.cancel()
  })
})
