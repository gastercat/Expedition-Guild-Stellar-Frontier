// Expedition Guild: PROBE, three forms of one Vanguard weapon
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 單線三型態. Test branch only, not to
// be merged (Project Maintainer, 2026-12-19). The Chapter 4 set stands in for
// the real one: Sunfire (sword), Hiveheart (hammer), Icewhisper (halberd).
// Sneak + F (startup_scripts/eg_vanguard_forms_key.js) goes to the next form,
// in combat too, with no cooldown of its own.
//
// What moves and what does not:
// - The whole NBT moves (durability, enchantments, affixes, gems, EgGear),
//   except the two attribute modifiers the guild writes on the weapon: each
//   form has its own attack damage and speed.
// - The hammer loses its 15% (Project Maintainer, 2026-12-19): it made up for
//   picking one line for good. All three are 22 panel DPS now.
// - One shared ability cooldown: vanilla keeps cooldowns per item, so the
//   remaining time goes along to the next form. 35 s, 3 s and 30 s.
// - No switching while the ability is being held (Icewhisper's blizzard).
//
// Sources:
// - Attribute NBT, names and UUIDs: the quest rewards in chapters/4.snbt.
// - ItemCooldowns#getCooldownPercent(item, partialTick) is
//   (end - now - partial) / (end - start), so percent(0) - percent(1) is
//   1 / length (vanilla 1.20.1). addCooldown also tells the client.
// - Mojang names work in server scripts; const at the top of a function only:
//   VERIFIED_FORMATS.md.

const VF_TAG_PARSER = Java.loadClass('net.minecraft.nbt.TagParser')
const VF_DAMAGE = { name: 'eg_evolution_damage', attribute: 'minecraft:generic.attack_damage', uuid: '-885041709,1683771192,-1533567981,-1556236849' }
const VF_SPEED = { name: 'eg_evolution_speed', attribute: 'minecraft:generic.attack_speed', uuid: '-98353636,1098926181,-1340359474,-1752847197' }

// In switching order. damage + 1 and speed + 4 are what the player gets.
const VF_SETS = [
  [
    { id: 'simplyswords:sunfire', name: '劍型態', note: '快，專打一個', damage: 12.75, speed: -2.4 },
    { id: 'simplyswords:hiveheart', name: '錘型態', note: '慢，掃一片', damage: 21, speed: -3 },
    { id: 'simplyswords:icewhisper', name: '戟型態', note: '長，保持距離', damage: 15.92, speed: -2.7 }
  ]
]

function vfFind(stack) {
  if (!stack || stack.isEmpty()) return null
  const id = String(stack.getId())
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

// The old weapon's NBT with the next form's damage and speed.
function vfTagFor(stack, form) {
  const tag = stack.nbt ? stack.nbt.copy() : VF_TAG_PARSER.parseTag('{}')
  const list = VF_TAG_PARSER.parseTag(`{l:[${vfModifier(VF_DAMAGE, form.damage)},${vfModifier(VF_SPEED, form.speed)}]}`).getList('l', 10)
  const old = tag.getList('AttributeModifiers', 10)
  let i = 0
  let name = ''
  for (i = 0; i < old.size(); i++) {
    name = String(old.getCompound(i).getString('Name'))
    if (name !== VF_DAMAGE.name && name !== VF_SPEED.name) list.add(old.getCompound(i).copy())
  }
  tag.put('AttributeModifiers', list)
  return tag
}

// Ticks left on an item's cooldown.
function vfCooldownLeft(player, item) {
  const now = player.getCooldowns().getCooldownPercent(item, 0)
  if (now <= 0) return 0
  const step = now - player.getCooldowns().getCooldownPercent(item, 1)
  return step > 0 ? Math.round(now / step) : 1
}

// Returns true when the key press was used, so the hands are not swapped.
function vfSwitch(player) {
  if (!player || !player.isPlayer() || !player.isShiftKeyDown()) return false
  const held = player.getMainHandItem()
  const found = vfFind(held)
  if (!found) return false
  if (player.isUsingItem()) return true
  const form = found.set[(found.index + 1) % found.set.length]
  const next = Item.of(form.id)
  next.nbt = vfTagFor(held, form)
  const wait = Math.max(vfCooldownLeft(player, held.getItem()), vfCooldownLeft(player, next.getItem()))
  player.setMainHandItem(next)
  if (wait > 0) player.getCooldowns().addCooldown(next.getItem(), wait)
  player.setStatusMessage(Text.gold(`[鍛造部] ${form.name}：${form.note}`))
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound minecraft:item.armor.equip_netherite player @a[distance=..12] ~ ~ ~ 0.8 1.2`)
  return true
}

global.EG_FORM_SWITCH = player => {
  try {
    return vfSwitch(player)
  } catch (e) {
    console.error(`[eg_vanguard_forms] ${e}`)
    return false
  }
}
