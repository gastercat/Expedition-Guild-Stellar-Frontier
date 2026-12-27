// Expedition Guild: the teapot at the reception (HTTP 418, "I'm a teapot")
//
// Who comes to Rei with something to drink in the hand is told what the pot on the
// counter is for. Nothing is taken or given. Lines: Project Maintainer, 2026-12-28.
//
// The pack has no coffee; cocoa comes closest. Tea is fine, it is a teapot. A drink
// with a name of its own is a keepsake: Rei's own tea is an apple cider underneath
// (scripts/build_errands.py, 一杯茶).
//
// Called from npcOpen in eg_guild_npc.js. The second line comes after a pause, and
// only if the talk is still open and nothing else was said in it. A window that was
// closed stays closed: the client opens one only when `open` is set (gtReceive in
// client_scripts/eg_guild_talk_scene.js).

const TP_DRINKS = [
  'farmersdelight:hot_cocoa', 'farmersdelight:apple_cider', 'farmersdelight:melon_juice', 'farmersdelight:milk_bottle',
  'minecraft:milk_bucket', 'irons_spellbooks:fire_ale',
  'terramity:carton_of_milk', 'terramity:carton_of_chocolate_milk', 'terramity:carton_of_glowberry_milk',
  'terramity:carton_of_sweetberry_milk', 'terramity:fermented_apple_cider', 'terramity:celestial_brew'
]
const TP_LINES = ['「這是茶壺。」', '「……不能泡咖啡。規定就是規定。」']
const TP_PAUSE = 36          // ticks between the two
const TP_PUFFS = [1, 5, 9, 13, 17, 21, 25, 29, 33]
const TP_SPOUT = [0.3, 0.21, 1.1]     // from the counter's middle: to the lamp's side, towards the guest, up

function tpHolds(player) {
  const stack = player.getMainHandItem()
  return TP_DRINKS.indexOf(String(stack.id)) >= 0 && !(stack.nbt && stack.nbt.contains('display'))
}

function tpRefuse(player, talk) {
  tpSteam(player, talk.key)
  player.getServer().scheduleInTicks(TP_PAUSE, () => npcGuard('teapot', () => {
    if (npcTalkOf(player) === talk && !talk.book && talk.says === 1) npcSay(player, talk, TP_LINES[1], false)
  }))
}

// Small dots for a while: the camera is so close that a puff of smoke hides Rei.
function tpSteam(player, key) {
  const place = npcPlace(player.getServer(), key)
  const front = NPC_SIDES[String(place.level.getBlock(place.x, place.y, place.z).properties.facing)] || NPC_SIDES.north
  const x = place.x + 0.5 + front[0] * TP_SPOUT[1] - front[1] * TP_SPOUT[0]
  const z = place.z + 0.5 + front[1] * TP_SPOUT[1] + front[0] * TP_SPOUT[0]
  const at = `${x.toFixed(2)} ${(place.y + TP_SPOUT[2]).toFixed(2)} ${z.toFixed(2)}`
  const as = `execute as ${player.getStringUuid()} at @s run`
  TP_PUFFS.forEach(ticks => player.getServer().scheduleInTicks(ticks, () => player.getServer().runCommandSilent(`${as} particle minecraft:dust 0.95 0.95 1 0.6 ${at} 0.02 0.07 0.02 0 3 normal @s`)))
  player.getServer().runCommandSilent(`${as} playsound minecraft:block.brewing_stand.brew block @s ${at} 0.6 1.5`)
}
