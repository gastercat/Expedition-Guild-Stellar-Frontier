// Expedition Guild: what the guild's dishes do in a fight
//
// docs/design/04_EGSF_System_Integration.md §9 (Project Maintainer, 2026-12-17):
// endurance, resistance, speed or healing for some minutes, never maximum health,
// spell or gun damage. Only the last dish counts (server_scripts/eg_guild_dishes.js).
// Endurance is Farmer's Delight's own Nourishment, which the big dishes already
// give, so those that do nothing else are not listed here.
//
// Resistance is the strong one: only real meals have it, and the longest is the
// lunch box of Ch5. No fire resistance, or the fire dragon is no threat. Always
// level I. The numbers are a proposal (Claude, 2026-12-24).
//
// A table shared by the server and the tooltips (client_scripts/eg_guild_dishes.js),
// as global.EG_GEAR. [effect, seconds]

const GD_SPEED = 'minecraft:speed'
const GD_REGENERATION = 'minecraft:regeneration'
const GD_RESISTANCE = 'minecraft:resistance'

global.EG_DISHES = {
  // eaten on the way
  'farmersdelight:egg_sandwich': [[GD_SPEED, 90]],
  'farmersdelight:bacon_sandwich': [[GD_SPEED, 120]],
  'farmersdelight:chicken_sandwich': [[GD_SPEED, 120]],
  'farmersdelight:mutton_wrap': [[GD_SPEED, 120]],
  'farmersdelight:hamburger': [[GD_SPEED, 180]],
  'farmersdelight:fried_rice': [[GD_SPEED, 180]],
  'farmersdelight:squid_ink_pasta': [[GD_SPEED, 240]],
  // soup
  'farmersdelight:vegetable_soup': [[GD_REGENERATION, 30]],
  'farmersdelight:chicken_soup': [[GD_REGENERATION, 30]],
  'farmersdelight:onion_soup': [[GD_REGENERATION, 30]],
  'farmersdelight:fish_stew': [[GD_REGENERATION, 30]],
  'farmersdelight:pumpkin_soup': [[GD_REGENERATION, 45]],
  'farmersdelight:noodle_soup': [[GD_REGENERATION, 45]],
  'farmersdelight:baked_cod_stew': [[GD_REGENERATION, 45]],
  // a proper meal
  'farmersdelight:beef_stew': [[GD_RESISTANCE, 60]],
  'farmersdelight:steak_and_potatoes': [[GD_RESISTANCE, 60]],
  'farmersdelight:pasta_with_meatballs': [[GD_RESISTANCE, 60]],
  'farmersdelight:roast_chicken': [[GD_RESISTANCE, 120]],
  'farmersdelight:shepherds_pie': [[GD_RESISTANCE, 120]],
  'farmersdelight:honey_glazed_ham': [[GD_RESISTANCE, 120]],
  // gives both by itself (startup_scripts/eg_dragon_hunt_bento.js); listed so that
  // the next dish takes its place
  'egsf:dragon_hunt_bento': [[GD_RESISTANCE, 180], [GD_REGENERATION, 60]]
}
