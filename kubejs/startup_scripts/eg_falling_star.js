// Expedition Guild: 天穹裁決 · 墜星, what happens around the gun
//
// docs/design/11_EGSF_Guild_Arsenal.md §9. The gun is in tacz/egsf_armory
// (scripts/art/build_falling_star_gun.py), its look in
// client_scripts/eg_falling_star.js.
//
// - Whom the beam spares: it goes through everything in its way, so players,
//   whatever belongs to one, and the guild's people are never hit.
// - Two kinds in one gun, told apart by NBT (Project Maintainer, 2026-12-24).
//   The normal one deals what its data file says and only shows 1.6x10^22. With
//   EgTrueForce:1b it really deals that much, but only in the hands of a player
//   in creative mode: anyone else fires it as a normal one.
//     /function egsf:creative/falling_star
//     /function egsf:creative/falling_star_true
// - Its two attachments (Project Maintainer, 2026-12-24): what they do is in
//   server_scripts/eg_falling_star_mods.js. TaCZ keeps what is mounted in the
//   gun's NBT, AttachmentMUZZLE and AttachmentSTOCK (IGun#getAttachmentId reads
//   the same); fsMods looks there, on both sides.
//     /function egsf:creative/falling_star_mods
// - egsf:falling_star_part only carries the models of the cannon, one for each
//   CustomModelData; nobody gets one.
//
// Sources: TaCZ 1.2.0-hotfix (javap): EntityHurtByGunEvent$Pre as in
// eg_weapon_penalty.js, $Post and EntityKillByGunEvent (sent to the shooter's
// client), GunFireEvent. RenderLevelStageEvent as in eg_vanguard_forms_slash.js,
// RenderGuiOverlayEvent$Post and ContainerScreenEvent$Render$Foreground: forge
// 47.4.10, javap; first use of these two here.

const FS_GUN = 'egsf:falling_star'
const FS_TRUE_DAMAGE = 1.6e22
const FS_FRIENDS = ['minecraft:villager', 'minecraft:iron_golem', 'minecraft:snow_golem', 'touhou_little_maid:maid']
// In this order they are the CustomModelData: add new ones at the end.
// Written by scripts/art/build_falling_star.py --ship.
const FS_PARTS = ['hull', 'turn', 'wing_1', 'wing_2', 'wing_3', 'wing_4', 'wing_5', 'wing_6', 'orb', 'beam_core',
  'outer', 'inner', 'orbits', 'flow', 'gather', 'halo', 'beam', 'beam_glow', 'shock', 'rays',
  'barrel_1', 'barrel_2', 'gears', 'scope', 'keel', 'piston_1', 'piston_2', 'ring_1', 'ring_2',
  'rail_1', 'tube_1_1', 'tube_1_2', 'tube_1_3', 'tube_1_4', 'tube_1_5', 'muzzle_1',
  'rail_2', 'tube_2_1', 'tube_2_2', 'tube_2_3', 'tube_2_4', 'tube_2_5', 'muzzle_2',
  'prism', 'kit_1', 'kit_2', 'kit_3', 'kit_4', 'kit_5', 'kit_6']
let fsHookBroken = false

StartupEvents.registry('item', event => {
  event.create('egsf:falling_star_part').unstackable().modelJson({
    parent: 'minecraft:item/generated',
    textures: { layer0: 'egsf:item/iron_shard' },
    overrides: FS_PARTS.map((part, i) => ({ predicate: { custom_model_data: i + 1 }, model: 'egsf:item/falling_star/' + part }))
  })
})

// Its type is its own (星界工程奇蹟), so TaCZ puts it in none of its tabs.
StartupEvents.modifyCreativeTab('tacz:mg', event => {
  event.add(Item.of('tacz:modern_kinetic_gun', '{GunId:"' + FS_GUN + '",GunFireMode:"AUTO",GunCurrentAmmoCount:480}'))
})

function fsSpared(entity) {
  if (entity.isPlayer()) return true
  if (FS_FRIENDS.indexOf(String(entity.getType())) >= 0) return true
  return entity.getOwnerUUID ? entity.getOwnerUUID() != null : false
}

// Whether this stack is the one that means it.
function fsIsTrue(stack) {
  const nbt = stack.nbt
  return !!nbt && String(nbt.getString('GunId')) === FS_GUN && nbt.getBoolean('EgTrueForce')
}

// eg_weapon_penalty.js asks as well: no class or chapter weakens it then.
function fsTrueForce(attacker, gunId) {
  return String(gunId) === FS_GUN && !!attacker && attacker.isPlayer() && attacker.isCreative() && fsIsTrue(attacker.getMainHandItem())
}

// Which of the two attachments are on the gun in this one's hand.
function fsMods(holder) {
  const nbt = holder ? holder.getMainHandItem().nbt : null
  const mounted = slot => String(nbt.getCompound(slot).getCompound('tag').getString('AttachmentId'))
  if (!nbt || String(nbt.getString('GunId')) !== FS_GUN) return { prism: false, thrust: false }
  return { prism: mounted('AttachmentMUZZLE') === 'egsf:supernova_prism', thrust: mounted('AttachmentSTOCK') === 'egsf:recoil_wings' }
}

function fsHurt(event) {
  if (String(event.getGunId()) !== FS_GUN) return
  const target = event.getHurtEntity()
  if (target && (fsSpared(target) || fsMods(event.getAttacker()).prism)) event.setCanceled(true)          // the prism deals its own damage
  else if (fsTrueForce(event.getAttacker(), FS_GUN)) event.setBaseAmount(FS_TRUE_DAMAGE)
}

global.EG_FALLING_STAR = { gun: FS_GUN, parts: FS_PARTS, isTrue: fsIsTrue, mods: fsMods, spared: fsSpared, trueForce: fsTrueForce }

// Never let one through: an uncaught error in a Forge event crashes the game.
function fsGuard(run, event) {
  try {
    run(event)
  } catch (e) {
    if (fsHookBroken) return
    fsHookBroken = true
    console.error('[eg_falling_star] ' + e)
  }
}

function fsShot(event) {
  if (!event.getLogicalSide().isClient() && global.EG_FSM_SHOT) global.EG_FSM_SHOT(event.getShooter(), fsMods(event.getShooter()))
  if (!event.getLogicalSide().isClient() || !global.EG_FS_SHOT) return
  if (String(event.getGunItemStack().nbt).indexOf(FS_GUN) >= 0) global.EG_FS_SHOT(event.getShooter())
}

function fsNumber(event, target) {
  if (event.getLogicalSide().isClient() && global.EG_FS_HIT && String(event.getGunId()) === FS_GUN && target) global.EG_FS_HIT(target)
}

ForgeEvents.onEvent('com.tacz.guns.api.event.common.EntityHurtByGunEvent$Pre', event => fsGuard(fsHurt, event))
ForgeEvents.onEvent('com.tacz.guns.api.event.common.GunFireEvent', event => fsGuard(fsShot, event))

if (Platform.isClientEnvironment()) {
  ForgeEvents.onEvent('com.tacz.guns.api.event.common.EntityHurtByGunEvent$Post', event => fsGuard(e => fsNumber(e, e.getHurtEntity()), event))
  ForgeEvents.onEvent('com.tacz.guns.api.event.common.EntityKillByGunEvent', event => fsGuard(e => fsNumber(e, e.getKilledEntity()), event))
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', event => {
    if (global.EG_FS_DRAW) global.EG_FS_DRAW(event)
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.ContainerScreenEvent$Render$Foreground', event => {
    if (global.EG_TIER_SLOTS) global.EG_TIER_SLOTS(event.getContainerScreen(), event.getGuiGraphics())
  })
  ForgeEvents.onEvent('net.minecraftforge.client.event.RenderGuiOverlayEvent$Post', event => {
    if (global.EG_TIER_HOTBAR && String(event.getOverlay().id()) === 'minecraft:hotbar') global.EG_TIER_HOTBAR(event.getGuiGraphics())
  })
}
