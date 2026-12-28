// Expedition Guild: Rei's desk for classes
//
// Signing up for a class, changing it and being handed the gear of the class
// quests (Project Maintainer, 2026-12-25). These were rewards in the quest book,
// where a finished quest pays the whole team: a Vanguard could take what the
// Gunner's quest had earned. FTB Quests asks for the class only of whoever does
// the quest, so here it is asked of whoever is handed the gear.
//
// - The team still does the class quests in the book. What they earn lies in the
//   hidden chapter class_issue.snbt, one quest for each: it depends on the quest
//   that earns it and on NEVER (scripts/build_contracts.py), so it is never seen,
//   never done, and no button of the book pays it out.
// - Who had what is kept by FTB Quests, per player and reward. The rewards kept
//   the ids they had in the book: what was taken there before counts as taken.
// - The class itself stays with the functions egsf:class/register and
//   egsf:class/switch, which hand out the starter kit once and take the fee.
//
// eg_guild_npc.js calls cdRows, cdClick, cdBack, cdHello and cdPages for the
// counter of the reception. talk.pick is the page that is open: '' (the first),
// 'class' (the three cards), 'sure:<class>', 'kits', 'kit:<quest>' (pick one).
//
// Sources: as eg_guild_npc.js. TeamData#isRewardClaimed, claimReward (marks and
// claims, does not ask whether the quest is done), StageTask#writeData 'stage':
// ftb-quests-forge-2001.4.22, javap. Entity tags as in eg_classes.js.

const CD_ROW = 1300                     // the rows of this desk start here, after CC_ROW
const CD_KITS_ROW = 1301
const CD_CARD = 1310                    // + the class
const CD_SIGN = 1320                    // + the class
const CD_KIT = 1400                     // + the place in the chapter, so a second click never means the next one
const CD_PICK = 1500                    // + the place in the reward table
const CD_COUNTER = 'egsf:guild_counter_reception'
const CD_NOTICE = '1A00000000000001'    // Ch1, the notice that brings the counter
const CD_QUEST = '1A00000000000060'     // Ch1, signing up
const CD_CHAPTER = '400000000000000C'   // class_issue.snbt
const CD_WEAPON = '4F00000000000400'    // the transforming weapon
const CD_HIDER = '4F00000000000320'
const CD_FEE = ['invmod:rift_flux', 8]  // data/egsf/functions/class/switch/pay

// bring: only looked at, as the book did. role, gift: one line of a card. kit: only
// for who signs up, a change of class brings none.
const CD_CLASSES = [
  { id: 'vanguard', name: '前鋒', icon: 'minecraft:shield', bring: [['minecraft:shield', 1]], asks: '一面盾牌',
    role: '站最前面，替大家挨打', gift: '血厚、護甲高、不容易被撞退',
    kit: '起始裝備：鐵胸甲、戰號角、試驗假人，登記完再從「職業配給」領武器。', tip: '按 X 就是戰吼，附近的怪全部轉頭找你，還能幫隊友回點血。公會階級越高，你越耐打。' },
  { id: 'gunner', name: '銃士', icon: 'minecraft:crossbow', bring: [['minecraft:bow', 1], ['minecraft:arrow', 16]], asks: '一把弓和 16 支箭',
    role: '保持距離，打得又遠又準', gift: '跑得快，箭也比較痛',
    kit: '起始裝備：手槍「啟程」、9mm 子彈 60 發、十字弓、32 支箭、試驗假人。', tip: '舉槍瞄準同一隻怪一下子，牠就被標記，全隊打起來都更痛。' },
  { id: 'arcanist', name: '奧術師', icon: 'irons_spellbooks:copper_spell_book', bring: [['minecraft:book', 1], ['minecraft:lapis_lazuli', 4]], asks: '一本書和 4 個青金石',
    role: '施法、治療、拖慢敵人', gift: '法力多，回得也快',
    kit: '起始裝備：法杖「初光」、初學者日誌，治療、遲緩、魔法飛彈捲軸各一張，試驗假人。', tip: '捲軸要自己在法術抄寫台裝進書裡。讓大家活著回來，就靠你了。' }
]

function cdNow(player) {
  return CD_CLASSES.filter(job => player.stages.has('eg.class.' + job.id))[0] || null
}

// Has signed up before: from then on it is a change, with a fee.
function cdSigned(player) {
  return player.getTags().contains('eg.class.registered')
}

function cdFree(player) {
  return !player.getTags().contains('eg.class.trial_used') && !player.getTags().contains('eg.class.trial_over')
}

function cdHas(player, needs) {
  return needs.every(need => ccCount(player, need[0]) >= need[1])      // eg_clockwork_core.js
}

function cdSaid(text, face) {
  return { text: text, face: face || '' }
}

function cdRow(index, name, icon, note, extra) {
  return Object.assign({ index: index, name: name, icon: icon, tag: '', note: note, tip: '', need: 1, have: 1, done: false, wait: 0, pay: [] }, extra || {})
}

// ---- the gear
// The quest that earns it and the class it is for, read from the quest file.
function cdSource(kit) {
  return kit.streamDependencies().toArray().filter(before => String(before.getCodeString()) !== CD_HIDER)[0]
}

function cdClassOf(quest) {
  return quest.getTasks().toArray().reduce((found, task) => {
    const tag = new NPC_TAGS()
    task.writeData(tag)
    const stage = String(tag.getString('stage')).match(/^eg\.class\.(vanguard|gunner|arcanist)$/)
    return stage ? stage[1] : found
  }, '')
}

function cdChapterKits() {
  const chapter = NPC_TEAMS.INSTANCE.getAllChapters().toArray().filter(c => String(c.getCodeString()) === CD_CHAPTER)[0]
  return chapter ? npcSorted(chapter.getQuests()) : []
}

function cdLeft(player, data, kit) {
  return kit.getRewards().toArray().filter(reward => !data.isRewardClaimed(player.getUuid(), reward))
}

// Earned by the team, for this player's class, and not all handed out yet.
function cdMayHave(player, data, kit) {
  const source = cdSource(kit)
  const job = cdNow(player)
  // everybody has one weapon: who got theirs from the book before is not offered another
  if (String(kit.getCodeString()) === CD_WEAPON && vqKnows(player, 'sword')) return false
  return !!job && !!source && data.isCompleted(source) && cdClassOf(source) === job.id && cdLeft(player, data, kit).length > 0
}

// [{ kit, index }]
function cdKits(player, data) {
  return cdChapterKits().map((kit, index) => ({ kit: kit, index: index })).filter(entry => cdMayHave(player, data, entry.kit))
}

// What still has to be picked, or null.
function cdChoice(player, data, kit) {
  return cdLeft(player, data, kit).filter(reward => String(reward.getType().getTypeId()) === 'ftbquests:choice')[0] || null
}

function cdPicks(choice) {
  return choice.getTable().getWeightedRewards().toArray().map(entry => entry.getReward())
}

function cdHand(player, data, kit, picked) {
  const choice = cdChoice(player, data, kit)
  // marked first: claimReward gives nothing for a choice (see npcChoice). Without
  // the toasts (false): one for every piece, they cover the window.
  cdLeft(player, data, kit).forEach(reward => data.claimReward(player, reward, false))
  if (choice && picked && data.isRewardClaimed(player.getUuid(), choice)) picked.claim(player, false)
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound minecraft:entity.item.pickup player @s ~ ~ ~ 0.7 0.9`)
}

// ---- what the window lists
function cdPage(talk) {
  return talk.kind === CD_COUNTER && /^(class|sure:|kits|kit:)/.test(talk.pick)
}

function cdOpen(talk, data) {
  return talk.kind === CD_COUNTER && data.isCompleted(npcQuest(CD_NOTICE))
}

// Above everything else on the first page.
function cdHead(player, talk, data) {
  if (!cdOpen(talk, data)) return []
  if (!cdSigned(player)) return [cdRow(CD_ROW, '職業登記', 'minecraft:writable_book', '點一下看三張登記表', { errand: 1, tip: '前鋒、銃士、奧術師選一個。登記之後才有起始裝備和職業加成。' })]
  const kits = cdKits(player, data).length
  return kits > 0 ? [cdRow(CD_KITS_ROW, '職業配給', 'minecraft:barrel', `${kits} 份可以領`, { errand: 1, tip: '你們隊伍完成的職業任務，裝備都放在這裡。只發你現在的職業，每人一份。' })] : []
}

// And below it.
function cdTail(player, talk, data) {
  if (!cdOpen(talk, data) || !cdSigned(player)) return []
  const job = cdNow(player)
  return [cdRow(CD_ROW, '轉職申請', 'minecraft:writable_book', job ? `現在是${job.name}` : '點一下挑職業', { tip: `起始裝備不會再發，但新職業已經賺到的配給可以領。${cdFree(player) ? '打倒 Naga 之前，可以免費換一次。' : '手續費 8 個裂隙通量。'}` })]
}

function cdCards(player) {
  const job = cdNow(player)
  const signed = cdSigned(player)
  return CD_CLASSES.map((one, i) => {
    const mine = !!job && one.id === job.id
    return cdRow(CD_CARD + i, one.name, one.icon, one.role, {
      card: 1, more: mine ? '你現在的職業' : signed ? one.gift : `帶${one.asks}來登記`, tip: (signed ? '' : one.kit) + one.tip, errand: mine ? 1 : 0,
      have: !signed && cdHas(player, one.bring) ? 1 : 0
    })
  })
}

function cdSureRows(player, talk) {
  const at = CD_CLASSES.findIndex(one => talk.pick === 'sure:' + one.id)
  const change = cdSigned(player)
  const fee = change && !cdFree(player)
  return [cdRow(CD_SIGN + at, `${change ? '確定轉職' : '確定登記'}：${CD_CLASSES[at].name}`, CD_CLASSES[at].icon, change ? fee ? '按下去就收手續費' : '這次免費' : '起始裝備只發這一次', {
    errand: 1, tip: (change ? '' : CD_CLASSES[at].kit) + CD_CLASSES[at].tip, pay: fee ? [CD_FEE] : []
  })]
}

function cdKitRow(entry) {
  const icon = npcStepIcon(entry.kit)
  const chapter = String(cdSource(entry.kit).getChapter().getRawTitle()).split('：')[0]
  return cdRow(CD_KIT + entry.index, String(entry.kit.getRawTitle()), icon[0], `${chapter}　點一下領`, { tag: icon[1], tip: npcTip(entry.kit) })
}

function cdPickRows(player, talk, data) {
  const kit = npcQuest(talk.pick.slice(4))
  const choice = cdMayHave(player, data, kit) ? cdChoice(player, data, kit) : null
  return choice ? cdPicks(choice).map((reward, i) => Object.assign(npcPickRow(kit, reward, CD_PICK + i), String(reward.getRawTitle()) ? { name: String(reward.getRawTitle()) } : {})) : []
}

function cdRows(player, talk, data) {
  if (talk.pick === 'class') return cdCards(player)
  if (talk.pick === 'kits') return cdKits(player, data).map(cdKitRow)
  return talk.pick.indexOf('sure:') === 0 ? cdSureRows(player, talk) : cdPickRows(player, talk, data)
}

// The same as links, for the book when the window does not open.
function cdLinks(rows) {
  return rows.reduce((all, row) => all.concat([npcText('\n\n'), npcLink(`▶ ${row.name || row.icon}`, `give ${row.index}`, row.tip || row.note)]), [])
}

function cdPages(player, head, talk, data, rows) {
  const pages = [[''].concat(head, [npcText('\n'), npcLink('▶ 返回', 'home', '回到上一層')], cdLinks(rows.slice(0, 3)))]
  for (let i = 3; i < rows.length; i += 6) pages.push([''].concat(cdLinks(rows.slice(i, i + 6))))
  return pages
}

// ---- a click: what Rei says
function cdClick(player, talk, index) {
  const data = npcData(player)
  if (!cdOpen(talk, data)) return null
  if (index >= CD_PICK) return cdPickClick(player, talk, data, index - CD_PICK)
  if (index >= CD_KIT) return cdKitClick(player, talk, data, index - CD_KIT)
  if (index >= CD_SIGN) return cdSign(player, talk, CD_CLASSES[index - CD_SIGN])
  if (index >= CD_CARD) return cdCardClick(player, talk, CD_CLASSES[index - CD_CARD])
  talk.pick = index === CD_KITS_ROW ? 'kits' : 'class'
  if (index === CD_KITS_ROW) return cdSaid('「這些是你的份，我都分好了。點一下就給你。」')
  return cdSaid(cdSigned(player) ? '「想換職業？可以的。以前的紀錄，我都會幫你留著。」' : '「三張登記表，選一張就好。滑鼠移過去，細節我寫在旁邊了。」')
}

function cdCardClick(player, talk, job) {
  if (!job || talk.pick !== 'class') return null
  if (cdNow(player) === job) return cdSaid(`「你已經是${job.name}了呀。名字我寫得很清楚。」`)
  if (!cdSigned(player) && !cdHas(player, job.bring)) return cdSaid(`「登記${job.name}要帶${job.asks}來。我只看一眼，不收走。」`)
  talk.pick = 'sure:' + job.id
  if (!cdSigned(player)) return cdSaid(`「${job.name}，對嗎？起始裝備只發一次，想清楚再簽。不急。」`)
  return cdSaid(cdFree(player) ? `「改成${job.name}，對嗎？還在試用期，這次不收錢。」` : `「改成${job.name}，對嗎？手續費是 8 個裂隙通量。」`)
}

function cdRun(player, line) {
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run ${line}`)
}

// Only from the page that asked: a late click must not sign anything.
function cdSign(player, talk, job) {
  if (!job || talk.pick !== 'sure:' + job.id || cdNow(player) === job) return null
  const change = cdSigned(player)
  if (!change && !cdHas(player, job.bring)) return cdSaid(`「登記${job.name}要帶${job.asks}來。我只看一眼，不收走。」`)
  if (change && !cdFree(player) && !cdHas(player, [CD_FEE])) return cdSaid('「手續費要 8 個裂隙通量，你身上不夠。想幫你墊，可是軍需官會唸我。」')
  cdRun(player, `function egsf:class/${change ? 'switch' : 'register'}/${job.id}`)
  if (cdNow(player) !== job) return cdSaid('「……這張表好像沒寫進去。再試一次，好嗎？」')
  talk.pick = ''
  return cdSaid(change ? `「改好了。${job.name}的配給要是有你的份，我會列出來。」` : `「登記好了，${job.name}。……名字我寫得很大，不會弄丟的。」`)
}

function cdKitClick(player, talk, data, at) {
  const kit = cdChapterKits()[at]
  if (talk.pick !== 'kits' || !kit || !cdMayHave(player, data, kit)) return null
  if (cdChoice(player, data, kit)) {
    talk.pick = 'kit:' + String(kit.getCodeString())
    return cdSaid('「這一份要挑一個。慢慢看，選了就不能換了。」')
  }
  return cdGiven(player, talk, data, kit, null)
}

function cdPickClick(player, talk, data, at) {
  if (talk.pick.indexOf('kit:') !== 0) return null
  const kit = npcQuest(talk.pick.slice(4))
  const choice = cdMayHave(player, data, kit) ? cdChoice(player, data, kit) : null
  const picked = choice ? cdPicks(choice)[at] : null
  return picked ? cdGiven(player, talk, data, kit, picked) : null
}

function cdGiven(player, talk, data, kit, picked) {
  cdHand(player, data, kit, picked)
  const more = cdKits(player, data).length > 0
  talk.pick = more ? 'kits' : ''
  return cdSaid(more ? '「拿好，這份簽收了。還有別的，也一起帶走吧。」' : '「拿好，都簽收了。穿好再出門，天黑前要回來喔。」')
}

// One page back. Not this desk's page: false.
function cdBack(talk) {
  if (!cdPage(talk)) return false
  talk.pick = talk.pick.indexOf('sure:') === 0 ? 'class' : talk.pick.indexOf('kit:') === 0 ? 'kits' : ''
  return true
}

// Before her usual hello, until somebody has signed up.
function cdHello(player, kind) {
  if (kind !== CD_COUNTER || cdSigned(player) || !npcData(player).isCompleted(npcQuest(CD_NOTICE))) return null
  return cdSaid('「還沒登記職業吧？表我準備好了。選哪一張都可以，不急。」')
}
