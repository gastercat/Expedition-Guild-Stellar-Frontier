// Expedition Guild: picking the four forms at the transform bench
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵.
// Players cannot get the weapon yet: its quests come later.
// Right-click the bench with the weapon in hand: the camera goes to
// the bench and the forms float round it as discs (client_scripts/
// eg_transform_bench_scene.js), which tell this script what goes where. Sneaking
// opens the plain screen instead, which needs no camera. There the upper row is
// what it carries, in the order of the wheel; click one to pick that place, then
// click a form in the lower row to put it there. A form that is carried already
// changes places with it, so there are always four different ones. Every click
// counts at once.
//
// The screen is KubeJS' chest screen, but not player.openChestGUI(...): that
// empties the player's whole inventory while it is open and puts it back later
// (ServerPlayerKJS#captureInventory, kubejs-forge-2001.6.5-build.26, javap -c),
// so the weapon would be gone from the hand, and everything from the player if
// the server died. The same menu is built here with the real inventory shown
// below it: with playerSlots, CustomChestMenu ignores clicks on those slots.
// SimpleMenuProvider and ServerPlayer#openMenu are vanilla. First use: confirm
// in game.

const VL_BENCH = 'egsf:transform_bench'
const VL_DATA = Java.loadClass('dev.latvian.mods.kubejs.gui.chest.ChestMenuData')
const VL_MENU = Java.loadClass('dev.latvian.mods.kubejs.gui.chest.CustomChestMenu')
const VL_PROVIDER = Java.loadClass('net.minecraft.world.SimpleMenuProvider')
const VL_PLACES = [1, 3, 5, 7]     // columns of the upper row
const VL_ROWS = 5
const VL_CARRIED = 1               // rows
const VL_MARK = 2
const VL_FORMS = 3

// known: vgKnown(player)
function vfLoadout(stack, count, known) {
  return global.EG_FORM_LOADOUT(stack.nbt ? stack.nbt.getString('EgForms') : '', count, known)
}

function vfWriteLoadout(stack, list) {
  const tag = stack.nbt ? stack.nbt.copy() : VF_TAG_PARSER.parseTag('{}')
  tag.putString('EgForms', list.join(','))
  stack.nbt = tag
}

function vlText(text, colour) {
  return `'${JSON.stringify({ text: text, color: colour, italic: false })}'`
}

function vlIcon(id, name, lore, shines, tier) {
  const stack = Item.of(id)
  stack.nbt = VF_TAG_PARSER.parseTag(`{${tier ? `EgTier:"${tier}",` : ''}${shines ? 'Enchantments:[{}],' : ''}HideFlags:127,display:{Name:${vlText(name, 'gold')},Lore:[${lore.map(line => vlText(line, 'gray')).join(',')}]}}`)
  return stack
}

function vlColumn(count, index) {
  return 4 - Math.floor(count / 2) + index
}

// Draws the whole screen from the weapon in hand.
function vlPaint(gui, player, state) {
  const held = player.getMainHandItem()
  const found = vfFind(held)
  if (!found) return
  const known = vgKnown(player)
  const list = vfLoadout(held, found.set.length, known)
  const tier = held.nbt ? String(held.nbt.getString('EgTier')) : ''
  const pane = vlIcon('minecraft:gray_stained_glass_pane', ' ', [], false, '')
  for (let y = 0; y < VL_ROWS; y++) {
    for (let x = 0; x < 9; x++) gui.getSlot(x, y).setItem(pane)
  }
  list.forEach((number, place) => {
    const form = found.set[number]
    const here = place === state.place
    gui.getSlot(VL_PLACES[place], VL_CARRIED).setItem(vlIcon(form.id, `第 ${place + 1} 格：${form.name}`, [form.note, here ? '正在換這一格' : '點一下，換這一格'], here, tier))
    if (here) gui.getSlot(VL_PLACES[place], VL_MARK).setItem(vlIcon('minecraft:lime_stained_glass_pane', '正在換這一格', ['從下面挑一個型態'], false, ''))
  })
  found.set.forEach((form, number) => {
    const place = list.indexOf(number)
    if (known.indexOf(number) < 0) {
      gui.getSlot(vlColumn(found.set.length, number), VL_FORMS).setItem(vlIcon('minecraft:gray_dye', `${form.name}（還沒學會）`, [form.note, `從這裡學：${form.source}`], false, ''))
      return
    }
    gui.getSlot(vlColumn(found.set.length, number), VL_FORMS).setItem(vlIcon(form.id, form.name, [form.note, place < 0 ? `點一下，裝進第 ${state.place + 1} 格` : place === state.place ? '已經在這一格' : `在第 ${place + 1} 格，點一下對調`], place >= 0, tier))
  })
}

function vlPick(gui, player, state, place) {
  const held = player.getMainHandItem()
  const found = vfFind(held)
  if (!found || place >= vfLoadout(held, found.set.length, vgKnown(player)).length) return
  state.place = place
  vlSound(player, 'minecraft:ui.button.click', 0.5, 1.2)
  vlPaint(gui, player, state)
}

// Puts a form in a place of the weapon in hand. Returns false when the weapon is
// no longer there; a form the player has not learned changes nothing.
function vlSet(player, place, number) {
  const held = player.getMainHandItem()
  const found = vfFind(held)
  if (!found || !found.set[number]) return false
  const known = vgKnown(player)
  if (known.indexOf(number) < 0) return true
  const list = vfLoadout(held, found.set.length, known)
  const at = list.indexOf(number)
  if (at === place || !(place >= 0 && place < list.length)) return true
  if (at >= 0) list[at] = list[place]
  list[place] = number
  vfWriteLoadout(held, list)
  // the form in hand was taken out: hold the new one instead
  if (list.indexOf(found.index) < 0) vfChange(player, number)
  vlSound(player, 'minecraft:block.smithing_table.use', 0.8, 1.2)
  return true
}

function vlPlace(gui, player, state, number) {
  if (!vlSet(player, state.place, number)) return false
  vlPaint(gui, player, state)
  return true
}

function vlSound(player, sound, volume, pitch) {
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound ${sound} player @s ~ ~ ~ ${volume} ${pitch}`)
}

function vlGuard(label, action) {
  try {
    action()
  } catch (e) {
    console.error(`[eg_vanguard_forms_bench] ${label}: ${e}`)
  }
}

function vlBuild(player) {
  const gui = new VL_DATA(player, Text.of('變形配置台'), VL_ROWS)
  const state = { place: 0 }
  const count = vfFind(player.getMainHandItem()).set.length
  gui.playerSlots = true
  gui.capturedInventory = player.getInventory()
  for (let place = 0; place < Math.min(VL_PLACES.length, count); place++) vlPlaceButton(gui, player, state, place)
  for (let number = 0; number < count; number++) vlFormButton(gui, player, state, number, count)
  vlPaint(gui, player, state)
  return gui
}

function vlPlaceButton(gui, player, state, place) {
  gui.getSlot(VL_PLACES[place], VL_CARRIED).setLeftClicked(click => vlGuard('pick', () => vlPick(gui, player, state, place)))
}

function vlFormButton(gui, player, state, number, count) {
  gui.getSlot(vlColumn(count, number), VL_FORMS).setLeftClicked(click => vlGuard('place', () => {
    if (!vlPlace(gui, player, state, number)) player.closeContainer()
  }))
}

function vlOpen(player) {
  const gui = vlBuild(player)
  player.openMenu(new VL_PROVIDER((id, inventory, who) => new VL_MENU(id, gui), gui.title))
}

// ---- the discs
// player uuid -> the bench they opened. What the client asks for counts only
// near that bench, while it stands.
const vlAt = {}
const VL_REACH = 5

function vlScene(player, block) {
  const x = player.getX() - block.x - 0.5
  const z = player.getZ() - block.z - 0.5
  const dx = Math.abs(x) > Math.abs(z) ? (x > 0 ? 1 : -1) : 0
  const dz = dx === 0 ? (z > 0 ? 1 : -1) : 0
  vlAt[String(player.getStringUuid())] = { x: block.x, y: block.y, z: block.z, dimension: String(player.level.dimension) }
  player.sendData('egsf_forms_scene', { x: block.x, y: block.y, z: block.z, dx: dx, dz: dz })
  vlSound(player, 'minecraft:block.beacon.ambient', 0.8, 1.6)
}

function vlNearBench(player) {
  const at = vlAt[String(player.getStringUuid())]
  if (!at || at.dimension !== String(player.level.dimension)) return false
  const x = player.getX() - at.x - 0.5
  const y = player.getY() - at.y
  const z = player.getZ() - at.z - 0.5
  return x * x + y * y + z * z <= VL_REACH * VL_REACH && String(player.level.getBlock(at.x, at.y, at.z).id) === VL_BENCH
}

// form -1: only the click of picking a place.
function vlAsked(player, place, number) {
  if (!vlNearBench(player) || !player.isAlive()) return
  if (number < 0) return vlSound(player, 'minecraft:ui.button.click', 0.5, 1.2)
  if (vfStateOf(player).busy > player.getServer().getTickCount()) return
  vlSet(player, place, number)
}

NetworkEvents.dataReceived('egsf_forms_place', event => vlGuard('discs', () => vlAsked(event.player, event.data.getInt('place'), event.data.getInt('form'))))

// Cancelling the click on the block does not stop the weapon's own right
// click, which arrives right after it: see eg_guild_repair.js. The skills ask
// vlAtBench first.
const vlClicks = {}

function vlAtBench(player) {
  const last = vlClicks[String(player.getStringUuid())]
  return last !== undefined && player.getServer().getTickCount() - last <= 1
}

function vlClicked(event) {
  const player = event.player
  const uuid = String(player.getStringUuid())
  const now = player.getServer().getTickCount()
  // a held button clicks every 4 ticks
  const held = vlClicks[uuid] !== undefined && now - vlClicks[uuid] <= 5
  vlClicks[uuid] = now
  if (String(event.hand) !== 'MAIN_HAND' || held) return
  if (!vfFind(player.getMainHandItem())) {
    player.setStatusMessage(Text.gold('[鍛造部] 拿著變形神兵點配置台，就能選要帶哪四個型態。'))
    return
  }
  if (vgKnown(player).length === 0) {
    player.setStatusMessage(Text.red('[鍛造部] 配置台只替前鋒調整變形神兵。'))
    return
  }
  if (vfStateOf(player).busy > player.getServer().getTickCount()) return
  if (player.isShiftKeyDown()) vlOpen(player)
  else vlScene(player, event.block)
}

BlockEvents.rightClicked(VL_BENCH, event => {
  vlGuard('open', () => vlClicked(event))
  event.cancel()
})
