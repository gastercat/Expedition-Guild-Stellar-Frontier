// Expedition Guild: Glint & Glamour on 霆鳴 and 天罰
//
// Glint & Glamour hangs on the way vanilla draws items; TaCZ draws its guns by
// itself and never asks for a glint, so the customglint tag does nothing there. Here
// the model is drawn once more with Glint & Glamour's own render type:
// - scripts/art/build_thunder_guns.py puts an empty bone egsf_glint into both guns
// - TaCZ asks a bone for something to draw with it (setFunctionalRenderer). We never
//   hand anything back, but leave a job for after the gun (delegateRender)
// - that job walks to each bone in TG_BONES and draws its boxes again. The picture is
//   laid on by place, not by the gun's own sheet (SheetedDecalTextureGenerator, as
//   vanilla does on compasses): on the sheet every facet lies somewhere else and the
//   pattern would fall to pieces
// - it is worked out once and kept on the graphics card (VertexBuffer). Done anew in
//   every frame it cost 11 ms: 181 frames a second became 59
// It needs no tag, so guns that were made earlier shine too.
//
// Sources: tacz-forge-1.20.1-1.2.0-hotfix (javap): TimelessAPI.getGunDisplay,
// GunDisplayInstance#getGunModel, getLodModel, BedrockAnimatedModel#getNode,
// setFunctionalRenderer, delegateRender, BedrockPart#translateAndRotateAndScale,
// compile, getParent. glint-and-glamour-api 1.9.0 (javap): CustomGlint.fromTag,
// CustomGlintRenderer.forEntityGlint, computeAnimatedColor, fillPremul. VertexBuffer,
// BufferBuilder, RenderSystem (Minecraft 1.20.1, javap).
// First use: confirm in game after an update of either mod.

const TG_API = Java.loadClass('com.tacz.guns.api.TimelessAPI')
const TG_GLINT = Java.loadClass('net.tunamods.customglint.common.CustomGlint')
const TG_DRAW = Java.loadClass('net.tunamods.customglint.common.client.CustomGlintRenderer')
const TG_DECAL = Java.loadClass('com.mojang.blaze3d.vertex.SheetedDecalTextureGenerator')
const TG_POSE = Java.loadClass('com.mojang.blaze3d.vertex.PoseStack')
const TG_BUILDER = Java.loadClass('com.mojang.blaze3d.vertex.BufferBuilder')
const TG_BUFFER = Java.loadClass('com.mojang.blaze3d.vertex.VertexBuffer')
const TG_USAGE = Java.loadClass('com.mojang.blaze3d.vertex.VertexBuffer$Usage')
const TG_MODE = Java.loadClass('com.mojang.blaze3d.vertex.VertexFormat$Mode')
const TG_FORMAT = Java.loadClass('com.mojang.blaze3d.vertex.DefaultVertexFormat')
const TG_SYSTEM = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem')
const TG_MATRIX = Java.loadClass('org.joml.Matrix4f')
const TG_MARK = 'egsf_glint'
const TG_GUNS = ['egsf:thunder_assault', 'egsf:thunder_marksman']
const TG_BONES = ['scar', 'hk416d', 'stock_default', 'muzzle_default', 'mag_standard', 'mag_extended_1', 'mag_extended_2', 'mag_extended_3']
// Same patterns as on 雷弦 (forge/ch6_thunder_bow). 
const TG_LAYERS = "{glowing:1b,layers:[{design:\"customglint:textures/glint/lightning.png\",colors:[I;-8768016,-3568641],speed:0.6f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:\"customglint:textures/glint/sparkle.png\",colors:[I;-852993],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b}]}"
const TG_SIZE = 5                   // the larger, the finer the pattern

let tgData = null
let tgOff = false
const tgDone = {}                   // gun -> { model, bones }; a reload of the packs makes new models

function tgTry(run) {
  if (tgOff) return
  try {
    run()
  } catch (e) {
    tgOff = true
    console.error('[eg_thunder_glint] off: ' + e)
  }
}

function tgPath(node) {
  const path = []
  let part = node
  while (part) {
    path.unshift(part)
    part = part.getParent()
  }
  return path
}

// The boxes of one bone, with the place of the pattern, once and for all on the
// graphics card.
function tgBaked(part) {
  const still = new TG_POSE().last()
  const builder = new TG_BUILDER(4096)
  builder.begin(TG_MODE.QUADS, TG_FORMAT.POSITION_TEX)
  part.compile(still, new TG_DECAL(builder, still.pose(), still.normal(), TG_SIZE), 15728880, 655360, 1, 1, 1, 1)
  const baked = new TG_BUFFER(TG_USAGE.STATIC)
  baked.bind()
  baked.upload(builder.end())
  TG_BUFFER.unbind()
  return baked
}

function tgBone(pose, bone, projection) {
  if (bone.path.some(part => !part.visible)) return
  if (!bone.baked) bone.baked = tgBaked(bone.path[bone.path.length - 1])
  pose.pushPose()
  bone.path.forEach(part => part.translateAndRotateAndScale(pose))
  bone.baked.bind()
  bone.baked.drawWithShader(new TG_MATRIX(TG_SYSTEM.getModelViewMatrix()).mul(pose.last().pose()), projection, TG_SYSTEM.getShader())
  pose.popPose()
}

// A little nearer to the eye than the gun: the card works its places out in another
// way than the gun's, and they would not lie in exactly the same depth.
function tgShine(pose, bones) {
  const colour = TG_DRAW.COLOR_BUF.get()
  const projection = TG_SYSTEM.getProjectionMatrix()
  for (let i = 0; i < 2; i++) {
    TG_DRAW.fillPremul(colour, TG_DRAW.computeAnimatedColor(tgData, i))
    let type = TG_DRAW.forEntityGlint(tgData, i, colour, 0)
    if (!type) continue
    type.setupRenderState()
    TG_SYSTEM.depthFunc(515)
    TG_SYSTEM.enablePolygonOffset()
    TG_SYSTEM.polygonOffset(-1, -4)
    bones.forEach(bone => tgBone(pose, bone, projection))
    TG_BUFFER.unbind()
    TG_SYSTEM.polygonOffset(0, 0)
    TG_SYSTEM.disablePolygonOffset()
    type.clearRenderState()
  }
}

function tgHang(key, model) {
  if (!model || (tgDone[key] && tgDone[key].model === model)) return
  if (tgDone[key]) tgDone[key].bones.forEach(bone => { if (bone.baked) bone.baked.close() })
  const bones = []
  tgDone[key] = { model: model, bones: bones }
  TG_BONES.forEach(name => [name, name + '_illuminated'].forEach(n => {
    const node = model.getNode(n)
    if (node && !node.cubes.isEmpty()) bones.push({ path: tgPath(node), baked: null })
  }))
  model.setFunctionalRenderer(TG_MARK, part => {
    if (!tgOff) model.delegateRender((pose, buffer, context, light, overlay) => tgTry(() => tgShine(pose, bones)))
    return null
  })
}

function tgLook(stack) {
  if (stack.isEmpty() || !stack.nbt) return
  const id = String(stack.nbt.getString('GunId'))
  if (TG_GUNS.indexOf(id) < 0) return
  if (!tgData) tgData = TG_GLINT.fromTag(NBT.toTagCompound(TG_LAYERS))
  const display = TG_API['getGunDisplay(net.minecraft.world.item.ItemStack)'](stack)
  if (!display.isPresent()) return
  tgHang(id, display.get().getGunModel())
}

// Whoever is in view may hold one.
ClientEvents.tick(event => tgTry(() => {
  const level = event.player ? event.player.level : null
  if (level) level.getPlayers().forEach(player => tgLook(player.getMainHandItem()))
}))
