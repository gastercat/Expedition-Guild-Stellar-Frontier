// Expedition Guild: what the old master forges at the counter
//
// The forging quests of Chapters 3 to 6 were buttons in the quest book. Now the
// book keeps one quest for each step of the story and the forging is done here
// (Project Maintainer, 2026-12-25): choose a piece, see what it takes and what of
// it is in the bag, have it made. Only what the player's class can use is listed.
//
// - The prices are taken by what took them before: the functions in
//   data/egsf/functions/forge and vqDo (eg_vanguard_forms_quests.js). They check
//   again, take all or nothing and say what is missing. What stands here under
//   `ways` is only shown: change a price in both places.
// - Whoever has something made gets the entity tag eg.forged.<key>. The quests in
//   the book wait for it with a gamestage task, so they tick themselves off for
//   the whole team (see eg_classes.js for the tags).
//
// - Where an old piece is handed in for a better one, it is done at the upgrade
//   altar (Project Maintainer, 2026-12-28): from Chapter 3 on, `altar` below. The
//   master still lists it and what it takes, and makes what starts from nothing.
//   The Gunner's guns of Chapters 1 to 4 are handed out and nothing is taken
//   back for them. That is on purpose (Project Maintainer, same day).
// - The altar has the same window as a counter, without a person: it lists what
//   the player has the old piece for. eg_upgrade_altar.js shows the making of it.
//
// eg_guild_npc.js calls foRows, foClick, foBack, foHead and foPages for the
// counter of the forge. talk.pick: 'orders' (all of them), 'order:<key>' (one).
//
// Sources: as eg_guild_npc.js and eg_class_desk.js.

const FO_COUNTER = 'egsf:guild_counter_forge'
const FO_ALTAR = 'egsf:guild_upgrade_altar'
const FO_ROW = 1600                     // opens the list
const FO_MAKE = 1601
const FO_ORDER = 1610                   // + the place in FO_ORDERS
const FO_MATERIAL = 1690                // a line that only shows
const FO_TAG = 'eg.forged.'
const FO_GUN = 'tacz:modern_kinetic_gun'

function foGun(gun) {
  return [FO_GUN, `{GunId:"${gun}"}`]
}

// What is needed: { any: [[id, tag]], count, name }. Without a name the client
// writes the item's own. weapon: the transforming weapon, in whatever form. keep:
// only looked at, worn counts too.
const FO_WEAPON = { weapon: true, any: [['egsf:triform_sword', '']], count: 1, name: '變形神兵' }
// The guns the guild hands out since 2026-12-27 first, then those it gave before: old saves still hold them.
const FO_CH4_GUN = { any: [foGun('egsf:vigil'), foGun('tacz:m16a4')], count: 1, name: '公會制式 · 步槍（舊的 M16A4 也收）' }
const FO_CH5_GUN = { any: [foGun('egsf:equipoise'), foGun('tacz:svd'), foGun('tacz:sks_tactical'), foGun('tacz:scar_mk20')], count: 1, name: '公會制式 · 狙擊槍（舊的 SVD、SKS、SCAR 也收）' }
const FO_ASSAULT = { any: [foGun('egsf:thunder_assault')], count: 1, name: '紫電 · 步槍（換線）' }
const FO_MARKSMAN = { any: [foGun('egsf:thunder_marksman')], count: 1, name: '紫電 · 狙擊槍（換線）' }
const FO_BOW = { any: [['iceandfire:dragonbone_bow', '{CustomModelData:1,EgGear:"thunder_bow"}']], count: 1, name: '紫電 · 弓（換線）' }

function foOf(id, count) {
  return { any: [[id, '']], count: count, name: '' }
}

function foKept(id) {
  return { any: [[id, '']], count: 1, name: '', keep: true }
}

const FO_FIRE = 'iceandfire:dragonsteel_fire_ingot'
const FO_ICE = 'iceandfire:dragonsteel_ice_ingot'
const FO_THUNDER = 'iceandfire:dragonsteel_lightning_ingot'
const FO_BONE = 'iceandfire:dragonbone'

// key: of the tag. after: the quest that opens it. job: of VQ_JOBS, else run, else
// quest: a hidden one of stolen_arms.snbt that holds the materials and the piece.
// ways: the materials, the first way that can be paid is the one that is taken;
// the old piece stands first. altar: made there, not at the counter.
const FO_ORDERS = [
  { altar: 1, key: 'ch3', chapter: '第 3 章', of: 'vanguard', name: '鱗粉淬鍊', icon: ['egsf:triform_greatsword', '{EgTier:"D"}'], after: '3C00000000000001', job: 'ch3',
    tip: '把 Naga 的鱗粉抹進變形神兵的接縫，砍起來重得多。附魔、詞綴和寶石都會留著。', ways: [[FO_WEAPON, foOf('twilightforest:naga_scale', 4)]] },
  { altar: 1, key: 'staff_ch3', chapter: '第 3 章', of: 'arcanist', name: '星律 D', icon: ['egsf:star_law_staff', ''], after: '3A00000000000023', run: 'ch3_star_law',
    tip: '法術強度一樣 +10%，另外詠唱時間和冷卻都 -10%，連發的時候差很多。', ways: [[foOf('egsf:daystar_staff', 1), foOf('minecraft:gold_ingot', 2)]] },
  { altar: 1, key: 'staff_ch4', chapter: '第 4 章', of: 'arcanist', name: '星律 · 炎 D★', icon: ['egsf:fire_law_staff', ''], after: '4A00000000000023', run: 'ch4_fire_law',
    tip: '火線。火系法術強度 +15%、法術強度 +5%、詠唱時間 -10%。要帶著或穿著火系法袍的胸甲，胸甲不會收走。之後兩章的法杖都從這根打上去。', ways: [[foOf('egsf:star_law_staff', 1), foOf('invmod:rift_flux', 4), foKept('irons_spellbooks:pyromancer_chestplate')]] },
  { altar: 1, key: 'staff_ch4', chapter: '第 4 章', of: 'arcanist', name: '星律 · 霜 D★', icon: ['egsf:ice_law_staff', ''], after: '4A00000000000023', run: 'ch4_ice_law',
    tip: '冰線。冰系法術強度 +15%、法術強度 +5%、法力回復 +25%。要帶著或穿著冰系法袍的胸甲，胸甲不會收走。之後兩章的法杖都從這根打上去。', ways: [[foOf('egsf:star_law_staff', 1), foOf('invmod:rift_flux', 4), foKept('irons_spellbooks:cryomancer_chestplate')]] },
  { altar: 1, key: 'staff_ch4', chapter: '第 4 章', of: 'arcanist', name: '星律 · 雷 D★', icon: ['egsf:thunder_law_staff', ''], after: '4A00000000000023', run: 'ch4_thunder_law',
    tip: '雷線。雷系法術強度 +15%、法術強度 +5%、冷卻 -10%。要帶著或穿著雷系法袍的胸甲，胸甲不會收走。之後兩章的法杖都從這根打上去。', ways: [[foOf('egsf:star_law_staff', 1), foOf('invmod:rift_flux', 4), foKept('irons_spellbooks:electromancer_chestplate')]] },
  { altar: 1, key: 'ch4', chapter: '第 4 章', of: 'vanguard', name: '裂隙灌注', icon: ['egsf:triform_twin', '{EgTier:"D"}'], after: '4D00000000000001', job: 'ch4',
    tip: '傷害往上跳一大截，還會多一種型態：晨昏，一金一紫的雙劍。', ways: [[FO_WEAPON, foOf('invmod:rift_flux', 4)]] },
  { altar: 1, key: 'ch5', chapter: '第 5 章', of: 'vanguard', name: '屠龍重鍛', icon: ['egsf:triform_greatsword', '{EgTier:"D"}'], after: '5A00000000000025', job: 'ch5',
    tip: '整把拆開、灌滿裂隙通量再裝回去，專門對付龍鱗。', ways: [[FO_WEAPON, foOf('invmod:rift_flux', 6)]] },
  { altar: 1, key: 'ch5_dragon', chapter: '第 5 章', of: 'vanguard', name: '燎原', icon: ['egsf:triform_chain', '{EgTier:"C"}'], after: '222D5CC7873F2922', job: 'ch5_dragon',
    tip: '龍骨串成的鎖鏈刃，砍到什麼，什麼就著火。武器升到 C 級，另外送一台變形配置台。', ways: [[FO_WEAPON, foOf(FO_BONE, 8)]] },
  { altar: 1, key: 'ch5_dragon', chapter: '第 5 章', of: 'gunner', name: '貫日 C', icon: foGun('egsf:corona_decree'), after: '222D5CC7873F2922', run: 'ch5_corona_decree',
    tip: '公會的第一把全自動步槍。每分鐘 550 發，一發 17 點、無視一半護甲，打中的東西會燒 4 秒。槍上的寶石會退回來。', ways: [[FO_CH5_GUN, foOf(FO_BONE, 8)]] },
  { altar: 1, key: 'ch5_dragon', chapter: '第 5 章', of: 'arcanist', name: '星律 · 炎 C', icon: ['egsf:corona_judgment', ''], after: '222D5CC7873F2922', run: 'ch5_corona_judgment',
    tip: '火線。法術強度 +12%、火系法術強度 +15%，詠唱時間和冷卻各 -10%。走別條線想換過來，先去軍需處補一根星律 · 炎。', ways: [[foOf('egsf:fire_law_staff', 1), foOf(FO_BONE, 8)]] },
  { altar: 1, key: 'ch5_dragon', chapter: '第 5 章', of: 'arcanist', name: '星律 · 霜 C', icon: ['egsf:corona_ice_staff', ''], after: '222D5CC7873F2922', run: 'ch5_corona_ice',
    tip: '冰線。法術強度 +12%、冰系法術強度 +15%，詠唱時間和冷卻各 -10%。走別條線想換過來，先去軍需處補一根星律 · 霜。', ways: [[foOf('egsf:ice_law_staff', 1), foOf(FO_BONE, 8)]] },
  { altar: 1, key: 'ch5_dragon', chapter: '第 5 章', of: 'arcanist', name: '星律 · 雷 C', icon: ['egsf:corona_thunder_staff', ''], after: '222D5CC7873F2922', run: 'ch5_corona_thunder',
    tip: '雷線。法術強度 +12%、雷系法術強度 +15%，詠唱時間和冷卻各 -10%。走別條線想換過來，先去軍需處補一根星律 · 雷。', ways: [[foOf('egsf:thunder_law_staff', 1), foOf(FO_BONE, 8)]] },
  { key: 'arms_ch5', chapter: '失竊軍械', of: 'vanguard', name: '殘月', icon: ['egsf:triform_scythe', '{EgTier:"C"}'], after: '5D00000000000001', job: 'ch5_scythe',
    tip: '鐮刀。每砍中一次就留一個印記，最多五個，右鍵收割一次引爆，還會幫你回血。專門對付血厚的。', ways: [[foOf('egsf:soulfire_ember', 4)]] },
  { key: 'arms_ch5', chapter: '失竊軍械', of: 'gunner', after: '5D00000000000001', quest: '5B00000000030000' },
  { key: 'arms_ch5', chapter: '失竊軍械', of: 'arcanist', after: '5D00000000000001', quest: '5B00000000070000' },
  { altar: 1, key: 'ch6', chapter: '第 6 章', of: 'vanguard', name: '星焰', icon: ['egsf:triform_banner', '{EgTier:"C"}'], after: '6D10000000000005', job: 'ch6',
    tip: '戰旗槍。插旗後 15 格內的隊友傷害更高、受傷更少，還會慢慢回血。打好之後就刻得上前鋒的星紋。', ways: [[FO_WEAPON, foOf(FO_FIRE, 2)]] },
  { altar: 1, key: 'ch6', chapter: '第 6 章', of: 'gunner', name: '紫電 · 步槍 C★', icon: foGun('egsf:thunder_assault'), after: '6D1000000000000B', run: 'ch6_thunder_assault',
    tip: '全自動，傷害 18、射速 600、彈匣 25 發，每 8 秒放一道連鎖閃電。貫日不收。從另外兩條線換過來只要 1 錠。',
    ways: [[FO_CH4_GUN, foOf(FO_THUNDER, 2)], [FO_MARKSMAN, foOf(FO_THUNDER, 1)], [FO_BOW, foOf(FO_THUNDER, 1)]] },
  { altar: 1, key: 'ch6', chapter: '第 6 章', of: 'gunner', name: '紫電 · 狙擊槍 C★', icon: foGun('egsf:thunder_marksman'), after: '6D1000000000000B', run: 'ch6_thunder_marksman',
    tip: '半自動狙擊，一發 32 傷害、彈匣 6 發，打天上飛的傷害再 ×1.5。從另外兩條線換過來只要 1 錠。',
    ways: [[FO_CH5_GUN, foOf(FO_THUNDER, 2)], [FO_ASSAULT, foOf(FO_THUNDER, 1)], [FO_BOW, foOf(FO_THUNDER, 1)]] },
  { altar: 1, key: 'ch6', chapter: '第 6 章', of: 'gunner', name: '紫電 · 弓 C★', icon: FO_BOW.any[0], after: '6D1000000000000B', run: 'ch6_thunder_bow',
    tip: '重弓，力量 IV、無限，拉滿的傷害是普通弓的 6 倍，拿著走路慢 15%。會收走背包裡第一把弓或十字弓，附魔過的先收好。換線只要 1 錠。',
    ways: [[{ any: [['minecraft:bow', ''], ['minecraft:crossbow', '']], count: 1, name: '弓或十字弓' }, foOf(FO_THUNDER, 2)], [FO_ASSAULT, foOf(FO_THUNDER, 1)], [FO_MARKSMAN, foOf(FO_THUNDER, 1)]] },
  { altar: 1, key: 'ch6', chapter: '第 6 章', of: 'arcanist', name: '星律 · 炎 C★', icon: ['egsf:starfall_staff', ''], after: '6D10000000000008', run: 'ch6_starfall',
    tip: '火線。法術強度 +18%、火系法術強度 +20%，詠唱和冷卻各 -12%。', ways: [[foOf('egsf:corona_judgment', 1), foOf(FO_ICE, 2)]] },
  { altar: 1, key: 'ch6', chapter: '第 6 章', of: 'arcanist', name: '星律 · 霜 C★', icon: ['egsf:ice_dragonsteel_staff', ''], after: '6D10000000000008', run: 'ch6_ice_staff',
    tip: '冰線。法術強度 +18%、冰系法術強度 +20%，詠唱和冷卻各 -12%。用法術書施法時會炸開一圈冰霜波。', ways: [[foOf('egsf:corona_ice_staff', 1), foOf(FO_ICE, 2)]] },
  { altar: 1, key: 'ch6', chapter: '第 6 章', of: 'arcanist', name: '星律 · 雷 C★', icon: ['egsf:moonprayer_staff', ''], after: '6D10000000000008', run: 'ch6_moonprayer',
    tip: '雷線，也顧隊友。法術強度 +18%，雷系和神聖系法術強度各 +10%，詠唱和冷卻各 -12%。', ways: [[foOf('egsf:corona_thunder_staff', 1), foOf(FO_ICE, 2)]] },
  { key: 'arms_ch6', chapter: '失竊軍械', of: 'vanguard', name: '落日', icon: ['egsf:triform_crossbow', '{EgTier:"C"}'], after: '6D10000000000015', job: 'ch6_crossbow',
    tip: '重弩，射爆裂箭。右鍵瞄準，R 換彈，不吃子彈。箭匣在軍需處換。它沒有耐久，要先變回別的型態才能修。', ways: [[foOf('egsf:prowler_feeder', 4), foOf('cataclysm:lava_power_cell', 8)]] },
  { key: 'arms_ch6', chapter: '失竊軍械', of: 'gunner', after: '6D10000000000015', quest: '5B00000000040000' },
  { key: 'arms_ch6', chapter: '失竊軍械', of: 'arcanist', after: '6D10000000000015', quest: '5B00000000080000' },
  { key: 'dragon_soul_boots', chapter: '第 6 章', of: '', name: '曜星龍魂靴', icon: ['egsf:dragon_soul_boots', ''], after: '6D10000000000008', run: 'ch6_dragon_soul_boots',
    tip: '三個職業都能穿。穿滿四件受到的傷害少 15%，再照職業加成。弄丟了可以再打。', ways: [[foOf(FO_FIRE, 1), foOf(FO_ICE, 1)]] },
  { key: 'dragon_soul_leggings', chapter: '第 6 章', of: '', name: '曜星龍魂護腿', icon: ['egsf:dragon_soul_leggings', ''], after: '6D1000000000000B', run: 'ch6_dragon_soul_leggings',
    tip: '剛打好的前十分鐘不要碰門把。穿滿四件才有套裝效果。', ways: [[foOf(FO_FIRE, 1), foOf(FO_THUNDER, 1)]] },
  { key: 'dragon_soul_helmet', chapter: '第 6 章', of: '', name: '曜星龍魂盔', icon: ['egsf:dragon_soul_helmet', ''], after: '6D10000000000011', run: 'ch6_dragon_soul_helmet',
    tip: '左邊那道火要焰魔的才燒得出來。焰魔一次掉 3 個焰魔錠，隊友可以分。', ways: [[foOf(FO_ICE, 1), foOf(FO_THUNDER, 1), foOf('cataclysm:ignitium_ingot', 1)]] },
  { key: 'dragon_soul_chestplate', chapter: '第 6 章', of: '', name: '曜星龍魂鎧', icon: ['egsf:dragon_soul_chestplate', ''], after: '6D10000000000013', run: 'ch6_dragon_soul_chestplate',
    tip: '胸口那顆星亮起來，就代表它認得你的職業了。動力熔岩電池是獄髓巨獸掉的。', ways: [[foOf(FO_FIRE, 1), foOf(FO_ICE, 1), foOf(FO_THUNDER, 1), foOf('cataclysm:lava_power_cell', 4)]] },
  { key: 'engraving', chapter: '第 6 章', of: 'any', name: '拼星紋', icon: ['egsf:engraving_shard', ''], after: '6D10000000000015', run: 'engraving_exchange',
    tip: '拼成一枚自己職業的星紋，兩種裡隨機一種，不能指定。', ways: [[foOf('egsf:engraving_shard', 25)]] }
]
const FO_DONE = ['「……好了。拿穩。」', '「趁熱揮兩下，我聽。」', '「行。這一件，我放心讓你帶出去。」']
// The weapon's steps (VQ_JOBS) and the tag each stands for, for who had them before.
const FO_STEPS = [[4, 'ch3'], [5, 'ch4'], [6, 'ch5'], [7, 'ch5_dragon'], [8, 'ch6']]
const FO_FORMS = [['scythe', 'arms_ch5'], ['crossbow', 'arms_ch6']]
// The staffs of Chapters 3 and 4 were quests until 2026-12-28. Those quests are
// kept in class_issue.snbt, hidden: Rei still hands out what they earned.
const FO_STAFFS = [['3A00000000000025', 'staff_ch3'], ['4A00000000000063', 'staff_ch4'], ['4A00000000000064', 'staff_ch4'], ['4A00000000000065', 'staff_ch4']]
const FO_NOT_HERE = '「交舊換新的，現在都在儀式台上做。材料我列給你，帶過去就好。台子在任務書第 3 章領。」'

// An order that is kept in a quest gets its name, look and materials from there.
function foFull(order) {
  if (!order.quest || order.ways) return order
  const quest = npcQuest(order.quest)
  return Object.assign({}, order, { name: String(quest.getRawTitle()), icon: npcStepIcon(quest), tip: npcTip(quest), ways: [adPrice(quest).map(price => foOf(price[0], price[1]))] })
}

// ---- what is in the bag
function foIs(stack, kind) {
  if (stack.isEmpty() || String(stack.id) !== kind[0]) return false
  const asked = kind[1].match(/(GunId|EgGear):"([^"]+)"/)
  return !asked || (!!stack.nbt && String(stack.nbt.getString(asked[1])) === asked[2])
}

// The bag and the hotbar, not the other hand: that is where the prices are taken from.
function foHave(player, need) {
  if (need.weapon) return vgWeapon(player) ? 1 : 0
  const inventory = player.getInventory()
  const slots = need.keep ? inventory.getContainerSize() : 36
  let count = 0
  for (let i = 0; i < slots; i++) {
    if (need.any.some(kind => foIs(inventory.getItem(i), kind))) count += inventory.getItem(i).getCount()
  }
  return count
}

function foPaid(player, way) {
  return way.every(need => foHave(player, need) >= need.count)
}

// The way that can be paid, else the one whose old piece is there, else the first.
function foWay(player, order) {
  return order.ways.filter(way => foPaid(player, way))[0] || order.ways.filter(way => foHave(player, way[0]) > 0)[0] || order.ways[0]
}

// ---- which orders
// A weapon is raised once; what one learned is known from the forms.
function foOver(player, order) {
  const job = order.job ? VQ_JOBS[order.job] : null
  if (!job || (job.learn || []).some(form => !vqKnows(player, form))) return false
  if (!job.step) return true
  const stack = vgWeapon(player)
  return (stack ? vgStep(stack) : vqReached(player)) >= job.step
}

function foFor(player, order) {
  const now = cdNow(player)
  return !order.of || (!!now && (order.of === 'any' || order.of === now.id))
}

function foMay(player, data, order) {
  return foFor(player, order) && data.isCompleted(npcQuest(order.after)) && !foOver(player, order)
}

// Does the player carry the old piece?
function foBrings(player, order) {
  return order.ways.some(way => foHave(player, way[0]) > 0)
}

// At the altar: what the old pieces in the bag can become, else all of it.
function foOnAltar(player, data) {
  const all = foOpen(player, data).filter(entry => entry.order.altar)
  const brought = all.filter(entry => foBrings(player, entry.order))
  return brought.length > 0 ? brought : all
}

function foListed(player, talk, data) {
  return talk.kind === FO_ALTAR ? foOnAltar(player, data) : foOpen(player, data)
}

// Made here, or at the other place?
function foHere(talk, order) {
  return !!order.altar === (talk.kind === FO_ALTAR)
}

// [{ order, index }]: what can be paid now, then the rest, the newest chapter first.
function foOpen(player, data) {
  const open = FO_ORDERS.map((order, index) => ({ order: order, index: index })).filter(entry => foMay(player, data, entry.order))
    .map(entry => ({ order: foFull(entry.order), index: entry.index })).reverse()
  const ready = open.filter(entry => foPaid(player, foWay(player, entry.order)))
  return ready.concat(open.filter(entry => ready.indexOf(entry) < 0))
}

// ---- what the window lists
function foPage(talk) {
  return talk.kind === FO_ALTAR || (talk.kind === FO_COUNTER && talk.pick.indexOf('order') === 0)
}

// The altar's first page: there is nowhere to go back to.
function foFirst(talk) {
  return talk.kind === FO_ALTAR && !foNow(talk)
}

function foHead(player, talk, data) {
  if (talk.kind === FO_ALTAR) return foListed(player, talk, data)      // only asked whether there is anything
  if (talk.kind !== FO_COUNTER) return []
  const open = foOpen(player, data)
  const ready = open.filter(entry => foPaid(player, foWay(player, entry.order))).length
  return open.length > 0 ? [cdRow(FO_ROW, '打造', 'minecraft:anvil', ready > 0 ? `${ready} 件材料齊了` : `${open.length} 件可以打`, { errand: 1, have: ready > 0 ? 1 : 0, tip: '你的職業現在能打、能強化的東西。點進去看材料還差什麼。' })] : []
}

function foOrderRow(player, talk, entry) {
  const order = entry.order
  const short = foWay(player, order).filter(need => foHave(player, need) < need.count).length
  return cdRow(FO_ORDER + entry.index, order.name, order.icon[0], `${order.chapter}　${short > 0 ? `還差 ${short} 樣` : foHere(talk, order) ? '材料齊了' : '材料齊了，到儀式台'}`, { tag: order.icon[1], tip: order.tip, have: short > 0 ? 0 : 1 })
}

function foNow(talk) {
  const at = Number(talk.pick.slice(6))
  return talk.pick.indexOf('order:') === 0 && FO_ORDERS[at] ? foFull(FO_ORDERS[at]) : null
}

function foOrderRows(player, talk, order) {
  const way = foWay(player, order)
  const ready = foPaid(player, way)
  const here = foHere(talk, order)
  const verb = order.altar ? '升級' : '打造'
  return [cdRow(FO_MAKE, ready && here ? `${verb}：${order.name}` : order.name, order.icon[0], '', { line: 1, errand: 1, tag: order.icon[1], tip: order.tip, side: !here ? '到儀式台' : ready ? order.altar ? '開始' : '開打' : '材料不夠', have: ready ? 1 : 0 })]
    .concat(way.map(need => {
      const kind = need.any.filter(one => foHave(player, { any: [one] }) > 0)[0] || need.any[0]
      const have = foHave(player, need)
      return cdRow(FO_MATERIAL, need.name, kind[0], '', { line: 1, tag: kind[1], side: need.keep ? have > 0 ? '帶著了' : '要帶著' : `${have} / ${need.count}`, have: have >= need.count ? 1 : 0 })
    }))
}

function foRows(player, talk, data) {
  const order = foNow(talk)
  return order ? foOrderRows(player, talk, order) : foListed(player, talk, data).map(entry => foOrderRow(player, talk, entry))
}

// For the book: a line that only shows is no link.
function foPages(player, head, talk, data) {
  if (!foNow(talk)) return cdPages(player, head, talk, data, foRows(player, talk, data))
  return [[''].concat(head, [npcText('\n'), npcLink('▶ 返回', 'home', '回到上一層')], foRows(player, talk, data).reduce((all, row) => all.concat([npcText('\n'),
    row.index === FO_MAKE ? npcLink(`▶ ${row.name}`, `give ${row.index}`, row.tip) : row.name ? npcText(`　${row.name}`) : npcText('　', { extra: [{ translate: String(Item.of(row.icon).getDescriptionId()) }] }),
    npcText(` ${row.side}`, { color: row.have ? 'dark_green' : 'dark_gray' })]), []))]
}

// ---- a click
function foSaid(text, face) {
  return { text: text, face: face || '' }
}

function foClick(player, talk, index) {
  const data = npcData(player)
  if (talk.kind !== FO_COUNTER && talk.kind !== FO_ALTAR) return null
  if (index === FO_MATERIAL) return foSaid('「那是材料，不是鈴。按上面那一列。」')
  if (index === FO_MAKE) return foMake(player, talk, data, foNow(talk))
  if (index === FO_ROW) {
    talk.pick = 'orders'
    return foSaid('「現在能打的都在這。先看材料，再開口。」')
  }
  const order = FO_ORDERS[index - FO_ORDER]
  if (!order || !foMay(player, data, order)) return null
  talk.pick = 'order:' + (index - FO_ORDER)
  if (talk.kind === FO_ALTAR) return foSaid(foPaid(player, foWay(player, foFull(order))) ? '材料都認得。按下「升級」就開始，開始了就停不下來。' : '星盤轉了半圈又停住。還有東西沒帶齊。')
  if (order.altar) return foSaid(FO_NOT_HERE)
  return foSaid(foPaid(player, foWay(player, foFull(order))) ? '「材料對了。要打就按下去，打下去就不能反悔。」' : '「還差幾樣。湊齊再來，爐子不會跑。」')
}

function foMake(player, talk, data, order) {
  if (!order || !foMay(player, data, order)) return null
  if (!foHere(talk, order)) return foSaid(FO_NOT_HERE)
  if (order.altar) return foRaise(player, talk, order)
  if (!foPaid(player, foWay(player, order))) return foSaid('「材料不夠，我不敲空氣。」')
  if (!foRun(player, order)) return foSaid('「……不對。東西你先收著，我再看一次圖。」')
  cdRun(player, `tag @s add ${FO_TAG}${order.key}`)
  talk.pick = foOpen(player, data).length > 0 ? 'orders' : ''
  return foSaid(FO_DONE[Math.floor(Math.random() * FO_DONE.length)], 'listen')
}

// On the altar. All is settled before anything is shown, so nobody loses a thing
// by leaving early.
function foRaise(player, talk, order) {
  const way = foWay(player, order)
  if (!foPaid(player, way)) return foSaid('星盤轉了半圈又停住。還有東西沒帶齊。')
  const before = foOldPiece(player, way[0])
  const wait = uaWait(player, talk.key, order)
  if (!foRun(player, order, wait)) return foSaid('光閃了一下就熄了，東西都還在。再試一次。')
  cdRun(player, `tag @s add ${FO_TAG}${order.key}`)
  talk.pick = ''
  uaPerform(player, talk.key, order, before, way, wait)      // eg_upgrade_altar.js
  return foSaid('完成了。東西在你的背包裡。')
}

// [id, tag] of what lies on the altar at first.
function foOldPiece(player, need) {
  if (need.weapon) return foLook(vgWeapon(player))
  const inventory = player.getInventory()
  for (let i = 0; i < 36; i++) {
    if (need.any.some(kind => foIs(inventory.getItem(i), kind))) return foLook(inventory.getItem(i))
  }
  return need.any[0]
}

function foLook(stack) {
  return [String(stack.getId()), stack.nbt ? String(stack.nbt) : '']
}

// Whether it was made. wait: ticks until it may be announced.
function foRun(player, order, wait) {
  if (order.job) return vqDo(player, order.job, wait) === 1
  if (order.quest) return foGive(player, order)
  cdRun(player, 'scoreboard players set @s eg_qm_ok 0')
  cdRun(player, `function egsf:forge/${order.run}`)
  if (player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} if score @s eg_qm_ok matches 1..`) === 0) return false
  if (!order.altar) cdRun(player, 'playsound minecraft:block.anvil.use player @s ~ ~ ~ 0.6 0.9')
  return true
}

// Counted again, then taken: all or nothing.
function foGive(player, order) {
  if (!order.ways[0].every(need => ccCount(player, need.any[0][0]) >= need.count)) return false
  order.ways[0].forEach(need => ccTake(player, need.any[0][0], need.count))
  npcQuest(order.quest).getRewards().toArray().forEach(reward => reward.claim(player, false))
  cdRun(player, 'playsound minecraft:block.anvil.use player @s ~ ~ ~ 0.6 0.9')
  return true
}

function foBack(talk) {
  if (!foPage(talk)) return false
  talk.pick = foNow(talk) && talk.kind === FO_COUNTER ? 'orders' : ''
  return true
}

// Who had the weapon raised or the staff changed in the book before gets the quests ticked off too.
function foRemember(player) {
  const reached = vqReached(player)
  FO_STEPS.filter(step => reached >= step[0]).concat(FO_FORMS.filter(form => vqKnows(player, form[0])), foStaffs(player)).forEach(step => { if (!player.getTags().contains(FO_TAG + step[1])) player.addTag(FO_TAG + step[1]) })
}

function foStaffs(player) {
  const now = cdNow(player)
  const data = npcData(player)
  return now && now.id === 'arcanist' ? FO_STAFFS.filter(staff => data.isCompleted(npcQuest(staff[0]))) : []
}

PlayerEvents.loggedIn(event => npcGuard('forged', () => foRemember(event.player)))
