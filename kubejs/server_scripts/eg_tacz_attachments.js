// Expedition Guild: attachments come from the guild's attachment course
//
// docs/design/11_EGSF_Guild_Arsenal.md §11, 配件 (Project Maintainer,
// 2026-12-17, done 2026-12-19): the Attachment Workbench is gone, recipe and
// all, like the Ammo Workbench in eg_tacz_ammo.js. A workbench already placed
// in an old world is only decoration.
// - Scopes, sights, muzzles, grips, stocks and lasers: the 軍需處 sells a
//   hand-picked list per gun type (軍械部：配件課, scripts/build_contracts.py),
//   basics from Chapter 4 and magnified scopes from Chapter 5.
// - Extended mags and special ammo: a level-1 mag from the 軍需處, upgrades on
//   the Create assembly line (eg_tacz_mags.js).
//
// Sources: every gun pack's attachment recipe is a
// tacz:gun_smith_table_crafting recipe with an id like
// <namespace>:attachments/<attachment> (local-server probe, 2026-12-18; see
// eg_tacz_ammo.js). forEachRecipe and event.remove({ id }) as in
// eg_tacz_ammo.js. tacz:attachment_workbench is
// data/tacz/recipes/attachment_workbench.json in tacz-forge-1.20.1-1.2.0-hotfix.jar.

ServerEvents.recipes(event => {
  const ids = []
  event.forEachRecipe({ type: 'tacz:gun_smith_table_crafting' }, recipe => {
    const id = String(recipe.getId())
    if (id.indexOf(':attachments/') >= 0) ids.push(id)
  })
  ids.forEach(id => event.remove({ id: id }))
  event.remove({ id: 'tacz:attachment_workbench' })
  console.info('[EGSF] Removed the Attachment Workbench and its ' + ids.length + ' attachment recipes')
})
