// Expedition Guild: 蒼雷天威 · 天罰 (egsf:thunder_marksman) hits flying targets harder
//
// The Gunner's Ch6 marksman line (Project Maintainer, 2026-12-10): a bullet
// from this gun that hits a target in the air does x1.5 damage, so the line
// that is slow to fire is the one that brings dragons, phantoms and flying
// boss phases down. Lightning dragonsteel's role in 04 §13.3 is "anti-air".
//
// "In the air": the block at the target's feet and the two blocks below it
// are all air. Ground mobs that jump are counted only for the moment they are
// two blocks up, which is rare; a dragon hovering one block above the ground
// is not counted, which is fine.
//
// Why a startup script: the bonus changes the bullet's damage, and only
// TaCZ's EntityHurtByGunEvent$Pre (a Forge event, ForgeEvents.onEvent) can do
// that before the hit, as in eg_weapon_penalty.js. Only TaCZ API and KubeJS
// (kjs$) methods are used, never vanilla ones (VERIFIED_FORMATS.md). The two
// scripts multiply the same base amount, so their order does not matter: a
// non-Gunner gets 0.25 x 1.5.
//
// Sources:
// - com.tacz.guns.api.event.common.EntityHurtByGunEvent$Pre
//   (tacz-forge-1.20.1-1.2.0-hotfix.jar, javap): getHurtEntity, getGunId,
//   getBaseAmount, setBaseAmount, getLogicalSide.
// - EntityKJS#kjs$getBlock -> BlockContainerJS getDown / getId
//   (kubejs-forge-2001.6.5). First use of getBlock in a startup script:
//   confirm in game.

const TM_GUN = 'egsf:thunder_marksman'
const TM_BONUS = 1.5
const TM_AIR = ['minecraft:air', 'minecraft:cave_air', 'minecraft:void_air']
let tmErrorLogged = false

function tmIsAir(block) {
  return TM_AIR.indexOf(String(block.getId())) >= 0
}

function tmInAir(entity) {
  var block = entity.getBlock()
  for (var i = 0; i < 3; i++) {
    if (!tmIsAir(block)) return false
    block = block.getDown()
  }
  return true
}

function tmOnGunHurt(event) {
  if (String(event.getLogicalSide()) !== 'SERVER') return
  if (String(event.getGunId()) !== TM_GUN) return
  const target = event.getHurtEntity()
  if (!target || !tmInAir(target)) return
  // A 星紋 replaces the weapon's own effect (eg_engravings.js).
  const shooter = event.getAttacker()
  if (shooter && shooter.isPlayer() && global.EG_ENGRAVING.of(shooter.getMainHandItem())) return
  event.setBaseAmount(event.getBaseAmount() * TM_BONUS)
}

ForgeEvents.onEvent('com.tacz.guns.api.event.common.EntityHurtByGunEvent$Pre', event => {
  try {
    tmOnGunHurt(event)
  } catch (e) {
    if (!tmErrorLogged) {
      tmErrorLogged = true
      console.error(`[eg_thunder_marksman] ${e}`)
    }
  }
})
