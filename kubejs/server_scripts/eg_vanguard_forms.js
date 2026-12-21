// Expedition Guild: three forms of one Vanguard weapon
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 單線三型態.
// The three forms are our own items
// (startup_scripts/eg_vanguard_forms_model.js) with Chapter 4 numbers; the
// first version borrowed three Simply Swords weapons, whose own right-click
// abilities were in the way of ours. Skills, charge and the bound shield are in
// eg_vanguard_forms_skills.js.
// Sneak + F (startup_scripts/eg_vanguard_forms_key.js) goes to the next form,
// in combat too, with no cooldown of its own. The wheel
// (client_scripts/eg_vanguard_forms_wheel.js) picks any form.
//
// What moves and what does not:
// - The whole NBT moves (durability, enchantments, affixes, gems, EgGear),
//   except the two attribute modifiers the guild writes on the weapon: each
//   form has its own attack damage and speed.
// - The greatsword has no 15% of the old hammer line (Project Maintainer, 2026-12-19): it made up for
//   picking one line for good. All three are 22 panel DPS now.
// - Each form keeps its own ability cooldown, which vanilla does already: they
//   run on while another form is out. Blocking has none and is never locked. Right after an
//   ability the other two are locked for VF_LOCK ticks, so three big ones
//   cannot go off at once. The first version shared one cooldown; the Project
//   Maintainer found it clunky in game (2026-12-19).
// - No switching while a skill winds up. Switching while blocking lowers the
//   shield first.
//
// Sources:
// - Attribute NBT, names and UUIDs: the quest rewards in chapters/4.snbt.
// - ItemCooldowns#getCooldownPercent(item, partialTick) is
//   (end - now - partial) / (end - start), so percent(0) - percent(1) is
//   1 / length (vanilla 1.20.1). addCooldown also tells the client.
// - level.getTime() is KubeJS' name for vanilla getGameTime(), which scripts
//   cannot call (server probe, 2026-12-19).
// - Mojang names work in server scripts; const at the top of a function only:
//   VERIFIED_FORMATS.md.

// 3 seconds between abilities of different forms.
const VF_LOCK = 60
// When the parts click together, in ticks after the switch: the end of the
// docking in scripts/art/build_triform.py (change), where the hands meet too.
const VF_CLICK = 11
// The shield comes off early instead.
const VF_CLICK_BACK = 4
const VF_TAG_PARSER = Java.loadClass('net.minecraft.nbt.TagParser')
const VF_DAMAGE = { name: 'eg_evolution_damage', attribute: 'minecraft:generic.attack_damage', uuid: '-885041709,1683771192,-1533567981,-1556236849' }
const VF_SPEED = { name: 'eg_evolution_speed', attribute: 'minecraft:generic.attack_speed', uuid: '-98353636,1098926181,-1340359474,-1752847197' }

// Defined in startup_scripts/eg_vanguard_forms_model.js: the wheel on the client
// shows the same list.
const VF_SETS = global.EG_FORM_SETS

// The form's item id, also when the weapon is a TaCZ gun right now.
function vfId(stack) {
  return global.EG_FORM_ID(String(stack.getId()), stack.nbt)
}

function vfFind(stack) {
  if (!stack || stack.isEmpty()) return null
  const id = vfId(stack)
  let s = 0
  let f = 0
  for (s = 0; s < VF_SETS.length; s++) {
    for (f = 0; f < VF_SETS[s].length; f++) {
      if (VF_SETS[s][f].id === id) return { set: VF_SETS[s], index: f }
    }
  }
  return null
}

function vfModifier(kind, amount) {
  return `{Amount:${amount}d,AttributeName:"${kind.attribute}",Name:"${kind.name}",Operation:0,Slot:"mainhand",UUID:[I;${kind.uuid}]}`
}

// Damage at the weapon's step; what the player sees is one more. The speed is
// the same at every step.
function vfDamage(form, tag) {
  return form.gun ? form.damage : Number(((form.damage + 1) * global.EG_FORM_SCALE(tag) - 1).toFixed(2))
}

// The old weapon's NBT with the next form's damage and speed.
function vfTagFor(stack, form, time, from) {
  const tag = stack.nbt ? stack.nbt.copy() : VF_TAG_PARSER.parseTag('{}')
  const list = VF_TAG_PARSER.parseTag(`{l:[${vfModifier(VF_DAMAGE, vfDamage(form, tag))},${vfModifier(VF_SPEED, form.speed)}]}`).getList('l', 10)
  const old = tag.getList('AttributeModifiers', 10)
  let i = 0
  let name = ''
  for (i = 0; i < old.size(); i++) {
    name = String(old.getCompound(i).getString('Name'))
    if (name !== VF_DAMAGE.name && name !== VF_SPEED.name) list.add(old.getCompound(i).copy())
  }
  tag.put('AttributeModifiers', list)
  // when it switched, for the change in client_scripts/eg_vanguard_forms_morph.js
  tag.put('EgMorph', VF_TAG_PARSER.parseTag(`{t:${time}L}`).get('t'))
  // the number of the form it came from: each pair has its own change
  tag.put('EgFrom', VF_TAG_PARSER.parseTag(`{b:${from}b}`).get('b'))
  return tag
}

// The item that holds a form's ability cooldown (startup EG_FORM_COOLDOWN_ITEM):
// 碎星's sweep waits on a stand-in, so the guard is never on cooldown.
function vfCooldownItem(id) {
  return Item.of(global.EG_FORM_COOLDOWN_ITEM(id)).getItem()
}

// Ticks left on an item's cooldown, and its full length.
function vfCooldown(player, item) {
  const now = player.getCooldowns().getCooldownPercent(item, 0)
  const step = now - player.getCooldowns().getCooldownPercent(item, 1)
  if (now <= 0 || step <= 0) return { left: 0, length: 0 }
  return { left: Math.round(now / step), length: Math.round(1 / step) }
}

// Per player: the server tick of the last ability, and when the lock put on
// each form ends, to tell that lock from the form's own cooldown.
const vfState = {}

function vfStateOf(player) {
  const key = String(player.getStringUuid())
  if (!vfState[key]) vfState[key] = { cast: -VF_LOCK, locks: {}, busy: 0, charge: 0, chargeEnd: 0, blockAt: 0, hinted: 0 }
  return vfState[key]
}

// Ticks the next form still has to wait because of the last ability.
function vfLockLeft(player, held) {
  const state = vfStateOf(player)
  const now = player.getServer().getTickCount()
  const own = vfCooldown(player, vfCooldownItem(held.getId()))
  const lockEnd = state.locks[String(held.getId())]
  const isLock = lockEnd !== undefined && Math.abs(now + own.left - lockEnd) <= 1
  if (own.left > 0 && !isLock) state.cast = Math.max(state.cast, now + own.left - own.length)
  return state.cast + VF_LOCK - now
}

// Small sparks and a sound in front of the chest. Not end_rod: up close it is a
// big white square (eg_repair_bench_sparkle.js).
function vfClick(player, form, back) {
  const server = player.getServer()
  const at = `execute as ${player.getStringUuid()} at @s`
  server.scheduleInTicks(back ? VF_CLICK_BACK : VF_CLICK, () => {
    server.runCommandSilent(`${at} run playsound ${form.click}`)
    server.runCommandSilent(`${at} anchored eyes run particle minecraft:electric_spark ^ ^-0.2 ^0.9 0.12 0.35 0.12 0.2 14`)
    server.runCommandSilent(`${at} anchored eyes run particle minecraft:dust_color_transition 1 0.85 0.4 0.6 0.25 0.65 1 ^ ^-0.2 ^0.9 0.15 0.4 0.15 0 10`)
  })
}

// Returns true when the key press was used, so the hands are not swapped.
function vfSwitch(player) {
  if (!player || !player.isPlayer()) return false
  const held = player.getMainHandItem()
  const found = vfFind(held)
  // what is bound to the off hand never changes hands
  if (!player.isShiftKeyDown()) return vfIsBound(vfOffhand(player))
  if (!found) return false
  // the next one the weapon carries; a form that is not carried goes to the first
  const list = vfLoadout(held, found.set.length, vgKnown(player))
  if (list.length < 2) return true
  vfChange(player, list[(list.indexOf(found.index) + 1) % list.length])
  return true
}

// Changes the held weapon to form number index of its set.
function vfChange(player, index) {
  const held = player.getMainHandItem()
  const found = vfFind(held)
  if (!found || index === found.index || !found.set[index]) return
  if (vfStateOf(player).busy > player.getServer().getTickCount()) return
  if (player.isUsingItem()) player.stopUsingItem()
  const form = found.set[index]
  const next = Item.of(form.id)
  next.nbt = vfTagFor(held, form, player.level.getTime(), found.index)
  const lock = vfLockLeft(player, held)
  player.setMainHandItem(next)
  vfBindOffhand(player)
  // Its own cooldown is left alone unless the lock is longer, so the grey
  // sweep on the icon does not start over.
  // not for the gun: every TaCZ gun is the same item
  // not the tower: a form on cooldown cannot be raised (vanilla will not use it)
  if (!form.tower && !form.gun && lock > vfCooldown(player, vfCooldownItem(form.id)).left) {
    player.getCooldowns().addCooldown(vfCooldownItem(form.id), lock)
    vfStateOf(player).locks[form.id] = player.getServer().getTickCount() + lock
  }
  vfShowCharge(player, `${form.name}：${form.note}`)
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound minecraft:item.armor.equip_netherite player @a[distance=..12] ~ ~ ~ 0.8 1.2`)
  // the shield comes off the greatsword early, but out of 暮影 it grows to the end
  vfClick(player, form, false)
}

global.EG_FORM_SWITCH = player => {
  try {
    return vfSwitch(player)
  } catch (e) {
    console.error(`[eg_vanguard_forms] ${e}`)
    return false
  }
}

// From the wheel. The client only sends a number: the weapon is read here.
function vfPick(player, index) {
  const held = player.getMainHandItem()
  const found = vfFind(held)
  if (!found || vfLoadout(held, found.set.length, vgKnown(player)).indexOf(index) < 0) return
  if (player.isAlive() && !player.isSpectator()) vfChange(player, index)
}

NetworkEvents.dataReceived('egsf_triform_pick', event => {
  try {
    vfPick(event.player, event.data.getInt('form'))
  } catch (e) {
    console.error(`[eg_vanguard_forms] ${e}`)
  }
})
