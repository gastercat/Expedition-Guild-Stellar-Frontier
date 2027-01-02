// Expedition Guild: the star charts of the Stellar Rites
//
// One star is one thing laid on the table: [across, up] in blocks from the middle of the picture,
// and what it is (a name that ends in * fits all that begin so). lines: pairs of stars. base: the star whose thing becomes the result.
//
// - fits(stack): whether that base will do.
// - asks(player): why the stars do not rise for this player here, or ''. For what belongs to one class or one planet: what
//   is made of a planet's metal is joined on that planet (Project Maintainer, 2027-01-02).
// - keeps: the base is given back as well; the result is new.
// - veiled: not in JEI and not in the book until RT_WAKES; its lines are not drawn, and to those
//   who have not got the page the table does not answer.
//
// JEI knows none of these, they are no recipes. The book: patchouli_books/stellar_rites.
// Numbers and materials are proposals (2026-12-30).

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
    asks: player => !player.stages.has('eg.class.vanguard') ? '月亮沒有看你。這把刀只跟前鋒走' : String(player.level.dimension) !== MO_MOON ? '這一張要在月球上連' : !hrHas(player, HR_DOWN) ? '那塊金屬還在等它的主人。先去石圈看看' : '',
    makes: stack => rtReforged(stack, 'egsf:wangshu_forerunner')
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
