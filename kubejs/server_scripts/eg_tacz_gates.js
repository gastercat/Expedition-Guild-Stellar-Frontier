// Expedition Guild: TaCZ progression gates
//
// TaCZ's default gun pack lets the Gun Smith Table craft about 70 guns, RPG-7
// and Minigun included, from iron and a few other materials. Unlocked in
// Chapter 1, that would skip the whole Boss Gate progression.
//
// For now:
// - The Gun Smith Table cannot be crafted, so guns only come from quests.
//   Gunner registration (Chapter 1) gives a Glock 17. Later chapters will hand
//   out the table or specific guns as rewards, one tier at a time.
// - The Ammo Workbench and its ammo recipes are removed in eg_tacz_ammo.js
//   (2026-12-18): Gunners hand-load the early calibers and get the rest from
//   the Create ammo line. The Attachment Workbench and all its recipes are
//   removed in eg_tacz_attachments.js (2026-12-19): attachments come from the
//   軍需處's attachment course, mags from the Create line (eg_tacz_mags.js).
//
// Sources: the recipe id tacz:gun_smith_table is data/tacz/recipes/
// gun_smith_table.json in tacz-forge-1.20.1-1.2.0-hotfix.jar. ServerEvents.recipes
// and event.remove({ id }) come from kubejs-forge-2001.6.5 (RecipesEventJS,
// recipe/filter/IDFilter). First use in this repo: confirm in game that JEI
// shows no crafting recipe for the table.

// PROBE: the Helldivers gun pack (tacz/tacz-helldivers-escalation-of-freedom.pw.toml)
// is only there for the crossbow's animations. Besides gun smith table recipes it
// has plain crafting and Create recipes for its guns and ammo: all of them go.
const HELLDIVERS_SPACES = ['zeta', 'zeta_g', 'helldiver2']

ServerEvents.recipes(event => {
  event.remove({ id: 'tacz:gun_smith_table' })
  HELLDIVERS_SPACES.forEach(space => event.remove({ mod: space }))
})
