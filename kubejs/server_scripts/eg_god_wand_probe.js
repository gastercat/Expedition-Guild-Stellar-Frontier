// Expedition Guild: God Wand probe (test branch only, not for main)
//
// Can the guild borrow one God Wand skill (Silent Gate) for the Arcanist's
// endgame staff without handing out the wand itself? OP command:
//   /egsf_gate_probe self    the caster opens the gate (God Wand's camera takes
//                            over and movement is locked while it opens)
//   /egsf_gate_probe proxy   an invisible tamed wolf opens it for the caster, so
//                            the player keeps the camera and can move
//   /egsf_gate_probe cancel  stops the caster's own gate
// The wand's crafting recipe is removed here too.
//
// Sources (HyIsNoob/god-wand 1.10.6, source and docs/API.md):
// - GodWandApi.castAsEntity(LivingEntity, GodWandSkill, LivingEntity | Vec3,
//   CastOptions), overloaded, so called by signature (VERIFIED_FORMATS.md);
//   isEntityCasting, cancelEntityCast; CastOptions.safeDefaults() = no terrain
//   damage.
// - EntitySkillRunner.EntitySilentGateTask: 480 ticks to open (fixed), then
//   gateBarrageTicks of beams, one volley every 4 ticks, then about 253 ticks
//   to close. The caster is held still while it opens. The entity version has
//   no heavy final beam, unlike the wand's own cast.
// - SpellDamage.affects: a caster that is not a player hurts players even with
//   pvp off, unless it is an owned pet, so the proxy is a tamed wolf.
// - level.createEntity, setInvisible, setNoAi, tame: KubeJS LevelKJS and
//   vanilla Mojang names. rayTrace as in eg_gunner_weak_point.js.
// Values: config/godwand-server.json.

const GWP_API = Java.loadClass('net.godwand.api.GodWandApi')
const GWP_SKILL = Java.loadClass('net.godwand.api.GodWandSkill')
const GWP_OPTIONS = Java.loadClass('net.godwand.api.CastOptions')
const GWP_CAST = 'castAsEntity(net.minecraft.world.entity.LivingEntity,net.godwand.api.GodWandSkill,net.minecraft.world.entity.LivingEntity,net.godwand.api.CastOptions)'
const GWP_RANGE = 48
const GWP_LIFE = 900 // ticks the proxy stays: 480 + 12 + 100 + 253 and some slack

function gwpTarget(caster) {
  const ray = caster.rayTrace(GWP_RANGE, false)
  if (ray && ray.entity && ray.entity.isLiving()) return ray.entity
  let best = null
  let bestDistance = GWP_RANGE * GWP_RANGE
  caster.level.getEntitiesWithin(AABB.of(
    caster.x - GWP_RANGE, caster.y - GWP_RANGE, caster.z - GWP_RANGE,
    caster.x + GWP_RANGE, caster.y + GWP_RANGE, caster.z + GWP_RANGE
  )).forEach(entity => {
    if (!entity.isLiving() || !entity.isMonster() || !entity.isAlive()) return
    if (String(entity.getStringUuid()) === String(caster.getStringUuid())) return
    const distance = entity.distanceToSqr(caster)
    if (distance < bestDistance) {
      best = entity
      bestDistance = distance
    }
  })
  return best
}

function gwpProxy(owner) {
  const wolf = owner.level.createEntity('minecraft:wolf')
  wolf.setPosition(owner.x, owner.y, owner.z)
  wolf.tame(owner)
  wolf.setInvisible(true)
  wolf.setInvulnerable(true)
  wolf.setSilent(true)
  wolf.setNoAi(true)
  wolf.setNoGravity(true)
  wolf.addTag('egsf_gate_proxy')
  wolf.spawn()
  owner.getServer().scheduleInTicks(GWP_LIFE, () => wolf.discard())
  return wolf
}

function gwpCast(source, mode) {
  const caster = source.getEntity()
  if (!caster || !caster.isLiving()) return 0
  if (mode === 'cancel') return GWP_API.cancelEntityCast(caster) ? 1 : 0
  const target = gwpTarget(caster)
  if (!target) {
    caster.tell('[Gate probe] 48 格內沒有敵人')
    return 0
  }
  const before = target.getHealth()
  const opener = mode === 'proxy' ? gwpProxy(caster) : caster
  const started = GWP_API[GWP_CAST](opener, GWP_SKILL.SILENT_GATE, target, GWP_OPTIONS.safeDefaults())
  const line = `[Gate probe] ${mode} started=${started} target=${target.type} health=${before}`
  console.info(line)
  caster.tell(line)
  caster.getServer().scheduleInTicks(620, () => gwpReport(caster, target, before))
  return started ? 1 : 0
}

function gwpReport(caster, target, before) {
  const line = `[Gate probe] after barrage: health ${before} -> ${target.getHealth()}`
  console.info(line)
  caster.tell(line)
}

function gwpRun(source, mode) {
  try {
    return gwpCast(source, mode)
  } catch (e) {
    console.error(`[eg_god_wand_probe] ${mode}: ${e}`)
    return 0
  }
}

ServerEvents.commandRegistry(event => {
  const { commands: Commands } = event
  const root = Commands.literal('egsf_gate_probe').requires(source => source.hasPermission(2))
  ;['self', 'proxy', 'cancel'].forEach(mode => {
    root.then(Commands.literal(mode).executes(ctx => gwpRun(ctx.source, mode)))
  })
  event.register(root)
})

ServerEvents.recipes(event => {
  event.remove({ mod: 'godwand' })
})
