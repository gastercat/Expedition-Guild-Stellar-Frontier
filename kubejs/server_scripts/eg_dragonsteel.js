// Expedition Guild: Ch6 dragonsteel infusion (Create -> Ice and Fire dragonforge)
//
// Decided 2026-12-09 with the Project Maintainer (docs/design/04 §13.3).
// Ice and Fire CE 1.2.7's own line does not work in this pack: one forge is
// 29 dragonforge bricks (about 360 scales) and 8 dragon bone blocks (72
// bones), and it only runs while a living dragon breathes on the input. The
// world has no living dragons, so:
// 1. Create makes the building blocks: crushed dragon bone, a Deployer sets
//    one scale on stone bricks for each forge brick, a press packs 4 bones
//    into a bone block (the forge checks for that exact block:
//    BlockEntityDragonForge#checkBoneCorners reads IafBlocks.DRAGON_BONE_BLOCK).
// 2. Create makes one dragonsteel blank per element (Sequenced Assembly on an
//    iron sheet: scale, bone dust, press, twice). The blank replaces the iron
//    ingot in the dragonforge recipe.
// 3. A superheated (seething) Blaze Burner next to a dragonforge input stands
//    in for dragon breath.
// The dragonforge core still needs a dragon heart of its element. Ice and
// Fire's dragonsteel tools, armour and dragon armour are removed: the ingots
// go to the guild's class gear instead.
//
// How the forge burns (BlockEntityDragonForge, javap --code):
// - transferPower(int) sets lastDragonFlameTimer to 40. tick() adds 1 to
//   cookTime every tick while the timer is above 0, so one call at least
//   every 40 ticks keeps it cooking; the recipe needs cook_time 1000 ticks.
// - BlockEntityDragonForgeInput#onHitWithFlame() just forwards
//   transferPower(1) to its core, which it finds in a private method. The
//   core is the block next to the input, so this script finds it itself.
// The script remembers every dragonforge input a player places
// (BlockEvents.placed) or touches (right-clicking a core registers the inputs
// next to it, for forges built before this script existed) and checks them
// every POWER_CHECK_TICKS. Only loaded chunks are checked.
//
// Sources:
// - iceandfire:dragonforge JSON (dragon_type, cook_time, input, blood,
//   result): data/iceandfire/recipes/dragonforge/*.json in
//   IceAndFireCE-1.2.7-1.20.1-forge.jar.
// - create:crushing, create:compacting, create:deploying and
//   create:sequenced_assembly keys: data/create/recipes/milling/bone.json,
//   compacting/blaze_cake.json, deploying/cogwheel.json and
//   sequenced_assembly/precision_mechanism.json in create-1.20.1-6.0.8.jar.
// - Blaze Burner block state "blaze" (BlazeBurnerBlock.HEAT_LEVEL, values
//   none/smouldering/fading/kindled/seething), create-1.20.1-6.0.8.
// - Scale tags iceandfire:scales/dragon/<element> (jar data).
// - BlockEvents.placed / rightClicked, BlockContainerJS#getId, getProperties,
//   getEntity, offset; MinecraftServerKJS#getLevel(ResourceLocation):
//   kubejs-forge-2001.6.5 (javap).
// First use of all of these: confirm the recipes in JEI and a forge burning
// in game.

const DS_ELEMENTS = ['fire', 'ice', 'lightning']
const DS_COOK_TIME = 1000         // ticks per ingot, Ice and Fire's own value
const DS_BLANK_LOOPS = 2
const DS_BONES_PER_BLOCK = 4
const DS_DUST_PER_BONE = 3
const POWER_CHECK_TICKS = 20      // below the forge's 40-tick flame timer
const INPUTS_KEY = 'egDragonforgeInputs'
const DS_HORIZONTAL = ['north', 'south', 'east', 'west']
const DS_NEIGHBOURS = ['north', 'south', 'east', 'west', 'up', 'down']
const DS_TOOLS = ['axe', 'hoe', 'pickaxe', 'shovel', 'sword', 'helmet', 'chestplate', 'leggings', 'boots']
const DS_DRAGON_ARMOR = ['body', 'head', 'neck', 'tail']

let dsPowerTicks = 0
let dsLoggedPower = false

// ---- recipes ---------------------------------------------------------------

function dsRemovedRecipes() {
  const ids = ['iceandfire:dragon_bone_block']
  DS_ELEMENTS.forEach(e => {
    ids.push(`iceandfire:dragonforge/dragonsteel_${e}_ingot`)
    ids.push(`iceandfire:dragonforge_${e}_brick`)
    DS_TOOLS.forEach(t => ids.push(`iceandfire:dragonsteel_${e}_${t}`))
    DS_DRAGON_ARMOR.forEach(p => ids.push(`iceandfire:dragonarmor_dragonsteel_${e}_${p}`))
  })
  return ids
}

function dsAddRecipes(event) {
  event.custom({
    type: 'create:crushing',
    ingredients: [{ item: 'iceandfire:dragonbone' }],
    processingTime: 150,
    results: [
      { item: 'egsf:dragonbone_dust', count: DS_DUST_PER_BONE },
      { item: 'egsf:dragonbone_dust', chance: 0.25 }
    ]
  }).id('egsf:dragonsteel/dragonbone_dust')

  const bones = []
  for (let i = 0; i < DS_BONES_PER_BLOCK; i++) bones.push({ item: 'iceandfire:dragonbone' })
  event.custom({
    type: 'create:compacting',
    ingredients: bones,
    results: [{ item: 'iceandfire:dragon_bone_block' }]
  }).id('egsf:dragonsteel/dragon_bone_block')

  DS_ELEMENTS.forEach(e => dsAddElementRecipes(event, e))
}

function dsAddElementRecipes(event, e) {
  const scale = { tag: `iceandfire:scales/dragon/${e}` }
  const blank = `egsf:dragonsteel_blank_${e}`
  const part = { item: `egsf:incomplete_dragonsteel_blank_${e}` }

  event.custom({
    type: 'create:deploying',
    ingredients: [{ item: 'minecraft:stone_bricks' }, scale],
    results: [{ item: `iceandfire:dragonforge_${e}_brick` }]
  }).id(`egsf:dragonsteel/dragonforge_${e}_brick`)

  event.custom({
    type: 'create:sequenced_assembly',
    ingredient: { item: 'create:iron_sheet' },
    loops: DS_BLANK_LOOPS,
    results: [{ item: blank }],
    sequence: [
      { type: 'create:deploying', ingredients: [part, scale], results: [part] },
      { type: 'create:deploying', ingredients: [part, { item: 'egsf:dragonbone_dust' }], results: [part] },
      { type: 'create:pressing', ingredients: [part], results: [part] }
    ],
    transitionalItem: part
  }).id(`egsf:dragonsteel/blank_${e}`)

  event.custom({
    type: 'iceandfire:dragonforge',
    dragon_type: e,
    cook_time: DS_COOK_TIME,
    input: { item: blank },
    blood: { item: `iceandfire:${e}_dragon_blood` },
    result: { item: `iceandfire:dragonsteel_${e}_ingot` }
  }).id(`egsf:dragonsteel/dragonsteel_${e}_ingot`)
}

ServerEvents.recipes(event => {
  dsRemovedRecipes().forEach(id => event.remove({ id: id }))
  dsAddRecipes(event)
})

// ---- dragonforge power -----------------------------------------------------

// The element of a dragonforge part ('fire', ...), or null. part is 'input'
// or 'core'.
function dsForgeElement(blockId, part) {
  const m = String(blockId).match(/^iceandfire:dragonforge_(fire|ice|lightning)_(input|core|core_disabled)$/)
  if (!m) return null
  if (part === 'core' && m[2] === 'input') return null
  if (part === 'input' && m[2] !== 'input') return null
  return m[1]
}

function dsInputKey(block) {
  return `${block.getDimension()}|${block.getX()}|${block.getY()}|${block.getZ()}`
}

function dsLoadInputs(server) {
  const raw = String(server.persistentData.getString(INPUTS_KEY))
  return raw.length > 0 ? raw.split(';') : []
}

function dsSaveInputs(server, keys) {
  server.persistentData.putString(INPUTS_KEY, keys.join(';'))
}

function dsRegisterInput(server, block, player) {
  const keys = dsLoadInputs(server)
  const key = dsInputKey(block)
  if (keys.indexOf(key) >= 0) return
  keys.push(key)
  dsSaveInputs(server, keys)
  console.info(`[Expedition Guild] Dragonforge input registered: ${key} (${keys.length} total)`)
  if (player) player.tell(Text.gold('[鍛造部] 龍爐輸入口已登記。在它旁邊放一座超熱的烈焰人燃燒室（餵 Blaze Cake），就能代替龍息供能。'))
}

function onDsPlaced(event) {
  if (!dsForgeElement(event.block.getId(), 'input')) return
  dsRegisterInput(event.block.getLevel().getServer(), event.block, event.entity)
}

// Right-clicking a core registers the inputs around it.
function onDsCoreClicked(event) {
  if (!dsForgeElement(event.block.getId(), 'core')) return
  const block = event.block
  DS_HORIZONTAL.forEach(dir => {
    let side = block.offset(dir)
    if (dsForgeElement(side.getId(), 'input')) dsRegisterInput(block.getLevel().getServer(), side, null)
  })
}

// One registered input: still there, its chunk loaded, a seething burner
// next to it? Then breathe on its core. Returns false when the input is gone
// and should be forgotten.
function dsPowerInput(server, key) {
  const parts = key.split('|')
  const level = server.getLevel(parts[0])
  if (!level) return false
  const x = parseInt(parts[1])
  const y = parseInt(parts[2])
  const z = parseInt(parts[3])
  const input = level.getBlock(x, y, z)
  if (!level.isLoaded(input.getPos())) return true
  const element = dsForgeElement(input.getId(), 'input')
  if (!element) return false
  if (!dsHasSeethingBurner(input)) return true
  const core = dsFindCore(input, element)
  if (!core) return true
  core.transferPower(1)
  if (!dsLoggedPower) {
    dsLoggedPower = true
    console.info(`[Expedition Guild] Dragonforge powered by a Blaze Burner: ${key}`)
  }
  return true
}

function dsHasSeethingBurner(input) {
  return DS_NEIGHBOURS.some(dir => {
    let side = input.offset(dir)
    return String(side.getId()) === 'create:blaze_burner' &&
      String(side.getProperties().get('blaze')) === 'seething'
  })
}

// The dragonforge core block entity next to the input, of the same element.
function dsFindCore(input, element) {
  for (let i = 0; i < DS_HORIZONTAL.length; i++) {
    let side = input.offset(DS_HORIZONTAL[i])
    if (dsForgeElement(side.getId(), 'core') !== element) continue
    let entity = side.getEntity()
    if (entity) return entity
  }
  return null
}

function dsPowerTick(server) {
  const keys = dsLoadInputs(server)
  if (keys.length === 0) return
  const kept = keys.filter(key => dsPowerInput(server, key))
  if (kept.length !== keys.length) {
    dsSaveInputs(server, kept)
    console.info(`[Expedition Guild] Dragonforge inputs forgotten: ${keys.length - kept.length}`)
  }
}

BlockEvents.placed(event => {
  try {
    onDsPlaced(event)
  } catch (e) {
    console.error(`[Expedition Guild] Dragonforge place error: ${e}`)
  }
})

BlockEvents.rightClicked(event => {
  try {
    onDsCoreClicked(event)
  } catch (e) {
    console.error(`[Expedition Guild] Dragonforge click error: ${e}`)
  }
})

ServerEvents.tick(event => {
  if (++dsPowerTicks < POWER_CHECK_TICKS) return
  dsPowerTicks = 0
  try {
    dsPowerTick(event.server)
  } catch (e) {
    console.error(`[Expedition Guild] Dragonforge power error: ${e}`)
  }
})
