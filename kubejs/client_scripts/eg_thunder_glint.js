// Expedition Guild: Glint & Glamour on 霆鳴, 天罰 and 弧矢
//
// Glint & Glamour hangs on the way vanilla draws items; TaCZ draws its guns by
// itself and never asks for a glint, so the customglint tag does nothing there. Here
// the model is drawn once more with Glint & Glamour's own render type:
// - scripts/art/build_thunder_guns.py puts an empty bone egsf_glint into both guns
// - TaCZ asks a bone for something to draw with it (setFunctionalRenderer). We never
//   hand anything back, but leave a job for after the gun (delegateRender)
// - that job draws one bone again, egsf_body: barrel and dark body. Crystal, gold,
//   dragon, grip, magazine and stock stay as they are; with the shine all over, the
//   gun looked wrapped in foil (Project Maintainer, 2026-12-28)
// - the light runs from the muzzle to the stock. The pattern lies along the gun (tgFacet
//   writes the places itself) and is moved by our own matrix: Glint & Glamour knows
//   only its own directions, and across a texture, not along a gun
// - the mesh is worked out once and kept on the graphics card (VertexBuffer). Done anew
//   in every frame it cost 11 ms: 181 frames a second became 59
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
const TG_POSE = Java.loadClass('com.mojang.blaze3d.vertex.PoseStack')
const TG_BUILDER = Java.loadClass('com.mojang.blaze3d.vertex.BufferBuilder')
const TG_BUFFER = Java.loadClass('com.mojang.blaze3d.vertex.VertexBuffer')
const TG_USAGE = Java.loadClass('com.mojang.blaze3d.vertex.VertexBuffer$Usage')
const TG_MODE = Java.loadClass('com.mojang.blaze3d.vertex.VertexFormat$Mode')
const TG_FORMAT = Java.loadClass('com.mojang.blaze3d.vertex.DefaultVertexFormat')
const TG_SYSTEM = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem')
const TG_ID = Java.loadClass('net.minecraft.resources.ResourceLocation')
const TG_IMAGE = Java.loadClass('com.mojang.blaze3d.platform.NativeImage')
const TG_MATRIX = Java.loadClass('org.joml.Matrix4f')
const TG_MARK = 'egsf_glint'
// Fine threads all the time, and waves with a tail, twice: one layer is too faint. Patterns: build_thunder_guns.py.
const TG_LAYERS = "{glowing:1b,layers:[{design:\"egsf:textures/glint/thunder_current.png\",colors:[I;-8768016,-3568641],speed:0.6f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:\"egsf:textures/glint/thunder_surge.png\",colors:[I;-6274817],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:\"egsf:textures/glint/thunder_surge.png\",colors:[I;-2051841],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b}]}"
// 弧矢 (egsf:hushi, eg_hushi.js): on the white alloy of every piece and along the threads of light that hang round it,
// star cyan with a little violet and gold; white and gold while the gun is hot.
const TG_COLD = "{glowing:1b,layers:[{design:\"egsf:textures/glint/thunder_current.png\",colors:[I;-7539462,-4608257],speed:0.6f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:\"egsf:textures/glint/thunder_surge.png\",colors:[I;-10690074],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:\"egsf:textures/glint/thunder_surge.png\",colors:[I;-7520],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b}]}"
const TG_HOT = "{glowing:1b,layers:[{design:\"egsf:textures/glint/thunder_current.png\",colors:[I;-2340,-15254],speed:0.6f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:\"egsf:textures/glint/thunder_surge.png\",colors:[I;-8288],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:\"egsf:textures/glint/thunder_surge.png\",colors:[I;-1],speed:0.4f,interpolate:1b,scale:1.0f,simultaneous:0b}]}"
const TG_BODY = ['egsf_body', 'egsf_body_illuminated']
const TG_GUNS = {
  'egsf:thunder_assault': { bones: TG_BODY, layers: [TG_LAYERS] },
  'egsf:thunder_marksman': { bones: TG_BODY, layers: [TG_LAYERS] },
  'egsf:hushi': {
    bones: ['hk416d', 'hs_muzzle', 'hs_wing_r', 'hs_wing_l', 'hs_tube_1', 'hs_tube_2'].map(name => name + '_shine')
      .concat(['fx_line_a', 'fx_line_d', 'fx_coil_a'].map(name => name + '_illuminated')),
    layers: [TG_COLD, TG_HOT],
    far: true,                                          // on other players too: eg_hushi.js has TaCZ draw the real model there
    which: stack => stack.nbt && stack.nbt.getFloat('HeatAmount') >= global.EG_HUSHI.hot ? 1 : 0
  }
}
// For each layer, in blocks of the model: how long the pattern is, how much of it goes
// round the gun, and how many milliseconds it takes to move by its length.
const TG_FLOW = [[1.6, 0.5, 2600], [2.6, 0.5, 1700], [2.6, 0.5, 1700]]
const TG_PACE = 12                  // milliseconds in a tick
const TG_LEAST = 0.15 / 256          // smaller facets are left out, in square blocks: nobody sees the light on them

let tgOff = false
const tgDone = {}                   // gun -> { model, bones, skin }; a reload of the packs makes new models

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

// The boxes of one bone, once and for all on the graphics card.
// A facet is a rectangle whose picture is clear beyond its slanted edges. The shine knows
// nothing of that picture and would hang in the air there, so every facet is cut into the
// strips of its picture that are to be seen.
// The place on the pattern becomes z (the muzzle is at the small end) and x + y, so threads
// run along the gun on every side.
// All facets at once would stop the game for up to a quarter of a second, so tgBake does
// some of them in every tick; until then there is no shine.
function tgStart(part) {
  const still = new TG_BUILDER(4096)
  still.begin(TG_MODE.QUADS, TG_FORMAT.POSITION_TEX)
  part.compile(new TG_POSE().last(), still, 15728880, 655360, 1, 1, 1, 1)
  const made = still.end()
  const strips = new TG_BUILDER(65536)
  strips.begin(TG_MODE.QUADS, TG_FORMAT.POSITION_TEX)
  return { made: made, bytes: made.vertexBuffer(), at: 0, strips: strips }     // a corner is x, y, z, u, v
}

function tgBake(bone, skin) {
  const work = bone.work
  const size = work.bytes.remaining()
  const until = Date.now() + TG_PACE
  while (work.at < size && Date.now() < until) {
    tgFacet(work.strips, tgCorners(work.bytes, work.at), skin)
    work.at += 80
  }
  if (work.at < size) return
  work.made.release()
  bone.work = null
  bone.baked = new TG_BUFFER(TG_USAGE.STATIC)
  bone.baked.bind()
  bone.baked.upload(work.strips.end())
  TG_BUFFER.unbind()
}

function tgCorners(bytes, at) {
  const four = []
  for (let c = 0; c < 4; c++) {
    let one = []
    for (let n = 0; n < 5; n++) one.push(bytes.getFloat(at + c * 20 + n * 4))
    four.push(one)
  }
  return four
}

function tgLong(a, b) { return Math.sqrt(Math.pow(a[0] - b[0], 2) + Math.pow(a[1] - b[1], 2) + Math.pow(a[2] - b[2], 2)) }

function tgFacet(strips, four, skin) {
  if (tgLong(four[0], four[1]) * tgLong(four[1], four[2]) < TG_LEAST) return
  const us = four.map(c => c[3] * skin.wide)
  const vs = four.map(c => c[4] * skin.high)
  const left = Math.min(us[0], us[1], us[2], us[3])
  const right = Math.max(us[0], us[1], us[2], us[3])
  const top = Math.min(vs[0], vs[1], vs[2], vs[3])
  const bottom = Math.max(vs[0], vs[1], vs[2], vs[3])
  if (right - left < 0.01 || bottom - top < 0.01) return
  const o = tgCornerAt(four, us, vs, left, top)
  const across = tgCornerAt(four, us, vs, right, top)
  const down = tgCornerAt(four, us, vs, left, bottom)
  const place = (u, v) => {
    const a = (u - left) / (right - left)
    const b = (v - top) / (bottom - top)
    const p = [0, 1, 2].map(n => o[n] + (across[n] - o[n]) * a + (down[n] - o[n]) * b)
    strips.vertex(p[0], p[1], p[2]).uv(p[2], p[0] + p[1]).endVertex()
  }
  const strip = (from, to, y0, y1) => {
    if (to <= from) return
    place(from, y0)
    place(from, y1)
    place(to, y1)
    place(to, y0)
  }
  const x0 = Math.floor(left + 0.01)
  const x1 = Math.ceil(right - 0.01)
  const y1 = Math.ceil(bottom - 0.01)
  let since = Math.floor(top + 0.01)
  let was = tgSeen(skin, since, x0, x1)
  for (let y = since + 1; y <= y1; y++) {
    let now = y < y1 ? tgSeen(skin, y, x0, x1) : [-1, -1]
    if (now[0] === was[0] && now[1] === was[1]) continue
    strip(Math.max(was[0], left), Math.min(was[1], right), Math.max(since, top), Math.min(y, bottom))
    since = y
    was = now
  }
}

function tgCornerAt(four, us, vs, u, v) {
  let best = 0
  for (let c = 1; c < 4; c++) {
    if (Math.abs(us[c] - u) + Math.abs(vs[c] - v) < Math.abs(us[best] - u) + Math.abs(vs[best] - v)) best = c
  }
  return four[best]
}

// From where to where a row of the picture is to be seen.
function tgSeen(skin, y, x0, x1) {
  const row = y * skin.wide
  let a = x0
  let b = x1
  while (a < b && skin.pixels[row + a] >>> 24 < 26) a++
  while (b > a && skin.pixels[row + b - 1] >>> 24 < 26) b--
  return a < b ? [a, b] : [0, 0]
}

function tgSkin(id) {                               // 'egsf:name', with @ for the model seen on others
  const file = Client.resourceManager.getResource(new TG_ID('egsf', 'textures/gun/uv/' + id.split(':')[1].replace('@', '_lod') + '.png')).get()
  const image = TG_IMAGE.read(file.open())             // closes the file by itself; here we may not
  const skin = { wide: image.getWidth(), high: image.getHeight(), pixels: image.getPixelsRGBA() }
  image.close()
  return skin
}

// Where a bone is in this frame: worked out once for all layers.
function tgPlace(pose, bone) {
  bone.at = null
  if (!bone.baked || bone.path.some(part => !part.visible)) return
  pose.pushPose()
  bone.path.forEach(part => part.translateAndRotateAndScale(pose))
  bone.at = new TG_MATRIX(TG_SYSTEM.getModelViewMatrix()).mul(pose.last().pose())
  pose.popPose()
}

function tgBone(bone, projection, shader) {
  if (!bone.at) return
  bone.baked.bind()
  bone.baked.drawWithShader(bone.at, projection, shader)
}

// A little nearer to the eye than the gun: the card works its places out in another
// way than the gun's, and they would not lie in exactly the same depth.
function tgShine(pose, bones, tgData) {
  const colour = TG_DRAW.COLOR_BUF.get()
  const projection = TG_SYSTEM.getProjectionMatrix()
  bones.forEach(bone => tgPlace(pose, bone))
  for (let i = 0; i < TG_FLOW.length; i++) {
    TG_DRAW.fillPremul(colour, TG_DRAW.computeAnimatedColor(tgData, i))
    let type = TG_DRAW.forEntityGlint(tgData, i, colour, 0)
    if (!type) continue
    type.setupRenderState()
    let flow = TG_FLOW[i]
    TG_SYSTEM.setTextureMatrix(new TG_MATRIX().translation(-(Date.now() % flow[2]) / flow[2], 0, 0).scale(1 / flow[0], 1 / flow[1], 1))
    TG_SYSTEM.depthFunc(515)
    TG_SYSTEM.enablePolygonOffset()
    TG_SYSTEM.polygonOffset(-1, -4)
    let shader = TG_SYSTEM.getShader()
    bones.forEach(bone => tgBone(bone, projection, shader))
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
  tgDone[key] = { model: model, bones: bones, skin: tgSkin(key) }
  const gun = TG_GUNS[key.replace('@', '')]
  gun.data = gun.data || gun.layers.map(one => TG_GLINT.fromTag(NBT.toTagCompound(one)))
  gun.bones.forEach(name => {
    const node = model.getNode(name)
    if (node && !node.cubes.isEmpty()) bones.push({ path: tgPath(node), work: tgStart(node), baked: null })
  })
  model.setFunctionalRenderer(TG_MARK, part => {
    if (!tgOff) model.delegateRender((pose, buffer, context, light, overlay) => tgTry(() => tgShine(pose, bones, gun.data[gun.which ? gun.which(model.getCurrentGunItem()) : 0])))
    return null
  })
}

function tgWork(key) {
  const done = tgDone[key]
  const next = done ? done.bones.find(bone => bone.work) : null
  if (next) tgBake(next, done.skin)
}

function tgLook(stack) {
  if (stack.isEmpty() || !stack.nbt) return
  const id = String(stack.nbt.getString('GunId'))
  if (!TG_GUNS[id]) return
  const display = TG_API['getGunDisplay(net.minecraft.world.item.ItemStack)'](stack)
  if (!display.isPresent()) return
  tgHang(id, display.get().getGunModel())
  tgWork(id)
  if (!TG_GUNS[id].far || !display.get().getLodModel()) return
  tgHang(id + '@', display.get().getLodModel().getLeft())
  tgWork(id + '@')
}

// Whoever is in view may hold one.
ClientEvents.tick(event => tgTry(() => {
  const level = event.player ? event.player.level : null
  if (level) level.getPlayers().forEach(player => tgLook(player.getMainHandItem()))
}))
