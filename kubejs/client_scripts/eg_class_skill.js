// Expedition Guild: the class skills without an item in hand
//
// Project Maintainer, 2026-12-28: in a fight nobody puts the weapon away for a horn
// or a spyglass. The Vanguard's war cry is a key now
// (server_scripts/eg_vanguard_war_cry.js); the Gunner's mark comes from aiming
// (eg_gunner_weak_point.js) and needs none. The Arcanist's is a spell in the wheel.
//
// Beside the hotbar is a small picture of the horn or the scope, with the grey of
// its cooldown: the skills still wait on those items, so the client knows it.
//
// Sources: KeyMapping#consumeClick, GuiGraphics#renderItemDecorations (draws the
// cooldown of the player's own item) are vanilla 1.20.1. vwText and VW_*:
// eg_vanguard_forms_wheel.js; client scripts share one scope.

const CK_SKILLS = [
  { stage: 'eg.class.vanguard', icon: 'minecraft:goat_horn', key: true },
  { stage: 'eg.class.gunner', icon: 'minecraft:spyglass', key: false }
]
const CK_AT = [97, 19]               // from the middle of the lower edge: to the right, up
const ckStacks = {}
let ckNow = null                     // of CK_SKILLS, for this player
let ckClock = 0
let ckOff = false

function ckTry(run) {
  if (ckOff) return
  try {
    run()
  } catch (e) {
    ckOff = true
    console.error('[eg_class_skill] off: ' + e)
  }
}

function ckTick(player) {
  if (ckClock++ % 20 === 0) ckNow = CK_SKILLS.filter(skill => player.stages.has(skill.stage))[0] || null
  const key = global.EG_CLASS_SKILL_KEY
  let pressed = false
  while (key && key.consumeClick()) pressed = true
  if (pressed && ckNow && ckNow.key && !VW_MINECRAFT.getInstance().screen && player.isAlive() && !player.isSpectator()) player.sendData('egsf_war_cry', {})
}

function ckDraw(graphics) {
  const mc = VW_MINECRAFT.getInstance()
  if (!ckNow || !mc.player || mc.player.isSpectator() || global.EG_BENCH_BUSY) return
  const x = Math.floor(mc.getWindow().getGuiScaledWidth() / 2) + CK_AT[0]
  const y = mc.getWindow().getGuiScaledHeight() - CK_AT[1]
  const icon = ckNow.icon
  if (!ckStacks[icon]) ckStacks[icon] = Item.of(icon)
  graphics.renderItem(ckStacks[icon], x, y)
  graphics.renderItemDecorations(mc.font, ckStacks[icon], x, y)
  if (!ckNow.key) return
  const pose = graphics.pose()
  pose.pushPose()
  pose.translate(x + 15, y + 10, 300)
  pose.scale(0.75, 0.75, 1)
  vwText(graphics, mc, String(global.EG_CLASS_SKILL_KEY.getTranslatedKeyMessage().getString()), 0, 0, 0xFFD166)
  pose.popPose()
}

global.EG_CLASS_SKILL_DRAW = graphics => ckTry(() => ckDraw(graphics))
ClientEvents.tick(event => { if (event.player) ckTry(() => ckTick(event.player)) })
