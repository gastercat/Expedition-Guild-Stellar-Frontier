// Expedition Guild: what the player sees of the astral tachi (startup_scripts/eg_astral_tachi.js)
//
// - Epic Fight's moves are made to be seen from behind; in first person the arm fills the screen. Taking a tachi up turns
//   the camera back, putting it away returns to first person. The player can still change it in between.
// - 星漢's circles: which blades are in the middle of a move just now.
// Keys are defaults in config/defaultoptions/keybindings.txt: left click is Nightfall's X, R its Y (held: charged).
//
// Sources: EpicFightCapabilities#getPlayerPatch, EntityState#inaction (epic-fight-20.15.5, javap);
// level.getPlayers(), not players(): see eg_vanguard_forms_pose.js. Seen in game 2027-01-02.
const AT_MC = Java.loadClass('net.minecraft.client.Minecraft')
const AT_VIEW = Java.loadClass('net.minecraft.client.CameraType')
const AT_PATCHES = Java.loadClass('yesman.epicfight.world.capabilities.EpicFightCapabilities')
let atHeld = false, atTurned = false, atSaid = false

function atLook(mc) {
  const held = global.EG_ASTRAL_TIER(mc.player.getMainHandItem()) > 0
  if (held === atHeld) return
  atHeld = held
  if (held && mc.options.getCameraType().isFirstPerson()) { atTurned = true; mc.options.setCameraType(AT_VIEW.THIRD_PERSON_BACK) }
  else if (!held && atTurned) { atTurned = false; mc.options.setCameraType(AT_VIEW.FIRST_PERSON) }
}

function atLit(mc) {
  const lit = []
  mc.level.getPlayers().forEach(player => {
    const stack = player.getMainHandItem()
    if (global.EG_ASTRAL_TIER(stack) !== 4) return
    const patch = AT_PATCHES.getPlayerPatch(player)
    if (patch && patch.isEpicFightMode() && patch.getEntityState().inaction()) lit.push(stack)
  })
  global.EG_ASTRAL_LIT = lit
}

function atTick() {
  const mc = AT_MC.getInstance()
  if (!mc.player || !mc.level) { global.EG_ASTRAL_LIT = []; return }
  atLook(mc)
  atLit(mc)
}

ClientEvents.tick(event => {
  try { atTick() } catch (e) { if (!atSaid) { atSaid = true; console.error('[eg_astral_tachi] ' + e) } }
})

// What a blade knows, and with which key. The names are the guild's own; the rules are in eg_astral_tachi_moves.js.
const AT_MOVES = [
  ['左鍵', '四連斬', 1], ['R', '斷潮（拔刀斬）', 1], ['右鍵', '架刀；剛架起的瞬間擋下是完美格擋', 1],
  ['左鍵接 R', '收尾斬', 2], ['按住 R', '蓄力斬', 3], ['完美格擋後前進 + R', '反擊', 4]
]
ItemEvents.tooltip(event => {
  const blades = ['egsf:wangshu', 'egsf:wangshu_forerunner', 'egsf:yinghuo', 'egsf:xinghan']
  blades.forEach((id, i) => event.add(id, AT_MOVES.filter(move => move[2] <= i + 1).map(move => Text.of({ text: '', italic: false, extra: [{ text: move[0] + '：', color: 'gray' }, { text: move[1], color: move[2] === i + 1 && i > 0 ? 'aqua' : 'white' }] }))))
  // joined at an altar (eg_stellar_rites_list.js): the blade remembers where
  blades.forEach(id => event.addAdvanced(id, (stack, advanced, text) => { if (stack.nbt && String(stack.nbt.getString('EgRite')) === 'moon') text.add(Text.aqua('✦ 在月球上連成')) }))
})
