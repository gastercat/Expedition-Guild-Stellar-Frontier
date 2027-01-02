// Expedition Guild: 星紋 (star engravings), items and shared tables
//
// Project Maintainer, 2026-12-12: rare effects that change how a guild weapon
// plays, as tradeable items, so the player market has something the guild does
// not hand out. An engraving REPLACES the weapon's own triggered effect
// (Flaming Strike, Chain Lightning, Frostwave...), it never adds to it: the
// playstyle changes, the total output should not. One per weapon; EN_WEAPONS
// lists which ones.
//
// - Where they come from: the affix bounties (data/egsf/loot_tables/
//   gateway_rewards/bounty_ch5 and bounty_ch6) and 25 shards at the forge
//   (data/egsf/functions/forge/engraving_exchange).
// - Engraving a weapon and the six effects: server_scripts/eg_engravings.js.
// - The weapon line in the tooltip: client_scripts/eg_engraving_tooltip.js.
// - The weapons' own effects check global.EG_ENGRAVING.of(stack) and stand
//   down: eg_thunder_guns.js, eg_frost_staff.js
//   (server) and eg_thunder_marksman.js (startup).
//
// Rare ones (rare: true, Project Maintainer, 2026-12-13): one per class, mixed
// effects with Apprentice's Codex entities, no shard exchange. They only drop
// (data/egsf/loot_tables/engravings/rare). Effects and the server-wide notice:
// server_scripts/eg_rare_engravings.js.
//
// Each engraving has its own item id (no shared item told apart by NBT), so
// shops and the auction house can list and search them. On a weapon it is the
// string tag EgEngraving, read from String(nbt) with a regex like EgGear in
// eg_weapon_penalty.js, because CompoundTag methods are not remapped here.
//
// Textures: scripts/art/build_engravings.py. Names: kubejs/assets/egsf/lang.
// Source: StartupEvents.registry('item') as in eg_boss_medals.js.
// Names are prefixed with en because startup scripts share one scope.

// key -> cls (stage suffix), class name, name and effect line for tooltips.
const EN_LIST = {
  bloodburn: { cls: 'vanguard', who: '前鋒', name: '燃血', desc: '揮砍命中時燒掉一成的血，斬出一道血刃。血刃打中會補一點回來。' },
  gravity: { cls: 'vanguard', who: '前鋒', name: '引力', desc: '揮砍命中時在面前撕開一道裂隙，把附近的怪捲成一團。裂隙不痛。' },
  hunter: { cls: 'gunner', who: '銃士', name: '追獵', desc: '盯著同一個目標打，累積夠了就補上一支穿透的魔法箭。' },
  frostfield: { cls: 'gunner', who: '銃士', name: '寒域', desc: '命中的地方炸開一片寒霜，周圍的怪都會慢下來。幾乎沒有傷害。' },
  echo: { cls: 'arcanist', who: '奧術師', name: '迴響', desc: '用法術書施法時，腳下多一圈治癒之環，站進來的隊友會回血。' },
  triad: { cls: 'arcanist', who: '奧術師', name: '三重奏', desc: '十秒內用法術書放出三種不同的法術，就會炸開一圈加倍的霜波。' },
  higan: { cls: 'vanguard', who: '前鋒', rare: true, name: '彼岸', desc: '揮砍命中時在地上插一把妖刀，把怪吸過來連斬，斬完血光炸開。妖刀造成的傷害有一半變成你的血。' },
  volley: { cls: 'gunner', who: '銃士', rare: true, name: '齊射', desc: '打空彈匣再換彈，或用弓射中三箭，身邊就會浮出一排魔法火槍輪流開火，最後劈一道連鎖閃電。' },
  eclipse: { cls: 'arcanist', who: '奧術師', rare: true, name: '月蝕', desc: '法術書每花掉 300 法力，就放出一輪弦月。月亮炸開的地方，還會砸下一隻巨拳。' }
}
const EN_TAG = /EgEngraving:"([a-z]+)"/
const EN_GEAR_TAG = /EgGear:"([^"]+)"/
const EN_GUN_TAG = /GunId:"([^"]+)"/
// The weapons that take an engraving, by what tells them apart: the Ch6 guild
// weapons, and the two stolen arms guns (Project Maintainer, 2026-12-15). Those
// two have no effect of their own to replace, so on them it is a plain bonus.
// A new gun also needs a line in EN_GUN_KINDS (server_scripts/eg_engravings.js).
const EN_WEAPONS = {
  gear: { thunder_bow: 'gunner' },
  gun: { 'egsf:thunder_assault': 'gunner', 'egsf:thunder_marksman': 'gunner', 'egsf:hushi': 'gunner', 'egsf:mg3': 'gunner', 'egsf:dual_mac10': 'gunner' },
  item: { 'egsf:ice_dragonsteel_staff': 'arcanist', 'egsf:starfall_staff': 'arcanist', 'egsf:moonprayer_staff': 'arcanist',
    // what those of Ch6 become in Ch7: the engraving goes along (eg_stellar_rites_list.js)
    'egsf:yuheng_staff': 'arcanist', 'celestisynth:rainfall_serenity': 'gunner' }
}
// The Vanguard's transforming weapon takes one once its step is in Chapter 6
// (docs/design/11 §4). The engraving stays through every change of form and adds
// to the right-click skills: the weapon has no effect of its own to replace.
// 落日 carries it too, but a blade engraving does not answer to shots.
const EN_FORM_CHAPTER = 6
const EN_FORM_GUN = 'egsf:setting_sun'

// The chapter of a transforming weapon in any form, or 0 for anything else.
function enFormChapter(stack) {
  const gear = global.EG_GEAR
  if (!gear || !stack || stack.isEmpty()) return 0
  const entry = gear.items[String(stack.getId())]
  if (entry && entry.form) return gear.gearOf(stack).chapter
  const gun = gear.gunOf(stack)
  return gun && gun.id === EN_FORM_GUN ? gun.chapter : 0
}

// What to call those weapons in front of a player.
function enFits(cls) {
  if (cls === 'gunner') return '第 6 章公會武器，或是叛焰、轟鳴'
  return cls === 'vanguard' ? '變形神兵（要強化到第 6 章）' : '第 6 章公會武器'
}

// The class of an engravable weapon, or null for anything else.
function enWeaponClass(stack) {
  if (!stack || stack.isEmpty()) return null
  if (enFormChapter(stack) >= EN_FORM_CHAPTER) return 'vanguard'
  const byItem = EN_WEAPONS.item[String(stack.getId())]
  if (byItem) return byItem
  const nbt = stack.nbt
  if (!nbt) return null
  const text = String(nbt)
  const gear = EN_GEAR_TAG.exec(text)
  if (gear && EN_WEAPONS.gear[gear[1]]) return EN_WEAPONS.gear[gear[1]]
  const gun = EN_GUN_TAG.exec(text)
  return (gun && EN_WEAPONS.gun[gun[1]]) || null
}

// The engraving key on a weapon, or null.
function enOf(stack) {
  if (!stack || stack.isEmpty() || !stack.nbt) return null
  const match = EN_TAG.exec(String(stack.nbt))
  return match && EN_LIST[match[1]] ? match[1] : null
}

// Engravings cast Iron's spells for classes that are not Arcanists, and
// eg_weapon_penalty.js cuts those to 25%. global.EG_SPELL_EXEMPT only covers
// the cast itself; Blood Slash and Magic Arrow hit later, as projectiles. So
// the player gets a short pass for that one spell.
const enPasses = {}
function enPassKey(player, spellId) {
  return String(player.getName()) + '|' + spellId
}

global.EG_ENGRAVING = {
  list: EN_LIST,
  weaponClass: enWeaponClass,
  formChapter: enFormChapter,
  of: enOf,
  fits: enFits,
  allowSpell: (player, spellId, ms) => { enPasses[enPassKey(player, spellId)] = Date.now() + ms },
  spellAllowed: (player, spellId) => (enPasses[enPassKey(player, spellId)] || 0) > Date.now()
}

StartupEvents.registry('item', event => {
  Object.keys(EN_LIST).forEach(key => {
    const e = EN_LIST[key]
    const item = event.create('egsf:engraving_' + key)
      .rarity('epic')
      .glow(!!e.rare)
      .maxStackSize(16)
      .tooltip(Text.of({ text: e.desc, color: 'gray', italic: true }))
      .tooltip(Text.of({ text: '', extra: [{ text: e.who, color: 'aqua' }, { text: `的${enFits(e.cls)}可以刻。武器有特效的話會被取代，刻了就拆不下來。`, color: 'dark_gray' }] }))
      .tooltip(Text.of({ text: '主手拿星紋、副手拿武器，蹲下按右鍵。', color: 'yellow' }))
    if (e.cls === 'vanguard') item.tooltip(Text.of({ text: '變形神兵拿在手上按 F 不會換手：打開背包，游標指著它按 F，就會放到副手。', color: 'yellow' }))
    if (e.rare) item.tooltip(Text.of({ text: '稀有星紋：碎片拼不出來，只有第 6 章的 Boss 討伐令和詞綴懸賞會掉。', color: 'gold' }))
  })
  event.create('egsf:engraving_shard')
    .rarity('rare')
    .tooltip(Text.of({ text: '從星紋上敲下來的一角。湊滿 25 枚，鍛造部幫你拼成一枚自己職業的星紋。', color: 'gray', italic: true }))
    .tooltip(Text.of({ text: '詞綴懸賞會掉。用不到也可以拿去賣。', color: 'dark_gray' }))
})
