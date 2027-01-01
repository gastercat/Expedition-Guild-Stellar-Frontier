// Trial: Nightfall's moves for the tachi 斷潮. Left click is its X, the draw is its Y (the side button there, R here; held down it charges).
// Epic Fight's own R (switch mode) would answer to the draw key as well: nobody needs it here
let teFreed = false
function teFree() {
  const mc = Java.loadClass('net.minecraft.client.Minecraft').getInstance(); if (teFreed || !mc.player) return
  teFreed = true
  const all = mc.options.keyMappings
  for (let i = 0; i < all.length; i++) teBind(all[i])
  Java.loadClass('net.minecraft.client.KeyMapping').resetMapping()
}
ClientEvents.tick(event => { try { teFree() } catch (e) { teFreed = true; console.error('[TACHI] ef ' + e) } })
// Epic Fight's moves are made to be seen from behind: in first person the arm fills the screen. Back to the old view afterwards.
const TE_VIEW = Java.loadClass('net.minecraft.client.CameraType'), TE_MC = Java.loadClass('net.minecraft.client.Minecraft')
let teHeld = false, teTurned = false
function teLook() {
  const mc = TE_MC.getInstance(), held = !!mc.player && global.EG_TACHI_EF(mc.player.getMainHandItem()); if (held === teHeld) return
  teHeld = held
  if (held && mc.options.getCameraType().isFirstPerson()) { teTurned = true; mc.options.setCameraType(TE_VIEW.THIRD_PERSON_BACK) }
  else if (!held && teTurned) { teTurned = false; mc.options.setCameraType(TE_VIEW.FIRST_PERSON) }
}
ClientEvents.tick(event => { try { teLook() } catch (e) { console.error('[TACHI] ef ' + e) } })
function teBind(key) {
  const name = String(key.getName()), types = Java.loadClass('com.mojang.blaze3d.platform.InputConstants$Type')
  if (name === 'key.epicfight.switch_mode') key.setKey(Java.loadClass('com.mojang.blaze3d.platform.InputConstants').UNKNOWN)
  if (name === 'key.invincible.key3' && String(key.saveString()).indexOf('mouse.4') >= 0) key.setKey(types.KEYSYM.getOrCreate(82))
  if (name.indexOf('key.efn.') === 0 || name.indexOf('key.invincible.') === 0) console.info('[TACHI] ' + name + ' = ' + key.saveString())
}
