// Expedition Guild: the transform wheel
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵.
// Hold the key (startup_scripts/eg_vanguard_forms_wheel.js) with the
// weapon in hand, point at a form, let go. Letting go in the middle changes
// nothing. Sneak + F still goes to the next form.
//
// It works like the spell wheel of Iron's Spells: no screen, only a picture
// over the game with the mouse set free, so the player keeps moving. The server
// gets the number of the form and checks everything itself (vfPick in
// server_scripts/eg_vanguard_forms.js).
//
// The ring has one part for each form the weapon carries (EgForms, chosen at the
// transform bench), in that order. There is one picture per number of parts,
// by scripts/art/build_triform_wheel.py.
//
// Sources: vanilla 1.20.1 mappings: MouseHandler releaseMouse / grabMouse /
// xpos / ypos, Window, KeyMapping#isDown, GuiGraphics blit (9 arguments),
// renderItem. SpellWheelOverlay.instance / active
// (irons_spellbooks 3.16.4, javap). The wheel opened in game on 2026-12-19,
// but the first text stopped the drawing:
//
// Text: drawCenteredString and Font#width take a String, a Component or a
// FormattedCharSequence, and KubeJS turns each into the others, so every call is
// "ambiguous". Naming the signature ('name(types)') picks one, but Rhino then
// looks the method up by its obfuscated name and does not find vanilla ones.
// Methods Forge adds keep their name: drawString with float coordinates. It
// returns where the text ends, which gives the width.

const VW_MINECRAFT = Java.loadClass('net.minecraft.client.Minecraft')
const VW_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const VW_RENDER = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem')
const VW_SPELLS = Java.loadClass('io.redspace.ironsspellbooks.gui.overlays.SpellWheelOverlay')
const VW_TEXTURES = { 2: new VW_RL('egsf', 'textures/gui/triform_wheel_2.png'), 3: new VW_RL('egsf', 'textures/gui/triform_wheel_3.png'), 4: new VW_RL('egsf', 'textures/gui/triform_wheel_4.png') }
const VW_SIZE = 160
const VW_ICONS = 54       // from the middle to an icon
const VW_DEAD = 22        // closer than this, nothing is picked
const VW_MAX_CHARGE = 5
const VW_DRAW_STRING = 'drawString(net.minecraft.client.gui.Font,java.lang.String,float,float,int,boolean)'
const VW_TAP = 5          // ticks
const vwState = { held: 0, known: [], widths: {}, charge: 0, chargeEnd: 0, chargeFade: 3000, icons: {} }
global.EG_FORM_WHEEL_OPEN = false

// The weapon in the main hand, or null: the forms it carries, their numbers, the
// form it is now, and that one's place (-1 if it is not carried).
function vwFind(player) {
  const held = player.getMainHandItem()
  if (held.isEmpty()) return null
  const id = global.EG_FORM_ID(String(held.getId()), held.nbt)
  let result = null
  global.EG_FORM_SETS.forEach(set => {
    set.forEach((form, index) => {
      if (form.id === id) result = vwCarried(set, index, held)
    })
  })
  return result
}

function vwCarried(set, index, held) {
  const numbers = global.EG_FORM_LOADOUT(held.nbt ? held.nbt.getString('EgForms') : '', set.length, vwState.known)
  return { set: numbers.map(number => set[number]), numbers: numbers, now: set[index], index: numbers.indexOf(index), held: held }
}

// The part under the mouse, or -1. Parts go clockwise, the first at the top.
function vwPointed(x, y, count) {
  if (x * x + y * y < VW_DEAD * VW_DEAD) return -1
  const degrees = Math.atan2(x, -y) * 57.29578
  return Math.floor(((degrees + 180 / count + 360) % 360) / (360 / count)) % count
}

function vwMouse(mc, count) {
  const window = mc.getWindow()
  const scale = window.getGuiScaledWidth() / window.getScreenWidth()
  return vwPointed((mc.mouseHandler.xpos() - window.getScreenWidth() / 2) * scale, (mc.mouseHandler.ypos() - window.getScreenHeight() / 2) * scale, count)
}

// 碎星's sweep waits on a stand-in item (startup EG_FORM_COOLDOWN_ITEM).
function vwSeconds(player, stack) {
  const cooldowns = player.getCooldowns()
  const item = Item.of(global.EG_FORM_COOLDOWN_ITEM(stack.getId())).getItem()
  const now = cooldowns.getCooldownPercent(item, 0)
  const step = now - cooldowns.getCooldownPercent(item, 1)
  return now <= 0 || step <= 0 ? 0 : Math.ceil(now / step / 20)
}

// Centred on x, with a shadow. The width is measured once, out of view.
function vwText(graphics, mc, text, x, y, colour) {
  if (vwState.widths[text] === undefined) vwState.widths[text] = graphics[VW_DRAW_STRING](mc.font, text, -5000, -5000, colour, false) + 5000
  graphics[VW_DRAW_STRING](mc.font, text, Math.round(x - vwState.widths[text] / 2), Math.round(y), colour, true)
}

// The form's own item in the colours of the weapon in hand.
function vwIcon(form, held) {
  const tier = held.nbt ? String(held.nbt.getString('EgTier')) : ''
  const key = form.id + tier
  if (!vwState.icons[key]) {
    const stack = Item.of(form.id)
    if (tier) stack.getOrCreateTag().putString('EgTier', tier)
    vwState.icons[key] = stack
  }
  return vwState.icons[key]
}

function vwTick(player) {
  const mc = VW_MINECRAFT.getInstance()
  const key = global.EG_FORM_WHEEL_KEY
  const found = key ? vwFind(player) : null
  // one form is nothing to choose from
  const blocked = !found || global.EG_BENCH_BUSY || found.set.length < 2 || !!mc.screen || !player.isAlive()
  // R also reloads the crossbow: a tap does only that
  vwState.held = !blocked && key.isDown() ? vwState.held + 1 : 0
  const down = vwState.held > (found && found.now.gun && !global.EG_FORM_WHEEL_OPEN ? VW_TAP : 0)
  if (down && !global.EG_FORM_WHEEL_OPEN) {
    if (VW_SPELLS.instance.active) VW_SPELLS.instance.active = false
    global.EG_FORM_WHEEL_OPEN = true
    mc.mouseHandler.releaseMouse()
  } else if (!down && global.EG_FORM_WHEEL_OPEN) {
    global.EG_FORM_WHEEL_OPEN = false
    if (!blocked) vwPick(player, found, vwMouse(mc, found.set.length))
    if (!mc.screen) mc.mouseHandler.grabMouse()
  }
}

function vwPick(player, found, index) {
  if (index >= 0 && index !== found.index) player.sendData('egsf_triform_pick', { form: found.numbers[index] })
}

function vwDraw(graphics) {
  const mc = VW_MINECRAFT.getInstance()
  const found = mc.player ? vwFind(mc.player) : null
  if (!found || mc.screen) return
  const count = found.set.length
  const picked = vwMouse(mc, count)
  const x = Math.floor(mc.getWindow().getGuiScaledWidth() / 2)
  const y = Math.floor(mc.getWindow().getGuiScaledHeight() / 2)
  const left = x - VW_SIZE / 2
  const top = y - VW_SIZE / 2
  const wide = VW_SIZE * (count + 1)
  VW_RENDER.enableBlend()
  graphics.blit(VW_TEXTURES[count], left, top, 0, 0, VW_SIZE, VW_SIZE, wide, VW_SIZE)
  if (picked >= 0) graphics.blit(VW_TEXTURES[count], left, top, VW_SIZE * (picked + 1), 0, VW_SIZE, VW_SIZE, wide, VW_SIZE)
  found.set.forEach((form, index) => vwDrawForm(graphics, mc, found, form, index, x, y))
  vwDrawCentre(graphics, mc, found, picked, x, y)
}

function vwDrawForm(graphics, mc, found, form, index, x, y) {
  const angle = index * 6.2831853 / found.set.length
  const iconX = x + Math.sin(angle) * VW_ICONS
  const iconY = y - Math.cos(angle) * VW_ICONS
  const stack = vwIcon(form, found.held)
  const pose = graphics.pose()
  pose.pushPose()
  pose.translate(iconX, iconY - 4, 0)
  pose.scale(1.75, 1.75, 1)
  graphics.renderItem(stack, -8, -8)
  pose.popPose()
  const seconds = vwSeconds(mc.player, stack)
  pose.pushPose()
  pose.translate(0, 0, 300)
  const colour = index === found.index ? 0xFFD166 : 0xFFFFFF
  vwText(graphics, mc, seconds > 0 ? `${form.name} ${seconds}s` : form.name, x + (iconX - x) * (Math.cos(angle) < -0.3 ? 0.75 : 1), iconY + 11, seconds > 0 ? 0xA0A5B1 : colour)
  pose.popPose()
}

// As skChargeAt on the server: after the wait, one is lost per chargeFade.
function vwCharge(now) {
  if (now < vwState.chargeEnd) return vwState.charge
  return Math.max(0, vwState.charge - 1 - Math.floor((now - vwState.chargeEnd) / vwState.chargeFade))
}

function vwDrawCentre(graphics, mc, found, picked, x, y) {
  const charge = vwCharge(Date.now())
  vwText(graphics, mc, '◆'.repeat(charge) + '◇'.repeat(VW_MAX_CHARGE - charge), x, y + 8, 0x5CE1E6)
  const form = picked >= 0 ? found.set[picked] : found.now
  // above the ring: the action bar is right below it
  vwText(graphics, mc, `${form.name}：${form.note}`, x, y - VW_SIZE / 2 - 14, 0xFFFFFF)
}

const vwLogged = {}
function vwGuard(label, action) {
  // a failed draw leaves the pose stack open, so do not try again
  if (label === 'draw' && vwLogged.draw) return
  try {
    action()
  } catch (e) {
    if (vwLogged[label]) return
    vwLogged[label] = true
    console.error(`[eg_vanguard_forms_wheel] ${label}: ${e}`)
  }
}

global.EG_FORM_WHEEL_DRAW = graphics => {
  if (global.EG_FORM_WHEEL_OPEN) vwGuard('draw', () => vwDraw(graphics))
}

ClientEvents.tick(event => {
  if (event.player) vwGuard('tick', () => vwTick(event.player))
})

// The forms this player has learned (server_scripts/eg_vanguard_forms_growth.js).
NetworkEvents.dataReceived('egsf_triform_known', event => vwGuard('known', () => {
  const text = String(event.data.getString('forms'))
  vwState.known = text === '' ? [] : text.split(',').map(part => parseInt(part, 10))
}))

NetworkEvents.dataReceived('egsf_triform_charge', event => vwGuard('charge', () => {
  vwState.charge = event.data.getInt('charge')
  vwState.chargeEnd = Date.now() + event.data.getInt('ticks') * 50
  vwState.chargeFade = event.data.getInt('fade') * 50
}))
