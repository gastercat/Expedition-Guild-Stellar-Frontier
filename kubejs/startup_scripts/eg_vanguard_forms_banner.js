// Expedition Guild: the damage bonus near a planted banner
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵.
// Players cannot get the weapon yet: its quests come later.
// server_scripts/eg_vanguard_forms_skills.js keeps the players who
// stand near a banner in global.EG_BANNER, with their bonus, and in
// global.EG_BANNER_GUARD, with the share of damage they are spared. Every kind of
// damage a player deals counts: blades, guns and spells. It multiplies with the
// Gunner's weak point mark (eg_weak_point_vulnerability.js), whose notes explain
// the map, the event and why this is a startup script. getPlayer on a damage
// source: eg_weapon_penalty.js.

const VB_MAP = Java.loadClass('java.util.WeakHashMap')
global.EG_BANNER = new VB_MAP()
global.EG_BANNER_GUARD = new VB_MAP()
let vbErrorLogged = false

function vbOnHurt(event) {
  if (global.EG_BANNER.isEmpty()) return
  if (event.getEntity().isPlayer()) return vbSpare(event)
  const player = event.getSource().getPlayer()
  if (!player) return
  const bonus = global.EG_BANNER.get(player)
  if (bonus === null || bonus === undefined) return
  event.setAmount(event.getAmount() * (1 + Number(bonus)))
}

function vbSpare(event) {
  const guard = global.EG_BANNER_GUARD.get(event.getEntity())
  if (guard === null || guard === undefined) return
  event.setAmount(event.getAmount() * (1 - Number(guard)))
}

ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingHurtEvent', event => {
  try {
    vbOnHurt(event)
  } catch (e) {
    if (!vbErrorLogged) {
      vbErrorLogged = true
      console.error(`[eg_vanguard_forms_banner] ${e}`)
    }
  }
})
