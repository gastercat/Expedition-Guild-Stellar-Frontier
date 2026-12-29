// Expedition Guild: the soft light round a crystal
//
// docs/design/ART_STYLE.md §6 "半透明水晶". Vanilla has no bloom, so the light is a picture of its
// own (textures/effect/crystal_glow.png, scripts/art/build_lost_power.py) that turns to the
// camera. Draw it after the crystal: it leaves no hole in what comes later.
//
//   cgGlow(event, [x, y, z], half its width in blocks, [r, g, b], alpha)
//
// svCorner, SV_TYPES: eg_star_mark.js. Camera#getUpVector, getLeftVector (Minecraft 1.20.1).

const CG_PICTURE = new (Java.loadClass('net.minecraft.resources.ResourceLocation'))('egsf:textures/effect/crystal_glow.png')
const CG_CORNERS = [[-1, -1, 0, 1], [1, -1, 1, 1], [1, 1, 1, 0], [-1, 1, 0, 0]]

function cgGlow(event, p, size, colour, alpha) {
  if (alpha <= 0.01) return
  const camera = event.getCamera()
  const eye = camera.getPosition()
  const up = camera.getUpVector()
  const left = camera.getLeftVector()
  const buffers = SP_MC.getInstance().renderBuffers().bufferSource()
  const type = SV_TYPES.beaconBeam(CG_PICTURE, true)
  const buffer = buffers.getBuffer(type)
  const m = event.getPoseStack().last().pose()
  const at = { x: eye.x(), y: eye.y(), z: eye.z() }
  const spot = c => [p[0] - left.x() * c[0] * size + up.x() * c[1] * size, p[1] - left.y() * c[0] * size + up.y() * c[1] * size, p[2] - left.z() * c[0] * size + up.z() * c[1] * size]
  CG_CORNERS.concat(CG_CORNERS.slice().reverse()).forEach(c => { svCorner(at, m, buffer, spot(c), c[2], c[3], alpha, colour) })
  buffers.endBatch(type)
}
