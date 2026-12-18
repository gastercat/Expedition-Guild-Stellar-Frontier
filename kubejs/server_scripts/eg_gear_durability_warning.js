// Expedition Guild: warn before guild-issued gear breaks
//
// Why (Project Maintainer, 2026-12-08): guild gear comes from quests and some
// of it (the evolution weapons, the guild legendaries, the class armor) cannot
// be crafted again, so losing it to a broken durability bar hurts. Locking the
// item at 1 durability was considered and replaced by a warning: the player
// gets told in time and repairs it themselves.
//
// Which items: the guild gear table that eg_weapon_penalty.js shares through
// global.EG_GEAR.items (Ch3-5 Vanguard weapons, staves, Ch2-5 class armor).
// TaCZ guns wear out since TACZ: Durability was added (2026-12-18) and warn
// too; Iron's staves are not damageable, so isDamageableItem() filters them
// out. Both are repaired at the guild repair bench (eg_guild_repair.js).
//
// How: once a second, every player's main hand, off hand and four armor slots
// are checked. A slot warns at DW_THRESHOLD durability left (at least
// DW_MIN_LEFT points, so low-durability armor warns early enough), then again
// every DW_REPEAT_TICKS while it stays low: the action bar is easy to miss in
// a fight. Warning state is kept per player and slot in memory, so a
// restart only means the next warning may come once more.
//
// Sources:
// - PlayerEvents.tick, event.player: eg_gunner_weak_point.js.
// - ItemStack#isDamageableItem / getMaxDamage / getDamageValue,
//   Player#getMainHandItem / getOffhandItem, Inventory#armor (index 0 feet ..
//   3 head): Mojang names, remapped in server scripts (1.20.1).
// - ItemStackKJS getId, PlayerKJS setStatusMessage, getStringUuid:
//   eg_weapon_penalty.js, eg_gunner_weak_point.js.
// First use of the durability methods in this repo: confirm in game.

const DW_CHECK_TICKS = 20
const DW_THRESHOLD = 0.1          // warn at 10% durability left ...
const DW_MIN_LEFT = 20            // ... or 20 points, whichever is more
const DW_REPEAT_TICKS = 30 * 20   // repeat every 30 s while still low
const DW_ARMOR_NAMES = ['靴子', '護腿', '胸甲', '頭盔']

// "<uuid>:<slot>" -> game tick of the last warning, or undefined.
const dwLastWarned = {}

function dwIsGuildGear(stack) {
  if (stack.isEmpty() || !stack.isDamageableItem()) return false
  if (String(stack.getId()) === 'tacz:modern_kinetic_gun') return true
  const gear = global.EG_GEAR
  return !!(gear && gear.items && gear.items[String(stack.getId())])
}

// Decide whether to warn now.
// left: durability left (max - damage), max: full durability,
// lastTick: player.age at the last warning for this slot (undefined if the
// slot never warned, or held something else since), now: current player.age.
// Called once a second per slot holding guild gear.
// Return true to warn.
function dwShouldWarn(left, max, lastTick, now) {
  if (left > Math.max(max * DW_THRESHOLD, DW_MIN_LEFT)) return false
  // player.age restarts after death, relog or a dimension change.
  if (lastTick === undefined || lastTick > now) return true
  return now - lastTick >= DW_REPEAT_TICKS
}

// The item name stays a component, so each client shows it in its own
// language (getString() would resolve it on the server, in English).
function dwMessage(label, stack, left, max) {
  return Text.red(`公會裝備快壞了：${label}「`)
    .append(stack.getHoverName())
    .append(Text.red(`」耐久剩 ${left}/${max}，帶修補包去公會維修台修一下`))
}

function dwCheckSlot(player, slotKey, label, stack, now) {
  const key = `${player.getStringUuid()}:${slotKey}`
  if (!dwIsGuildGear(stack)) {
    delete dwLastWarned[key]
    return
  }
  const max = stack.getMaxDamage()
  const left = max - stack.getDamageValue()
  if (!dwShouldWarn(left, max, dwLastWarned[key], now)) return
  dwLastWarned[key] = now
  player.setStatusMessage(dwMessage(label, stack, left, max))
}

function dwTick(player) {
  if (player.age % DW_CHECK_TICKS !== 0) return
  const now = player.age
  dwCheckSlot(player, 'mainhand', '主手', player.getMainHandItem(), now)
  dwCheckSlot(player, 'offhand', '副手', player.getOffhandItem(), now)
  const armor = player.getInventory().armor
  for (let i = 0; i < 4; i++) {
    dwCheckSlot(player, `armor${i}`, DW_ARMOR_NAMES[i], armor.get(i), now)
  }
}

PlayerEvents.tick(event => {
  try {
    dwTick(event.player)
  } catch (e) {
    console.error(`[Expedition Guild] Gear durability warning error: ${e}`)
  }
})
