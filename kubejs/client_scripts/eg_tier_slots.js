// Expedition Guild: a drawn, moving frame round the slot of guild gear
//
// One picture for each rank letter (Project Maintainer, 2026-12-24), over every
// inventory screen and the hotbar. Before this Item Borders drew lines of one
// colour from a list in config/itemborders-common.toml.
//
// Weapons and armor: their chapter in global.EG_GEAR (eg_weapon_penalty.js),
// the same the 裝備等級 on the tooltip comes from, so the two cannot drift.
// Relics and trophies have no chapter and are listed here: the basic pool D,
// the advanced pool C, the secret pool and the Twilight Forest trophies outside
// the main line A (Project Maintainer, 2026-12-06). Relics of a new pool go here.
//
// The pictures are rena's (.claude/art-briefs/falling_star/gear for S,
// .claude/art-briefs/tier_slots for the others): 8 steps of 36x36, one under the
// other, drawn at half size round the 16x16 of the item.
// startup_scripts/eg_falling_star.js calls this through global.

const TS_MC = Java.loadClass('net.minecraft.client.Minecraft')
const TS_RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const TS_RENDER = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem')
const TS_STEP = 110                // milliseconds
// The letter of a chapter, as GT_RANKS in server_scripts/eg_guild_tier.js.
const TS_LETTERS = 'feeddcccbbas'
const TS_PICTURES = {}
'fedcbas'.split('').forEach(letter => { TS_PICTURES[letter] = new TS_RL('egsf', 'textures/gui/tier_slot_' + letter + '.png') })

const TS_RELICS = {
  e: ['irons_spellbooks:copper_spell_book'],
  d: ['irons_spellbooks:iron_spell_book', 'twilightforest:naga_trophy',
    'artifacts:anglers_hat', 'artifacts:antidote_vessel', 'artifacts:aqua_dashers', 'artifacts:bunny_hoppers', 'artifacts:cowboy_hat',
    'artifacts:digging_claws', 'artifacts:flippers', 'artifacts:golden_hook', 'artifacts:kitty_slippers', 'artifacts:lucky_scarf',
    'artifacts:night_vision_goggles', 'artifacts:novelty_drinking_hat', 'artifacts:obsidian_skull', 'artifacts:onion_ring',
    'artifacts:panic_necklace', 'artifacts:pickaxe_heater', 'artifacts:plastic_drinking_hat', 'artifacts:pocket_piston',
    'artifacts:rooted_boots', 'artifacts:snorkel', 'artifacts:snowshoes', 'artifacts:steadfast_spikes', 'artifacts:superstitious_hat',
    'artifacts:thorn_pendant', 'artifacts:umbrella', 'artifacts:universal_attractor', 'artifacts:villager_hat', 'artifacts:whoopee_cushion'],
  c: ['iceandfire:fire_dragon_heart',
    'artifacts:chorus_totem', 'artifacts:cloud_in_a_bottle', 'artifacts:cross_necklace', 'artifacts:crystal_heart',
    'artifacts:feral_claws', 'artifacts:fire_gauntlet', 'artifacts:helium_flamingo', 'artifacts:power_glove',
    'artifacts:running_shoes', 'artifacts:scarf_of_invisibility', 'artifacts:shock_pendant', 'artifacts:vampiric_glove'],
  a: ['twilightforest:lich_trophy', 'twilightforest:minoshroom_trophy', 'twilightforest:hydra_trophy',
    'twilightforest:knight_phantom_trophy', 'twilightforest:ur_ghast_trophy', 'twilightforest:alpha_yeti_trophy', 'twilightforest:snow_queen_trophy']
}
const TS_MODS = { enigmaticlegacy: 'a' }     // every item of these
const TS_ISSUED = 'egsf_guild_issued'        // the tag on the guild's enchanted books
const TS_BOOK = 'minecraft:enchanted_book'
const TS_GUN = 'tacz:modern_kinetic_gun'
// What a plain id says, once looked up; '' is no frame. Only for ids whose tier
// does not depend on their NBT.
const tsKnown = {}
let tsBroken = false

function tsLetter(chapter) {
  return chapter === undefined ? '' : TS_LETTERS.charAt(Math.max(0, Math.min(chapter, 11)))
}

function tsPlain(id) {
  const listed = Object.keys(TS_RELICS).filter(letter => TS_RELICS[letter].indexOf(id) >= 0)
  return listed.length > 0 ? listed[0] : TS_MODS[id.substring(0, id.indexOf(':'))] || ''
}

function tsFound(found) {
  return found ? tsLetter(found.chapter) : ''
}

// Whether this id only counts as gear with an EgGear tag.
function tsTagged(id) {
  const gear = global.EG_GEAR.nbtItems
  return Object.keys(gear).some(tag => gear[tag].item === id)
}

// The letter of a stack, or ''. Asked for every slot of every frame.
function tsOf(stack) {
  if (stack.isEmpty()) return ''
  const id = String(stack.getId())
  if (tsKnown[id] !== undefined) return tsKnown[id]
  if (id === TS_GUN) return tsFound(global.EG_GEAR.gunOf(stack))
  if (id === TS_BOOK) return stack.nbt && stack.nbt.contains(TS_ISSUED) ? 'd' : ''
  const entry = global.EG_GEAR.items[id]
  if (entry && entry.form || tsTagged(id)) return tsFound(global.EG_GEAR.gearOf(stack))
  tsKnown[id] = entry ? tsLetter(entry.chapter) : tsPlain(id)
  return tsKnown[id]
}

function tsFrame(graphics, stack, x, y) {
  const letter = tsOf(stack)
  if (letter === '') return
  const step = Math.floor(Date.now() / TS_STEP) % 8
  const pose = graphics.pose()
  pose.pushPose()
  pose.translate(x - 1, y - 1, 200)          // over the item, under what the mouse carries
  pose.scale(0.5, 0.5, 1)
  TS_RENDER.enableBlend()
  graphics.blit(TS_PICTURES[letter], 0, 0, 0, 36 * step, 36, 36, 36, 288)
  pose.popPose()
}

function tsScreen(screen, graphics) {
  screen.getMenu().slots.forEach(slot => { if (slot.isActive()) tsFrame(graphics, slot.getItem(), slot.x, slot.y) })
}

function tsHotbar(graphics) {
  const mc = TS_MC.getInstance()
  if (!mc.player || mc.options.hideGui || !global.EG_GEAR) return
  const left = Math.floor(mc.getWindow().getGuiScaledWidth() / 2) - 88
  const top = mc.getWindow().getGuiScaledHeight() - 19
  for (let i = 0; i < 9; i++) tsFrame(graphics, mc.player.getInventory().getItem(i), left + i * 20, top)
}

function tsTry(draw) {
  if (tsBroken) return
  try {
    draw()
  } catch (e) {
    tsBroken = true
    console.error('[eg_tier_slots] off: ' + e)
  }
}

global.EG_TIER_SLOTS = (screen, graphics) => tsTry(() => tsScreen(screen, graphics))
global.EG_TIER_HOTBAR = graphics => tsTry(() => tsHotbar(graphics))
