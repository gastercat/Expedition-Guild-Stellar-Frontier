// Expedition Guild: the hooks of the heavy crossbow
//
// docs/design/11_EGSF_Guild_Arsenal.md §2 三變形神兵.
// Players cannot get the weapon yet: its quests come later.
// 落日 is a TaCZ gun (egsf:setting_sun in tacz/egsf_armory; Project
// Maintainer, 2026-12-20). What its bolts do is in
// server_scripts/eg_vanguard_forms_shoot.js, called through global: ForgeEvents
// exists in startup scripts only.
//
// Sources: tacz-forge-1.20.1-1.2.0-hotfix (javap): EntityHurtByGunEvent$Pre as
// in eg_weapon_penalty.js, AmmoHitBlockEvent#getAmmo/getHitResult (server only),
// GunFireEvent#getShooter/getGunItemStack. First use of the last two: confirm in
// game.

// Shared by all scripts: the form's own item, also when the weapon is the gun.
global.EG_FORM_GUN = { id: 'egsf:setting_sun', item: 'egsf:triform_crossbow', holder: 'tacz:modern_kinetic_gun' }
global.EG_FORM_ID = (id, nbt) => {
  return id === global.EG_FORM_GUN.holder && nbt && String(nbt.getString('GunId')) === global.EG_FORM_GUN.id ? global.EG_FORM_GUN.item : id
}

ForgeEvents.onEvent('com.tacz.guns.api.event.common.EntityHurtByGunEvent$Pre', event => {
  if (global.EG_FORM_BOLT && String(event.getGunId()) === global.EG_FORM_GUN.id) global.EG_FORM_BOLT(event)
})

ForgeEvents.onEvent('com.tacz.guns.api.event.server.AmmoHitBlockEvent', event => {
  if (global.EG_FORM_BOLT_WALL && String(event.getAmmo().getGunId()) === global.EG_FORM_GUN.id) global.EG_FORM_BOLT_WALL(event)
})

ForgeEvents.onEvent('com.tacz.guns.api.event.common.GunFireEvent', event => {
  if (global.EG_FORM_BOLT_SHOT) global.EG_FORM_BOLT_SHOT(event)
})
