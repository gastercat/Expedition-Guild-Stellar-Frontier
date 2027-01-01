// Expedition Guild: draws the guild's people
//
// startup_scripts/eg_guild_figures.js calls this for every living thing about to
// be drawn. True means it was one of ours and is drawn already. A figure is a
// few item models (egsf:npc_part), each turned round its own joint: the head
// follows the villager's head and looks at whoever is close, the long hair half
// as far, the arms rest and breathe, the eyes blink.
//
// Which villager is whom: its name, and no AI, so a player's villager with the
// same name stays a villager.
//
// Joints are in model units from the feet, before DOWN in scripts/art/
// npc_figure.py moves everything down by 4.
//
// Sources: ItemRenderer#renderStatic, PoseStack#mulPose, Axis#rotationDegrees:
// Minecraft 1.20.1. First use of all three here: confirm in game.

const FD_AXIS = Java.loadClass('com.mojang.math.Axis')
const FD_CONTEXT = Java.loadClass('net.minecraft.world.item.ItemDisplayContext')
const FD_OVERLAY = Java.loadClass('net.minecraft.client.renderer.texture.OverlayTexture')
const FD_SCALE = 0.9375                 // as players are drawn
const FD_NEAR = 64                      // squared blocks: looks up or down at somebody this close
const FD_BLINK = [4300, 140]            // every, for so long, in milliseconds
// Joints: neck, right shoulder. right, left: how the arms rest, forward and
// inward. hair: has long hair of its own part. top: what stands on the head is a
// part of its own too, and its model lies this much lower than the others.
const FD_FIGURES = {
  '澪': { id: 'rei', neck: [8, 24, 8], shoulders: [3.2, 23, 8], right: [-40, 16], left: [-40, 16], hair: true },
  '晴楓': { id: 'engineer', neck: [8, 24, 8], shoulders: [3.2, 23, 8], right: [-42, 0], left: [-40, 16] },
  '深雪': { id: 'cook', neck: [8, 24, 8], shoulders: [3.2, 23, 8], right: [-42, 0], left: [-45, 14], hair: true },   // 45: the bowl is level
  '鐵山': { id: 'smith', neck: [8, 24, 8], shoulders: [3, 23, 8], right: [-46, 0], left: [-40, 12] },
  '眠雲': { id: 'keeper', neck: [8, 24, 8], shoulders: [3.2, 23, 8], right: [-45, 0], left: [-40, 14], hair: true },   // 45: the lantern stands upright
  '燈花': { id: 'dean', neck: [8, 24, 8], shoulders: [3.2, 23, 8], right: [-45, 6], left: [-40, 16], hair: true },   // 45: the quill stands upright
  '朔夜': { id: 'hunt', neck: [8, 24, 8], shoulders: [3.2, 23, 8], right: [-40, 14], left: [-40, 14], hair: true },
  '紫晶': { id: 'appraiser', neck: [8, 24, 8], shoulders: [3.2, 23, 8], right: [-45, 10], left: [-40, 16], hair: true },   // 45: the crystal stands straight
  '常磐': { id: 'gunsmith', neck: [8, 24, 8], shoulders: [3.2, 23, 8], right: [-45, 4], left: [-45, 12] },
  '千鑰': { id: 'quartermaster', neck: [8, 24, 8], shoulders: [3.2, 23, 8], right: [-40, 14], left: [-45, 14], top: 8 },   // 45: the ledger is level
  '遠歌': { id: 'guide', neck: [8, 24, 8], shoulders: [3.2, 23, 8], right: [-45, 8], left: [-40, 14] },
  '星音': { id: 'listener', neck: [8, 24, 8], shoulders: [3.2, 23, 8], right: [-45, 0], left: [-45, 14], hair: true }   // 45: punch and tape are level
}
const fdStacks = {}
let fdBroken = false
global.EG_FIGURE_FACE = {}              // name -> the face for the line being said ('pale', 'puff', <id>_head_<face>), or ''

function fdStack(part) {
  if (!fdStacks[part]) {
    fdStacks[part] = Item.of('egsf:npc_part')
    fdStacks[part].getOrCreateTag().putInt('CustomModelData', global.EG_FIGURE_PARTS.indexOf(part) + 1)
  }
  return fdStacks[part]
}

function fdFigureOf(entity) {
  // getType(), not type: since January 2027 that gives entity.minecraft.villager
  if (String(entity.getType()) !== 'minecraft:villager' || !entity.isNoAi() || !entity.hasCustomName()) return null
  return FD_FIGURES[String(entity.getCustomName().getString())] || null
}

// One part, turned round a joint: turns are [axis, degrees], the first one last.
function fdPart(at, part, joint, turns, lift) {
  const pose = at.pose
  pose.pushPose()
  pose.translate((joint[0] - 8) / 16, joint[1] / 16, (joint[2] - 8) / 16)
  turns.forEach(turn => pose.mulPose(FD_AXIS[turn[0]].rotationDegrees(turn[1])))
  // the item is drawn with the middle of its block at the origin
  pose.translate(-(joint[0] - 8) / 16, (12 - joint[1] + (lift || 0)) / 16, -(joint[2] - 8) / 16)
  at.items.renderStatic(fdStack(part), FD_CONTEXT.NONE, at.light, FD_OVERLAY.NO_OVERLAY, pose, at.buffers, at.level, 0)
  pose.popPose()
}

function fdTurned(from, to, k) {
  return from + (((to - from) % 360 + 540) % 360 - 180) * k
}

// How far the head is turned from the body, and up or down.
function fdLook(entity, player, body, partial) {
  const yaw = fdTurned(entity.yHeadRotO, entity.yHeadRot, partial)
  const side = Math.max(-50, Math.min(50, ((yaw - body) % 360 + 540) % 360 - 180))
  if (!player) return [side, 0]
  const x = player.getX() - entity.getX()
  const z = player.getZ() - entity.getZ()
  const away = x * x + z * z
  if (away > FD_NEAR) return [side, 0]
  const pitch = -Math.atan2(player.getEyeY() - entity.getY() - 1.62, Math.sqrt(away)) * 57.29578
  return [side, Math.max(-20, Math.min(25, pitch))]
}

function fdFace(figure, name, now) {
  if (now % FD_BLINK[0] < FD_BLINK[1]) return figure.id + '_head_blink'
  const face = global.EG_FIGURE_FACE[name]
  return figure.id + (face ? '_head_' + face : '_head')
}

function fdDraw(event) {
  const entity = event.getEntity()
  const figure = fdFigureOf(entity)
  if (!figure) return false
  const mc = VW_MINECRAFT.getInstance()
  const partial = event.getPartialTick()
  const now = Date.now()
  const breath = Math.sin(now / 1100)
  const body = entity.getYaw()          // not yBodyRot: that one follows the head, and the hands would leave the counter
  const look = fdLook(entity, mc.player, body, partial)
  const at = { pose: event.getPoseStack(), buffers: event.getMultiBufferSource(), light: event.getPackedLight(), level: entity.level, items: mc.getItemRenderer() }
  const left = [16 - figure.shoulders[0], figure.shoulders[1], figure.shoulders[2]]
  at.pose.pushPose()
  at.pose.mulPose(FD_AXIS.YP.rotationDegrees(-body))
  at.pose.scale(FD_SCALE, FD_SCALE, FD_SCALE)
  fdPart(at, figure.id + '_body', figure.neck, [])
  if (figure.hair) fdPart(at, figure.id + '_hair', figure.neck, [['YP', -look[0] * 0.35], ['XP', breath * 0.5]])
  const nod = [['YP', -look[0]], ['XP', look[1] + breath * 0.4]]
  fdPart(at, fdFace(figure, String(entity.getCustomName().getString()), now), figure.neck, nod)
  if (figure.top) fdPart(at, figure.id + '_top', figure.neck, nod, figure.top)
  fdPart(at, figure.id + '_arm_right', figure.shoulders, [['YP', figure.right[1]], ['XP', figure.right[0] + breath * 0.8]])
  fdPart(at, figure.id + '_arm_left', left, [['YP', -figure.left[1]], ['XP', figure.left[0] + breath * 0.8]])
  at.pose.popPose()
  return true
}

global.EG_FIGURE_DRAW = event => {
  if (fdBroken) return false
  try {
    return fdDraw(event)
  } catch (e) {
    fdBroken = true                     // the villager is drawn again
    console.error('[eg_guild_figures] ' + e)
    return false
  }
}

JEIEvents.hideItems(event => event.hide('egsf:npc_part'))
