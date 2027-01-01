// Expedition Guild: Epic Fight, Invincible and Nightfall only bring the moves (docs/design/11 §2)
//
// Their own weapons, armour and skill books are not part of the campaign: a crafted uchigatana or Nightfall's Yamato would
// pass over every Vanguard weapon before Chapter 7. What else closes the door:
// - data/epicfight/loot_modifiers/skillbook_modifier.json: no skill books from mobs (chance 0), and
//   config/epicfight-common.toml for both mobs and chests
// - data/minecraft/loot_tables/entities/warden.json: vanilla's table, Nightfall adds its own material to it
// - client_scripts/eg_epic_fight_jei.js hides the items
const EF_MODS = ['epicfight', 'invincible', 'efn']

ServerEvents.recipes(event => { EF_MODS.forEach(mod => event.remove({ mod: mod })) })
