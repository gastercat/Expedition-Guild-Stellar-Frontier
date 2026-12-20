// Expedition Guild: recipe of the dragon hunt lunch box
// (startup_scripts/eg_dragon_hunt_bento.js). Everything green and the bacon come
// from the Chapter 3 side line. Tags are Farmer's Delight's own.
ServerEvents.recipes(event => {
  event.shapeless('2x egsf:dragon_hunt_bento', [
    '#forge:cooked_bacon',
    '#forge:cooked_bacon',
    '#forge:salad_ingredients',
    '#forge:crops/tomato',
    'minecraft:baked_potato',
    'minecraft:bread'
  ]).id('egsf:dragon_hunt_bento')
})
