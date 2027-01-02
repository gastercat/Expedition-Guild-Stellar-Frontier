// Expedition Guild: the star charts of the Stellar Rites
//
// One star is one thing laid on the table: [across, up] in blocks from the middle of the picture,
// and what it is (a name that ends in * fits all that begin so, a|b fits either). lines: pairs of stars. base: the star whose thing becomes the result.
//
// - fits(stack): whether that base will do.
// - asks(player): why the stars do not rise for this player here, or ''. For what belongs to one class or one planet: what
//   is made of a planet's metal is joined on that planet (Project Maintainer, 2027-01-02).
// - keeps: the base is given back as well; the result is new.
// - also(stack): what comes back besides. learns: one more tag for who joined it, where a quest takes one chart or another.
// - veiled: not in JEI and not in the book until RT_WAKES; its lines are not drawn, and to those
//   who have not got the page the table does not answer.
//
// JEI knows none of these, they are no recipes. The book: patchouli_books/stellar_rites.
// Numbers and materials are proposals (2026-12-30).

const RT_CH6_GUNS = ['egsf:thunder_assault', 'egsf:thunder_marksman']
const RT_HUSHI = '{EgRite:"moon",GunId:"egsf:hushi",GunFireMode:"AUTO",GunCurrentAmmoCount:0,AttachmentSCOPE:{id:"tacz:attachment",Count:1b,tag:{AttachmentId:"egsf:hushi_scope",ZoomNumber:0}}}'
// the look of it: eg_rainfall.js
// Its name is written into it: the language pack ChineseBridge comes before the lang files of KubeJS.
const RT_SERENITY = '{EgRite:"moon",display:{Name:\'{"text":"","italic":false,"extra":[{"text":"弧","color":"#ECF0FF"},{"text":"矢","color":"#D9DEFF"},{"text":" ","color":"#C6CCFF"},{"text":"·","color":"#B2BAFF"},{"text":" ","color":"#9FA8FF"},{"text":"弓","color":"#8C96FF"},{"text":" B","color":"#FF4D6D"}]}\'},Unbreakable:1b,customglint:{glowing:1b,layers:[{design:"customglint:textures/glint/tide.png",colors:[I;-10690074,-4673793],speed:0.3f,interpolate:1b,scale:1.0f,simultaneous:0b},{design:"customglint:textures/glint/sparkle.png",colors:[I;-1,-8704],speed:0.3f,interpolate:1b,scale:1.0f,simultaneous:0b}]}}'

const RT_CODEX = '{EgStar:1b,EgCodex:1b,display:{Name:\'{"text":"星界法典","italic":false,"color":"aqua"}\'}}'

const RT_CHARTS = {
  bottle: {
    name: '瓶中星', base: 2,
    stars: [[-0.95, -0.6, 'minecraft:glowstone_dust'], [0.95, -0.6, 'minecraft:lapis_lazuli'], [0, 1.05, 'minecraft:glass_bottle']],
    lines: [[0, 1], [1, 2], [2, 0]],
    makes: stack => Item.of('minecraft:experience_bottle', 2)
  },
  bow: {
    name: '弓', base: 3,
    stars: [[-0.8, 1.5, 'minecraft:string'], [0.45, 1.1, 'ad_astra:desh_ingot'], [-0.8, 0, 'ad_astra:desh_ingot'], [0.95, 0, 'egsf:lunar_bow'], [0.45, -1.1, 'ad_astra:desh_ingot'], [-0.8, -1.5, 'minecraft:string'], [1.95, 0, 'minecraft:redstone']],
    lines: [[0, 1], [1, 3], [3, 4], [4, 5], [5, 2], [2, 0], [2, 3], [3, 6]],
    fits: stack => !stack.nbt || !stack.nbt.getBoolean('EgStar'),
    makes: stack => rtStarred(stack, '{"text":"月面複合弓 · 星弦","italic":false,"color":"aqua"}')
  },
  flame: {
    name: '星火', base: 6,
    stars: [[0.1, 1.75, 'irons_spellbooks:arcane_essence'], [-0.45, 0.8, 'minecraft:blaze_powder'], [-1, -0.2, 'ad_astra:desh_ingot'], [0, -1.5, 'ad_astra:desh_ingot'], [1.05, -0.3, 'ad_astra:desh_ingot'], [0.65, 0.65, 'minecraft:blaze_powder'], [0, -0.35, 'egsf:triform_*']],
    lines: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 0], [6, 0], [6, 3]],
    fits: stack => !stack.nbt || !stack.nbt.getBoolean('EgStar'),
    makes: stack => rtStarred(stack, null)
  },
  battery: {
    name: '電池', base: 5,
    stars: [[0, 1.6, 'irons_spellbooks:arcane_essence'], [-0.7, 0.95, 'minecraft:amethyst_shard'], [0.7, 0.95, 'minecraft:amethyst_shard'], [-0.7, -1.4, 'ad_astra:desh_ingot'], [0.7, -1.4, 'ad_astra:desh_ingot'], [0, -0.2, 'egsf:mana_battery']],
    lines: [[0, 1], [0, 2], [1, 3], [2, 4], [3, 4], [5, 0]],
    fits: stack => !stack.nbt || !stack.nbt.getBoolean('EgStar'),
    makes: stack => rtStarred(stack, '{"text":"星光電池","italic":false,"color":"aqua"}')
  },
  wangshu: {
    name: '望舒', base: 2, keeps: true,
    stars: [[0.85, 1.6, 'irons_spellbooks:arcane_essence'], [-0.35, 1.25, 'ad_astra:desh_ingot'], [-0.95, 0, 'egsf:triform_*'], [-0.35, -1.25, 'ad_astra:desh_ingot'], [0.85, -1.6, 'ad_astra:desh_ingot'], [0.1, -0.6, 'minecraft:amethyst_shard'], [0.1, 0.6, 'minecraft:amethyst_shard']],
    lines: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 0]],
    fits: stack => !!stack.nbt && stack.nbt.getBoolean('EgStar'),
    asks: player => !player.stages.has('eg.class.vanguard') ? '月亮沒有看你。這把刀只跟前鋒走' : String(player.level.dimension) !== MO_MOON ? '這一張要在月球上連' : !mtHas(moRead(player.getServer()), 'p') ? '線亮了一下就斷了。前哨站的電還沒接回來' : '',
    makes: stack => Item.of('egsf:wangshu', '{EgRite:"moon"}')
  },
  // the blade goes in and comes back changed, with all that was on it
  forerunner: {
    name: '先驅', base: 5,
    stars: [[0, 1.7, 'ad_astra:desh_ingot'], [-1.05, 0.55, 'ad_astra:desh_ingot'], [1.05, 0.55, 'ad_astra:desh_ingot'], [0, 0.35, 'cataclysm:witherite_block'], [0, -0.75, 'ad_astra:desh_ingot'], [0, -1.75, 'egsf:wangshu']],
    lines: [[0, 1], [1, 4], [4, 2], [2, 0], [0, 3], [3, 4], [4, 5]],
    asks: player => rtAfterHarbinger(player, 'eg.class.vanguard', '月亮沒有看你。這把刀只跟前鋒走'),
    makes: stack => rtReforged(stack, 'egsf:wangshu_forerunner')
  },
  // the Gunner's two ways after the Harbinger: one of them for each who wants it, the metal decides
  hushi: {
    name: '弧矢', base: 2,
    stars: [[-0.5, 1.7, 'ad_astra:desh_ingot'], [0.45, 1, 'minecraft:redstone_block'], [0.85, 0, 'tacz:modern_kinetic_gun'], [0.45, -1, 'minecraft:redstone_block'], [-0.5, -1.7, 'ad_astra:desh_ingot'], [-1.1, 0, 'minecraft:amethyst_shard'], [1.9, 0, 'cataclysm:witherite_block']],
    lines: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 0], [5, 2], [2, 6]],
    fits: stack => !!stack.nbt && RT_CH6_GUNS.indexOf(String(stack.nbt.getString('GunId'))) >= 0,
    asks: player => rtAfterHarbinger(player, 'eg.class.gunner', '箭沒有指著你。這把槍只跟銃士走'),
    makes: stack => rtCarried(stack, 'tacz:modern_kinetic_gun', RT_HUSHI),
    also: stack => rtTaken(stack),
    learns: 'eg.rite.gunner_ch7'
  },
  serenity: {
    name: '謐靜', base: 2,
    stars: [[-1.4, 0.5, 'ad_astra:desh_ingot'], [-0.75, 1.3, 'minecraft:amethyst_shard'], [0, 1.65, 'iceandfire:dragonbone_bow'], [0.75, 1.3, 'minecraft:amethyst_shard'], [1.4, 0.5, 'ad_astra:desh_ingot'], [-0.75, -0.5, 'minecraft:amethyst_shard'], [0, -1.4, 'cataclysm:witherite_block'], [0.75, -0.5, 'minecraft:amethyst_shard']],
    lines: [[0, 1], [1, 2], [2, 3], [3, 4], [1, 5], [2, 6], [3, 7]],
    fits: stack => !!stack.nbt && String(stack.nbt.getString('EgGear')) === 'thunder_bow',
    asks: player => rtAfterHarbinger(player, 'eg.class.gunner', '雨沒有為你下。這把弓只跟銃士走'),
    makes: stack => rtCarried(stack, 'celestisynth:rainfall_serenity', RT_SERENITY),
    learns: 'eg.rite.gunner_ch7'
  },
  // the Plough: the staff lies where the star 玉衡 is, the book on 天璣
  yuheng: {
    name: '北斗', base: 4,
    stars: [[1.75, 0.35, 'ad_astra:desh_ingot'], [1.5, -0.85, 'minecraft:amethyst_shard'], [0.4, -0.75, 'egsf:stellar_rites'], [0.1, 0.25, 'ad_astra:desh_ingot'], [-0.6, 0.75, 'egsf:starfall_staff|egsf:ice_dragonsteel_staff|egsf:moonprayer_staff'], [-1.3, 1.25, 'irons_spellbooks:arcane_essence'], [-2.05, 0.95, 'cataclysm:witherite_block']],
    lines: [[0, 1], [1, 2], [2, 3], [3, 0], [3, 4], [4, 5], [5, 6]],
    asks: player => rtAfterHarbinger(player, 'eg.class.arcanist', '北斗沒有轉向你。這一張只跟奧術師走'),
    makes: stack => rtCarried(stack, global.EG_YUHENG, '{EgRite:"moon",' + global.EG_YUHENG_TAG(global.EG_STAFF_LIGHT(stack)) + '}'),
    also: stack => [Item.of(global.EG_CODEX.book, RT_CODEX)]
  },
  waking: {
    name: '醒著的書', base: 0, veiled: true,
    stars: [[0, 0, 'egsf:stellar_rites'], [0, 1.4, 'minecraft:amethyst_shard'], [1.4, 0, 'minecraft:amethyst_shard'], [0, -1.4, 'minecraft:amethyst_shard'], [-1.4, 0, 'minecraft:amethyst_shard']],
    lines: [[0, 1], [0, 2], [0, 3], [0, 4]],
    fits: stack => !stack.nbt || !stack.nbt.getBoolean('EgStar'),
    makes: stack => rtStarred(stack, '{"text":"星界秘儀 · 初醒","italic":false,"color":"aqua"}')
  }
}

// The same thing, with all that is on it, and a star in it. name: null leaves it as it is.
function rtStarred(stack, name) {
  const made = stack.copy()
  const tag = made.getOrCreateTag()
  tag.putBoolean('EgStar', true)
  if (!name) return made
  const shown = tag.getCompound('display')
  shown.putString('Name', name)
  tag.put('display', shown)
  return made
}

// Another thing in its place: enchantments, name and where it was joined go along, the wear does not.
function rtReforged(stack, id) {
  const tag = stack.copy().getOrCreateTag()
  tag.remove('Damage')
  return Item.of(id, tag)
}

// The charts that come after the Harbinger: one class, on the moon, and only who was there when it fell.
function rtAfterHarbinger(player, stage, other) {
  if (!player.stages.has(stage)) return other
  if (String(player.level.dimension) !== MO_MOON) return '這一張要在月球上連'
  return hrHas(player, HR_DOWN) ? '' : '那塊金屬還在等它的主人。先去石圈看看'
}

// Something quite different comes out: only enchantments, gems and the 星紋 go along.
function rtCarried(stack, id, tag) {
  const made = Item.of(id, tag)
  if (stack.nbt) ['Enchantments', 'affix_data', 'EgEngraving'].forEach(key => { if (stack.nbt.contains(key)) made.nbt.put(key, stack.nbt.get(key).copy()) })
  return made
}

// The attachments of a gun, but for the scope that came with it.
function rtTaken(stack) {
  const out = []
  stack.nbt.getAllKeys().forEach(key => {
    if (!String(key).startsWith('Attachment')) return
    const one = stack.nbt.getCompound(key)
    if (!one.contains('id') || String(one.getString('id')) === 'minecraft:air' || String(one).indexOf('egsf:thunder_marksman_scope') >= 0) return
    out.push(Item.of(String(one.getString('id')), one.getCompound('tag').copy()))
  })
  return out
}
