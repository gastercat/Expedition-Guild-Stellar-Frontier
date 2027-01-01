// Expedition Guild: department heads who take contracts at their counter
//
// Design (Project Maintainer, 2026-12-23): what is done over and over belongs
// to a person, what has to be read stays in the quest book. A head stands
// behind the counter of the department (startup_scripts/eg_guild_counter.js).
// Clicking them or the counter opens a short talk with the department's open
// contracts; the book does not show them.
//
// - Contracts, shop, appraisal and reissue are done here only (Project
//   Maintainer, 2026-12-24): their quests are hidden in the book
//   but still keep the progress, the locks and the time between orders. They
//   depend on NPC_LOCK, a quest nobody ever sees and that is completed here
//   (npcUnlock). Not always_invisible: rewards in such a chapter pay themselves,
//   the quest starts over in the middle of submitTask and takes the next stack.
// - No second set of books. The contracts are read from the quest file (every
//   quest that depends on the department's notice), goods go in through
//   Task#submitTask and pay comes out through TeamData#claimReward, so prices,
//   locks and the 20 minutes between orders stay in scripts/build_contracts.py.
//   claimReward itself does not ask whether the quest is done: a repeatable
//   quest starts over once it is paid, and a second call would pay again. So
//   nothing is claimed here before isCompleted, as in FTB Quests' own
//   ClaimRewardMessage.
// - The talk is a window beside the head (client_scripts/eg_guild_talk_scene.js).
//   The client answers egsf_npc_seen when it opens; without that answer within
//   NPC_PATIENCE the talk comes as a written book instead. The book is
//   shown to that player only: the client is told its hand holds the book, to
//   open it, and what it really holds. Lines in it run /egsf_npc, which
//   everybody may use but only next to the counter whose talk is open.
// - The head is a villager without AI that cannot be hurt. The counters are the
//   truth, not the villagers: NPC_UPKEEP puts a missing one back, pulls back one
//   that was carried off and drops doubles. Only where the entities are loaded,
//   or every chunk load would add one.
//
// Sources: FTB Quests 2001.4.22 (javap): ServerQuestFile.INSTANCE,
// getOrCreateTeamData, Quest#getDependants, TeamData#canStartTasks /
// getMilliSecondsUntilRepeatable. ItemEvents.entityInteracted, BlockEvents:
// kubejs-forge-2001.6.5. ServerEvents.commandRegistry as in eg_gateways.js.
// Packets: container id -2 sets a slot of the inventory without a menu
// (ClientPacketListener#handleContainerSetSlot). Probed on a local server
// 2026-12-23. First use of a book as a screen: confirm in game.

const NPC_TAG = 'egsf_npc'
const NPC_RANGE = 6
const NPC_LOOK = 10          // ticks between looks at the nearest player
const NPC_TURN = 50          // the head turns this far from the front, or the body follows it
const NPC_DEGREES = 57.29578 // in a radian; Math.PI is undefined in this Rhino
const NPC_UPKEEP = 40
const NPC_PER_PAGE = 3      // in the book
const NPC_PATIENCE = 3000   // milliseconds
const NPC_HASTE = 600       // milliseconds between two clicks that count
const NPC_STORE = 'egsfGuildCounters'
const NPC_LOCK = '4F00000000000321'    // scripts/build_contracts.py
const NPC_BOARD = '4100000000000001'   // the first quest of the hidden contract board
const NPC_TEAMS = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
const NPC_LONG = Java.loadClass('java.lang.Long')
const NPC_CHANGE = Java.loadClass('dev.ftb.mods.ftbquests.util.ProgressChange')
const NPC_TAGS = Java.loadClass('net.minecraft.nbt.CompoundTag')
const NPC_POS = Java.loadClass('net.minecraft.core.BlockPos')
const NPC_CHUNK = Java.loadClass('net.minecraft.world.level.ChunkPos')
const NPC_SLOT_PACKET = Java.loadClass('net.minecraft.network.protocol.game.ClientboundContainerSetSlotPacket')
const NPC_BOOK_PACKET = Java.loadClass('net.minecraft.network.protocol.game.ClientboundOpenBookPacket')
const NPC_HAND = Java.loadClass('net.minecraft.world.InteractionHand')
const NPC_SIDES = { north: [0, -1, 180], south: [0, 1, 0], west: [-1, 0, 90], east: [1, 0, -90] }

// The last quest of each open chapter: the way there is what the reception shows.
const NPC_CHAPTERS = [
  ['第 0 章', '32D617E88A77E20B'], ['第 1 章', '1A0000000000001B'], ['第 2 章', '2A0000000000001D'], ['第 3 章', '3C00000000000001'],
  ['第 4 章', '4D00000000000001'], ['第 5 章', '5D00000000000001'], ['第 6 章', '6D10000000000015']
]
const NPC_STEPS = 4          // at most so many next steps

// Quests of the forge that are read in the book: [quest, the class it is for]. What
// the master makes himself is in eg_forge_orders.js.
const NPC_FORGE = [
  ['2A0000000000000C', ''], ['5A00000000000025', 'vanguard'], ['6D10000000000001', ''], ['6D10000000000004', '']
]

// The guild's supply lines and stores, in the same form, for the warehouse.
const NPC_STORES = [
  ['31550D7DB56FA83C', ''], ['4F00000000000360', ''], ['1A00000000000015', ''], ['4F00000000000361', ''], ['4F00000000000362', ''], ['2A00000000000021', ''], ['2A00000000000065', ''], ['2A00000000000026', ''], ['2A00000000000029', ''], ['2A0000000000002D', ''], ['0200000000007000', ''],
  ['4A00000000000032', ''], ['4A00000000000033', ''], ['4A00000000000043', ''], ['4A00000000000067', ''], ['4A00000000000068', ''], ['4A00000000000069', ''], ['4A0000000000006A', ''], ['4F00000000000363', ''], ['4F00000000000364', ''],
  ['5A00000000000028', '']
]
// Where to go, for the guide.
const NPC_TRAILS = [
  ['0E00000000000030', ''], ['63CCDEBF567E4DB9', ''], ['2A00000000000018', ''], ['6E00000000000306', ''], ['3E0000000000000B', ''], ['3E0000000000000E', ''],
  ['3B00000000000001', ''], ['3B00000000000002', ''], ['3B00000000000003', ''], ['4A00000000000044', ''], ['4A00000000000060', '']
]
const NPC_LISTS = { altar: [], astral: [], forge: NPC_FORGE, stores: NPC_STORES, trails: NPC_TRAILS }

// The shelf of the shop that sells the standard issue again: [chapter, quest].
const NPC_REISSUE = [
  ['第 1 章', '1A00000000000030'], ['第 2 章', '2A00000000000054'], ['第 3 章', '3A00000000000026'], ['第 4 章', '4A00000000000066'], ['第 5 章', '5A00000000000035'], ['第 6 章', '6D10000000000017']
]

// notice: the department's notice on the contract board; facility: moving in.
// closed: what is said before that; both only where there is a room to move
// into. The contracts may ask for goods or for kills. steps: takes nothing,
// shows quests instead, 'story' or one of NPC_LISTS. shop: sells; the first quest
// of the shop's chapter. A line of talk may be
// { text, face }: the face is for the figure (client_scripts/eg_guild_figures.js).
// nobody: no person stands there. ask: what the button for a talk says.
const NPC_STAFF = {
  // docs/design/13_EGSF_Story.md §3. The pencil line belongs to Ch0 and is not
  // said again here. The villager's name picks the figure. quest: only once that one is done.
  'egsf:guild_counter_reception': {
    name: '澪', title: '櫃台・澪', profession: 'minecraft:librarian', color: '#6C4FA0', steps: 'story',
    hello: ['「歡迎回來，今天也辛苦了。」', '「等我一下，先把這行寫完……好了，請說。」', '「接下來是這個。慢慢來，不趕。」'],
    done: '「目前沒有急著要辦的事。難得，去坐一下吧。」',
    talk: [
      { lines: ['「時間到我就下班，絕對不加班。……好吧，今天例外。」',
        '「天黑前要回來喔。以前有個人，每次都說『再一下就好』。」',
        '「這支鉛筆？用很久了。換新的反而寫不順。」'] },
      { stage: 'eg.chapter.3.first_hunt', lines: ['「Naga 的報告我看完了。你們在那邊，有沒有聽到什麼……沒有？沒有就好。」'] },
      { stage: 'eg.chapter.4.first_defense', lines: [{ text: '「那塊鐵片你還帶著？……收好它。別壓在枕頭底下睡。」', face: 'pale' },
        '「那天的茶涼了，我又泡了一杯。結果也忘了喝。」'] },
      { stage: 'eg.chapter.5.calamity_foreshadowing', lines: ['「最近不太好睡。不是因為龍，是太安靜的時候，我會不小心開始數拍子。」'] },
      { stage: 'eg.chapter.6.mid_gear', lines: ['「那扇門我現在都開著。鑰匙不用收了，反正也沒什麼好鎖的。」',
        '「下次回來，先來櫃台報到，好嗎？再晚都可以。」'] }
    ]
  },
  'egsf:guild_counter_engineering': {
    name: '晴楓', title: '工程部長・晴楓', profession: 'minecraft:toolsmith', color: '#B5622B',
    notice: '4100000000000007', facility: '4500000000000003',
    closed: '「工坊還沒驗收，我這裡不能收貨。先到任務書的「後勤設施」把進駐辦好。」',
    hello: ['「小心扳手，剛上油。」', '「有零件？放桌上就好。」', '「機器在轉，你先說，我聽得到。」'],
    thanks: '「尺寸都對。你比我們的學徒可靠。」',
    // the last stage somebody has decides how far the talk goes
    talk: [
      { lines: ['「有人問我為什麼不用魔法。魔法壞了要找院長，齒輪壞了找我就好。」',
        '「舊倉庫那扇門我看過，鎖不難開。櫃台叫我別碰，語氣不太像在開玩笑。」',
        '「水車先求會轉，再求好看。人也差不多。」'] },
      { stage: 'eg.chapter.4.first_defense', lines: [{ text: '「燃燒室底下那張算式，我帶回家看了三個晚上。寫的人不是工程師，是硬學的。看得出來很急。」', face: 'serious' }] },
      { stage: 'eg.chapter.5.calamity_foreshadowing', lines: [{ text: '「第二張算式也接得上。這個人想把很重的東西，推到很高的地方。」', face: 'serious' },
        '「我問櫃台那是誰寫的，櫃台說要關門了。才下午兩點。」'] },
      { stage: 'eg.chapter.6.mid_gear', lines: [{ text: '「那間房間我進去過了。桌上那具東西我不敢拆，先讓我把算式看完。」', face: 'serious' }] },
      { stage: 'eg.outpost.seiin', lines: [{ text: '「她那支天線？我裝的，只能收。……太空服的無線電？那個只傳得到隔壁山頭。」', face: 'serious' }] }
    ]
  },
  'egsf:guild_counter_kitchen': {
    name: '深雪', title: '炊事長・深雪', profession: 'minecraft:butcher', color: '#B5562F',
    notice: '4100000000000002', facility: '4500000000000002',
    closed: '「廚房還沒好，我連鍋子都沒地方放！先到任務書的「後勤設施」把進駐辦好，我馬上開伙。」',
    hello: ['「來啦！手洗了沒？」', '「湯在滾，你先說，我聽得到！」', '「帳我算得很清楚喔。……大概。」'],
    thanks: '「好香！錢拿去，一毛都不少你的。」',
    talk: [
      { lines: ['「不賒帳！……沒帶錢？那這碗算試吃。下不為例喔，跟上次一樣。」',
        { text: '「圍裙上這隻是我自己縫的。不是魚，是鯨魚！每個人都說是魚！」', face: 'puff' },
        '「白飯我都多煮一碗。總有人說不餓，過一下又回來添。」'] },
      { stage: 'eg.chapter.3.first_hunt', lines: [{ text: '「打 Naga 之前有沒有吃飯？……就知道沒有！下次不准空著肚子出門。」', face: 'puff' }] },
      { stage: 'eg.chapter.4.first_defense', lines: ['「守城那晚我把大鍋搬到門口了。怪有沒有進來我不知道，湯一滴都沒灑。」'] },
      { stage: 'eg.chapter.5.calamity_foreshadowing', lines: ['「日誌第 9 天那排菜，我看了好多遍。每天去看三次……換成我也會。」',
        '「你們在野外找到的那些菜，長得好整齊。野菜才不會自己排隊。」',
        // where the cat of eg_soul_lantern.js is to be found
        '「守夜班以前每天半夜都來要一條魚，也不說是給誰吃的。」'] },
      // the garden of eg_hidden_stories.js, once her own errand is done
      { quest: '4E00000000010301', lines: ['「他們的據點，旁邊是一扇歪掉的門。那排菜應該也種在那裡吧？三種排在一起，一定很漂亮。」'] },
      { stage: 'eg.chapter.6.mid_gear', lines: ['「你們要去更遠的地方對吧？便當我先想好了，幾個人去，就裝幾份。」',
        { text: '「盒子要還我。……我是說，要自己拿回來還。」', face: 'puff' }] }
    ]
  },
  'egsf:guild_counter_forge': {
    name: '鐵山', title: '老師傅・鐵山', profession: 'minecraft:weaponsmith', color: '#7A5540', steps: 'forge',
    hello: ['「嗯。要打什麼，自己看。」', '「別站太近，火星不認人。」', '「等我敲完這一下。……說吧。」'],
    done: '「現在沒有要打的。手上那把先用，鈍了再來。」',
    talk: [
      { lines: ['「這把多長？……我知道。我在考你。」',
        '「鐵不會騙人。敲下去是什麼聲音，就是什麼鐵。」',
        '「字寫大一點。不是我看不清楚，是你們寫得太醜。」'] },
      { stage: 'eg.chapter.3.first_hunt', lines: [{ text: '「揮兩下，我聽。……行，沒有雜音。」', face: 'listen' }] },
      { stage: 'eg.chapter.4.first_defense', lines: ['「灌過裂隙通量的鐵，火的顏色不對。我沒跟學徒說，怕他們不敢站爐邊。」'] },
      { stage: 'eg.chapter.5.calamity_foreshadowing', lines: [{ text: '「坐在龍心下面不是怕冷。你也閉上眼睛聽。……那個拍子，不像龍。」', face: 'listen' },
        '「圖是七年前的，不用拿給我看。尺寸我記得，誰嫌太重我也記得。」'] },
      { stage: 'eg.chapter.6.mid_gear', lines: [{ text: '「三顆一起停的那一下，我也聽見了。……爐子別熄，今晚我坐這裡。」', face: 'listen' }] }
    ]
  },
  // The next four have no pronoun yet: only 你, 我 and the title.
  'egsf:guild_counter_arcane': {
    name: '燈花', title: '奧術院院長・燈花', profession: 'minecraft:cleric', color: '#C05A1E',
    notice: '410000000000000B', facility: '4500000000000004',
    closed: '「抄寫室還沒整理好，我的筆記現在放在地上。先到任務書的「後勤設施」把進駐辦好，拜託。」',
    hello: ['「請進。小心腳邊，那疊是有順序的。……曾經有。」', '「你說得完全正確。……抱歉，口頭禪。請說。」', '「稍等，我把這一句寫完。好，現在專心聽你說。」'],
    thanks: '「品質很好。我會記在報告裡，而且這次會記得寫是誰送來的。」',
    talk: [
      { lines: ['「手上的墨水？洗得掉。只是洗完又會有，所以我決定跟它和平共處。」',
        '「有人說我解釋得太長。這件事我可以分三點說明。」',
        '「不確定的事，我會說不確定。這比背咒語難多了。」'] },
      { stage: 'eg.chapter.3.first_hunt', lines: [{ text: '「學徒說一個晚上就翻得出來。三個字，我陪著坐到天亮。……其中一個，怎麼查都不對。」', face: 'stuck' }] },
      { stage: 'eg.chapter.4.first_defense', lines: [{ text: '「進度很好。嗯，非常好。……好吧，還是同一個字。別跟櫃台說。」', face: 'stuck' }] },
      { stage: 'eg.chapter.5.calamity_foreshadowing', lines: ['「我把錯的翻法也全留著。哪天有人接著查，至少不用再錯一次。」',
        '「學徒說不然用猜的。可以，但是旁邊要寫上『猜的』。」'] },
      { stage: 'eg.chapter.6.mid_gear', lines: [{ text: '「法典整本翻完了，沒有。……沒關係，世上總有一本我還沒讀過的。」', face: 'stuck' }] }
    ]
  },
  'egsf:guild_counter_hunt': {
    name: '朔夜', title: '討伐課長・朔夜', profession: 'minecraft:fletcher', color: '#A02A3E',
    notice: '4100000000000073',
    hello: ['「來得正好！外面有東西要打，你有手，對吧？」', '「懸賞都在這，挑一張。挑兩張也行！」', '「今天誰欠揍？啊，不是說你。」'],
    thanks: '「漂亮！錢拿去。下次叫我，我也想打。」',
    talk: [
      { lines: [{ text: '「臉上這道？小傷啦。……別碰！會痛！」', face: 'ouch' },
        '「夜班永遠缺人。薪水不高，但是殭屍很多，這是福利。」',
        '「翅膀是髮飾。飛不起來，我從鐘塔上試過了。」'] },
      { stage: 'eg.chapter.3.first_hunt', lines: [{ text: '「Naga 的尾巴我也挨過。一樣，小傷。躺了兩個禮拜的小傷。」', face: 'ouch' }] },
      { stage: 'eg.chapter.4.first_defense', lines: ['「守城那晚你們沒有一個人先跑。我在公會看過很多次先跑的。……今天我請客。」'] },
      { stage: 'eg.chapter.5.calamity_foreshadowing', lines: ['「龍都敢打了，還來接殭屍的單？好，我喜歡，不挑工作。」',
        '「最近的怪很怪。不是往人這邊跑，是全往同一個方向看。」'] },
      { stage: 'eg.chapter.6.mid_gear', lines: ['「再遠的地方，討伐課一樣收單。記得活著回來領錢，我不寄的。」'] }
    ]
  },
  'egsf:guild_counter_appraisal': {
    name: '紫晶', title: '遺物鑑定師・紫晶', profession: 'minecraft:cartographer', color: '#7A58B0',
    notice: '7E00000000000001',
    hello: ['「……請慢慢放。桌子是新的。」', '「有獎章？一次一枚，我需要時間。」', '「燈不要動。水晶也不要動。你可以動。」'],
    thanks: '「鑑定完畢。請拿好，出了這扇門就不能退了。」',
    talk: [
      { lines: ['「大家說我很神祕。其實我只是不敢說話太大聲，架子會晃。」',
        { text: '「戴手套不是講究。是上次……沒事，那個花瓶本來就是兩半。」', face: 'careful' },
        '「旁邊這團藍色的？自己跟來的。很有禮貌，但什麼問題都想回答。」'] },
      { stage: 'eg.chapter.3.first_hunt', lines: ['「那塊鐵片我只看了一眼就還給你們了。有些東西，還是不要鑑定得太清楚。」'] },
      { stage: 'eg.chapter.4.first_defense', lines: [{ text: '「裂隙關上那天，架子上的東西全都在抖。我抱住最貴的那一件，抱了一整晚。」', face: 'careful' }] },
      { stage: 'eg.chapter.5.calamity_foreshadowing', lines: ['「龍心還燙的時候別拿來。……也不要問我怎麼知道會燒穿桌子。」'] },
      { stage: 'eg.chapter.6.mid_gear', lines: ['「你們帶回來的東西，我一件都沒有弄丟過。……掉在地上的，不算弄丟。」'] }
    ]
  },
  // On the night shift until the arms are stolen (after Ch5), then on days: 13 §6.
  'egsf:guild_counter_warehouse': {
    name: '眠雲', title: '倉庫管理員・眠雲', profession: 'minecraft:mason', color: '#6B4FB0', steps: 'stores',
    hello: ['「……嗯？喔，歡迎。我沒睡，我在盤點。」', '「東西都在。應該。你要找哪一箱？」', '「先說好，鐵不在我這。每個人都問我鐵放哪。」'],
    done: '「現在沒有要蓋的，架上也滿了。……那我可以瞇一下嗎？」',
    talk: [
      { lines: [{ text: '「我的作息跟別人相反。現在對我來說，是半夜兩點。」', face: 'yawn' },
        '「提燈白天也點著，習慣了。倉庫最裡面，白天也是黑的。」',
        '「箱子要貼標籤。上次有一箱寫『不要開』，大家都開了。」'] },
      { quest: '4F00000000000361', lines: ['「那台會自己找東西的櫃子？喔，好用。……以前一天被問四十次鐵在哪，今天只有三次。」'] },
      { stage: 'eg.chapter.4.first_defense', lines: ['「他們說要請村民當倉管，還有雞。……雞也行？那我算什麼？」'] },
      { stage: 'eg.chapter.5.calamity_foreshadowing', lines: ['「那天晚上真的有人敲門。三下，停一下，再三下。沒有人信我。」',
        { text: '「調來白天班了。大家說是為我好。……可是白天好亮。」', face: 'yawn' }] },
      // the knock of eg_hidden_stories.js
      { quest: '4E00000000080201', lines: ['「它最近不敲倉庫了。改敲放公共箱的那一間，都是半夜。……我這次不會去開。你也不要。」'] },
      { quest: '4F00000000000364', lines: [{ text: '「半夜會自己打包、自己寄出去。我第一次看到的時候，以為又是那個……算了，你當我沒說。」', face: 'yawn' }] },
      { stage: 'eg.chapter.6.mid_gear', lines: ['「最裡面那扇門開了以後，倉庫變得好安靜。我反而睡不著了。」'] }
    ]
  },
  'egsf:guild_counter_armory': {
    name: '常磐', title: '槍匠・常磐', profession: 'minecraft:fletcher', color: '#3E6B41',
    notice: '410000000000000F', facility: '4500000000000005',
    closed: '「軍械庫還沒好。沒有地方掛的槍，我不收，也不修。先到任務書的「後勤設施」辦進駐。」',
    hello: ['「……嗯。放在布上。」', '「彈殼對齊了再給我。謝謝。」', '「說吧。我手在忙，耳朵沒有。」'],
    thanks: '「數量對，品質也對。……收好了。」',
    talk: [
      { lines: ['「一排十二顆。少一顆，我今天晚上睡不著。」',
        { text: '「準星偏了半格。……不是你的手，是槍。給我五分鐘。」', face: 'aim' },
        '「公會的槍都有名字。你可以不記得，但是別叫它『這把』。」'] },
      { stage: 'eg.chapter.5.calamity_foreshadowing', lines: ['「被搶走的那批，每一把我都擦過。……找到的時候，麻煩輕一點拿。」',
        { text: '「追回來的槍，膛線裡都是灰。不像有人用過，像有人在聽。」', face: 'aim' }] },
      { stage: 'eg.chapter.6.mid_gear', lines: ['「龍骨做的槍托，我試了三次。第三次它終於不咬人了。」'] }
    ]
  },
  'egsf:guild_counter_quartermaster': {
    name: '千鑰', title: '軍需官・千鑰', profession: 'minecraft:librarian', color: '#7E2B38', shop: '4100000000000017',
    hello: ['「軍需處。先看價目，再掏錢。」', '「請排隊。……只有你也要排。」', '「帳上寫得很清楚，不二價。」'],
    done: '「還沒有能賣你的東西。先把本部驗收辦完。」',
    thanks: '「銀貨兩訖。收據我留著，你不會留的。」',
    talk: [
      { lines: ['「鑰匙一共三十一把。你手上那把不是我的，我會知道。」',
        { text: '「六份補給沒有結案？……盤點誤差。每個月都是同樣六份，誤差得很準時。」', face: 'worry' },
        '「不打折。上次打折，討伐課長把整排藥水都搬走了。」'] },
      { stage: 'eg.chapter.4.first_defense', lines: ['「守城那晚用掉的火把，我沒有要你們還。只是記下來。」'] },
      { stage: 'eg.chapter.6.mid_gear', lines: [{ text: '「這六張單子，紙都黃了。……要是哪天有人來簽收，我還認得字跡。」', face: 'worry' }] }
    ]
  },
  'egsf:guild_counter_exploration': {
    name: '遠歌', title: '嚮導・遠歌', profession: 'minecraft:cartographer', color: '#B4781C', steps: 'trails',
    hello: ['「剛回來！……還是正要出門？都行，你說！」', '「靴子的泥等一下再擦。先看地圖！」', '「要去哪？我都去過。大部分啦。」'],
    done: '「附近都走過了。等公會貼新的討伐令，我們再出門！」',
    talk: [
      { lines: ['「迷路的時候往高處走。還是迷路，就說你在勘查。」',
        { text: '「少一頁？喔，那個……印壞了。真的，每一本都印壞了，很巧吧？」', face: 'oops' },
        '「Waystone 記得先摸一下。走路回來很浪漫，走第三次就不浪漫了。」'] },
      { stage: 'eg.chapter.3.first_hunt', lines: ['「庭院那根柱子我畫進地圖了。旁邊寫什麼好？……先寫『不要靠』。」'] },
      { stage: 'eg.chapter.5.calamity_foreshadowing', lines: ['「火龍飛過來的方向，我量了三次。牠不是在找吃的，牠是直直往這裡來的。」'] },
      { stage: 'eg.chapter.6.mid_gear', lines: [{ text: '「地圖畫到邊了。再過去是……上面。上面我還沒去過，先說好。」', face: 'oops' }] }
    ]
  }
}

// The astral bureau (Ch7). What this counter does is in eg_astral_desk.js.
NPC_STAFF['egsf:guild_counter_astral'] = {
  name: '星音', title: '監聽員・星音', profession: 'minecraft:cartographer', color: '#1F7A85', steps: 'astral',
  hello: ['「……七、八。啊，抱歉。請說，我聽得到。」', '「這裡是星界局。椅子有三張，都沒有人坐，你選。」', '「小聲一點也沒關係。我習慣了。」'],
  done: '「還沒輪到你們上去。我先幫你們聽著。」',
  talk: [
    { lines: [{ text: '「天線只收，不發。規定是這樣。所以它說『在回話』的時候，我也想知道，是在回誰。」', face: 'heard' },
      '「耳機只戴一邊。另一邊要留著聽你們說話，不然會被念。」',
      '「紙帶上是點跟線，不是花紋。……深雪問過我可不可以拿去包便當。」'] },
    { stage: 'eg.gate.astral_license_preapproved', lines: ['「執照隨身帶著。弄丟了可以補，不用寫報告。……想寫也可以，我這裡紙很多。」',
      { text: '「第一次有人從我這裡出發。我把音量調大一點，這樣聽得比較久。」', face: 'smile' }] },
    { stage: 'eg.system.astral_units', lines: [{ text: '「從那裡看得到這裡嗎？……很藍？等一下，我記下來。」', face: 'smile' },
      '「你們到的那天，我一整天沒有換紙帶。怕換的時候剛好漏掉。」'] }
  ]
}

// The same listener, once up in the outpost on the moon (eg_orrery.js), and what listens there
// without a word. Lines: docs/design/12 §3 "C 級的台詞".
NPC_STAFF['egsf:guild_counter_astral_moon'] = {
  name: '星音', title: '監聽員・星音', profession: 'minecraft:cartographer', color: '#1F7A85', steps: 'astral',
  hello: ['「……七、八。啊，抱歉。請說，我聽得到。」', '「小聲一點也沒關係。我習慣了。」'],
  talk: [
    { lines: ['「耳機只戴一邊。另一邊要留著聽你們說話，不然會被念。」',
      { text: '「我也覺得奇怪，同樣的天線，別人戴上去都只有雜音。為什麼是我聽得到？」', face: 'heard' },
      { text: '「昨天晚上它停了一下，像是在等人接話。……我沒有接。規定是只收，不發。」', face: 'heard' }] }
  ]
}
NPC_STAFF['egsf:orrery_seat'] = {
  name: '星象儀', color: '#1F7A85', steps: 'astral', nobody: true, ask: '底座的字',
  hello: ['「喀噠、喀噠。」'], talk: []
}

// The upgrade altar: the same window, but nobody behind it. Its rows are in
// eg_forge_orders.js.
NPC_STAFF['egsf:guild_upgrade_altar'] = {
  name: '升級儀式台', color: '#7A3FC8', steps: 'altar', nobody: true, ask: '說明',
  hello: ['星盤慢慢轉過來，停在你手上那件裝備的方向。', '台邊夾著老師傅的紙條：「舊的放上來，材料擺旁邊。剩下的它自己會做。」'],
  done: '星盤轉了一圈，沒有停下來。現在沒有能升級的東西。',
  talk: [{ lines: ['老師傅的紙條：「這裡只收舊的，換新的。從頭打的東西，還是來找我。」',
    '老師傅的紙條：「變形神兵上面的附魔、詞綴、寶石都會留著。法杖和槍是換一把新的，寶石會退給你，附魔不會跟過去。」',
    '老師傅的紙條：「急著走，就按住蹲下再按升級。它會省掉那些亮的。」'] }]
}

const npcSeen = {}           // counter key -> the villager's uuid
const npcTalks = {}          // player uuid -> { key, kind, turn, book, seen }
let npcLogged = {}

function npcGuard(label, action) {
  try {
    return action()
  } catch (e) {
    if (!npcLogged[label]) console.error(`[eg_guild_npc] ${label}: ${e}`)
    npcLogged[label] = true
    return null
  }
}

// Squared distance. The three-number distanceToSqr and moveTo do not resolve
// from a script.
function npcFar(entity, x, y, z) {
  return Math.pow(entity.getX() - x, 2) + Math.pow(entity.getY() - y, 2) + Math.pow(entity.getZ() - z, 2)
}

// The quest progress of the player's team. By id: getOrCreateTeamData(player)
// is ambiguous to Rhino. FTBTeamsAPI is declared in eg_gateways.js.
function npcData(player) {
  const team = FTBTeamsAPI.api().getManager().getTeamForPlayer(player)
  return NPC_TEAMS.INSTANCE.getOrCreateTeamData(team.isPresent() ? team.get().getId() : player.getUuid())
}

// ---- the counters: "dimension|x|y|z" -> block id, saved with the world
function npcStore(server) {
  const data = server.persistentData
  if (!data.contains(NPC_STORE)) data.put(NPC_STORE, {})
  return data.getCompound(NPC_STORE)
}

function npcKey(level, x, y, z) {
  return `${level.dimension}|${x}|${y}|${z}`
}

function npcPlace(server, key) {
  const parts = key.split('|')
  return { level: server.getLevel(parts[0]), x: Number(parts[1]), y: Number(parts[2]), z: Number(parts[3]) }
}

// ---- the person
function npcFree(level, x, y, z) {
  return [0, 1].every(up => {
    const pos = new NPC_POS(x, y + up, z)
    return level.getBlockState(pos).getCollisionShape(level, pos).isEmpty()
  })
}

// Behind the counter, else beside it; null when it is walled in.
function npcSpot(place) {
  const front = String(place.level.getBlock(place.x, place.y, place.z).properties.facing)
  const f = NPC_SIDES[front] || NPC_SIDES.north
  const spots = [[-f[0], -f[1]], [f[1], -f[0]], [-f[1], f[0]]].filter(d => npcFree(place.level, place.x + d[0], place.y, place.z + d[1]))
  return spots.length ? { x: place.x + spots[0][0] + 0.5, y: place.y, z: place.z + spots[0][1] + 0.5, yaw: f[2] } : null
}

function npcHomeTag(key) {
  return `${NPC_TAG}_${key.replace(/[^a-z0-9-]/g, '_')}`
}

function npcFind(place, key) {
  const tag = npcHomeTag(key)
  const found = []
  place.level.getEntities().forEach(e => { if (e.getTags().contains(tag)) found.push(e) })
  return found
}

function npcSpawn(place, key, staff, spot) {
  const nbt = `{Tags:["${NPC_TAG}","${npcHomeTag(key)}"],NoAI:1b,Invulnerable:1b,Silent:1b,PersistenceRequired:1b,Rotation:[${spot.yaw}f,0f],CustomName:'{"text":"${staff.name}"}',VillagerData:{profession:"${staff.profession}",level:5,type:"minecraft:plains"}}`
  const who = place.level.createEntity('minecraft:villager')
  who.mergeNbt(nbt)
  who.setPositionAndRotation(spot.x, spot.y, spot.z, spot.yaw, 0)
  who.setYHeadRot(spot.yaw)
  who.setYBodyRot(spot.yaw)
  who.spawn()
  npcSeen[key] = who.getUuid()
}

function npcKeep(server, key, kind) {
  const place = npcPlace(server, key)
  const level = place.level
  if (!level || !level.hasChunkAt(new NPC_POS(place.x, place.y, place.z))) return
  if (!level.areEntitiesLoaded(NPC_CHUNK.asLong(place.x >> 4, place.z >> 4))) return
  const here = npcFind(place, key)
  if (String(level.getBlock(place.x, place.y, place.z).id) !== kind) {
    here.forEach(e => e.discard())
    npcStore(server).remove(key)
    return
  }
  if (kind === AB_COUNTER && oyAway(server)) return here.forEach(e => e.discard())      // on the moon: eg_orrery.js
  here.slice(1).forEach(e => e.discard())
  const spot = npcSpot(place)
  if (here.length === 0) {
    if (spot) npcSpawn(place, key, NPC_STAFF[kind], spot)
    return
  }
  const who = here[0]
  npcSeen[key] = who.getUuid()
  // who was hired before they had names (2026-12-30): the figure goes by the name
  if (String(who.getCustomName().getString()) !== NPC_STAFF[kind].name) who.setCustomName(Text.of(NPC_STAFF[kind].name))
  if (who.isPassenger()) who.stopRiding()
  if (spot && npcFar(who, spot.x, spot.y, spot.z) > 0.25) who.setPositionAndRotation(spot.x, spot.y, spot.z, spot.yaw, 0)
}

// How far to the side of who's front somebody stands, in degrees.
function npcSide(who, near) {
  const to = Math.atan2(near.getZ() - who.getZ(), near.getX() - who.getX()) * NPC_DEGREES - 90
  const side = ((to - who.getYaw()) % 360 + 540) % 360 - 180
  return Math.max(-NPC_TURN, Math.min(NPC_TURN, side))
}

function npcLookAt(server, key) {
  const place = npcPlace(server, key)
  if (!place.level || !place.level.hasChunkAt(new NPC_POS(place.x, place.y, place.z))) return
  let near = null
  let best = NPC_RANGE * NPC_RANGE
  place.level.getPlayers().forEach(p => {
    const d = npcFar(p, place.x + 0.5, place.y, place.z + 0.5)
    if (d < best && !p.isSpectator()) { best = d; near = p }
  })
  const who = npcSeen[key] ? place.level.getEntity(npcSeen[key]) : null
  if (who) who.setYHeadRot(who.getYaw() + (near ? npcSide(who, near) : 0))
}

function npcEach(server, action) {
  const store = npcStore(server)
  const keys = []
  store.getAllKeys().forEach(k => keys.push(String(k)))
  keys.forEach(key => npcGuard('upkeep', () => action(server, key, String(store.getString(key)))))
}

ServerEvents.tick(event => {
  const server = event.server
  const now = server.getTickCount()
  if (now % NPC_LOOK === 0) npcEach(server, npcLookAt)
  if (now % NPC_UPKEEP === 0) npcEach(server, npcKeep)
})

// ---- the contracts, straight from the quest file
function npcQuest(id) {
  return NPC_TEAMS.INSTANCE.getQuest(NPC_LONG.parseLong(id, 16))
}

function npcContracts(staff, data) {
  const list = []
  npcQuest(staff.notice).getDependants().toArray().forEach(quest => {
    if (quest.canBeRepeated && quest.canBeRepeated() && data.areDependenciesComplete(quest)) list.push(quest)
  })
  return list.sort((a, b) => a.getCodeString() < b.getCodeString() ? -1 : 1)
}

// Goods, not kills: a kill task has nothing to test an item with.
function npcIsGoods(task) {
  return !!(task.getItemStack && task.submitTask && task.test)
}

function npcCarried(player, task) {
  if (!npcIsGoods(task)) return 0
  const inventory = player.getInventory()
  let count = 0
  for (let i = 0; i < 36; i++) if (task.test(inventory.getItem(i))) count += inventory.getItem(i).getCount()
  return count
}

// Why the department takes nothing yet, or null. Reading the notice is what the
// player does by coming here, so it is ticked for them.
function npcClosed(staff, data) {
  if (staff.steps || staff.shop) return null
  const notice = npcQuest(staff.notice)
  if (data.isCompleted(notice)) return null
  npcRead(npcQuest(NPC_BOARD), data)
  if (staff.facility && !data.isCompleted(npcQuest(staff.facility))) return staff.closed
  if (!data.canStartTasks(notice)) return '「本部還沒驗收，我這裡還不能付錢。先把第 1 章辦完。」'
  npcRead(notice, data)
  return null
}

function npcPay(player, quest, data) {
  quest.getRewards().toArray().forEach(reward => {
    if (data.isCompleted(quest)) data.claimReward(player, reward, true)
  })
}

// Takes what the player carries; what is still wrong, or null when it is all in.
function npcTakeGoods(player, quest, data) {
  if (!data.canStartTasks(quest)) return '「這張剛收過，晚點再來。」'
  const tasks = quest.getTasks().toArray()
  if (!npcIsGoods(tasks[0])) return `「還差 ${tasks[0].getMaxProgress() - data.getProgress(tasks[0])} 隻。打完再來，跑不掉的。」`
  if (tasks.every(task => npcCarried(player, task) === 0)) return '「你手上沒有我要的東西啊。」'
  tasks.forEach(task => task.submitTask(data, player))
  return data.isCompleted(quest) ? null : `「先收下了，還差 ${tasks[0].getMaxProgress() - data.getProgress(tasks[0])} 個。」`
}

function npcHandIn(player, staff, index) {
  const data = npcData(player)
  if (staff.steps || staff.shop || npcClosed(staff, data)) return null
  const quest = npcContracts(staff, data)[index]
  if (!quest) return null
  const wrong = data.isCompleted(quest) ? null : npcTakeGoods(player, quest, data)
  if (wrong) return wrong
  npcPay(player, quest, data)
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound minecraft:block.smithing_table.use player @s ~ ~ ~ 0.7 1.1`)
  return staff.thanks
}

// ---- quests to open in the book, for the reception and the forge
// What can be done now on the way to this quest: itself, or what it still waits
// for. A quest that needs only one of several is itself ready once one is done.
function npcReady(quest, data, found, seen) {
  const id = String(quest.getCodeString())
  if (found.length >= NPC_STEPS || seen[id] || data.isCompleted(quest)) return found
  seen[id] = true
  if (data.areDependenciesComplete(quest)) found.push(quest)
  else quest.getChapter().getQuests().toArray().forEach(before => { if (quest.hasDependency(before)) npcReady(before, data, found, seen) })
  return found
}

// The first chapter that is not finished.
function npcStory(data) {
  const open = NPC_CHAPTERS.filter(chapter => !data.isCompleted(npcQuest(chapter[1])))[0]
  // signing up is not looked up in the book, it is a row of its own (eg_class_desk.js)
  return open ? npcReady(npcQuest(open[1]), data, [], {}).filter(quest => String(quest.getCodeString()) !== CD_QUEST).map(quest => ({ quest: quest, again: false, note: `${open[0]}　點一下翻到這一題` })) : []
}

// What of a list is open to this player: new things first, then what may be
// made again. A repeatable quest starts over once it is paid, so only the count
// tells. The count is the team's: a second vanguard still finds theirs below.
function npcListed(entries, player, data) {
  const open = entries.filter(entry => !entry[1] || player.stages.has('eg.class.' + entry[1])).map(entry => npcQuest(entry[0]))
    .filter(quest => data.areDependenciesComplete(quest) && (quest.canBeRepeated() || !data.isCompleted(quest)))
    .map(quest => {
      const again = !data.isCompleted(quest) && data.getCompletionCount(quest) > 0
      return { quest: quest, again: again, note: data.isCompleted(quest) ? '好了，去任務書領' : again ? '做過了，還可以再做' : '點一下翻到這一題' }
    })
  return open.filter(step => !step.again).concat(open.filter(step => step.again))
}

// [{ quest, again, note }]
function npcSteps(staff, player) {
  return NPC_LISTS[staff.steps] ? npcListed(NPC_LISTS[staff.steps], player, npcData(player)) : npcStory(npcData(player))
}

// The icon the quest has in the book: private, but it is written with the quest.
function npcStepIcon(quest) {
  const data = new NPC_TAGS()
  quest.writeData(data)
  if (data.contains('icon', 8)) return [String(data.getString('icon')), '']
  const icon = data.getCompound('icon')
  return icon.contains('id') ? [String(icon.getString('id')), icon.contains('tag') ? String(icon.getCompound('tag')) : ''] : ['minecraft:writable_book', '']
}

// ---- the shop: its shelves are the quests that only have to be read ("看過…"),
// what depends on such a quest is what lies on that shelf.
// claimReward does nothing for a reward that lets the player pick (ChoiceReward
// #claim is empty, only its screen gives something): the window lists what is in
// its table, the one picked is claimed here, and claimReward only ends the quest.
function npcChoice(quest) {
  return quest.getRewards().toArray().filter(reward => String(reward.getType().getTypeId()) === 'ftbquests:choice')[0] || null
}

// What may be picked: of the standard issue only what is for the player's class.
function npcPicks(player, quest) {
  return npcChoice(quest).getTable().getWeightedRewards().toArray().map(entry => entry.getReward()).filter(reward => {
    const tag = new NPC_TAGS()
    reward.writeData(tag)
    const job = String(tag.getString('command')).match(/\/(vanguard|gunner|arcanist)/)
    return !job || player.stages.has('eg.class.' + job[1])
  })
}

function npcSold(shelf, data) {
  return npcSorted(shelf.getDependants()).filter(quest => quest.canBeRepeated()
    && quest.streamDependencies().toArray().every(before => before.getCodeString() === shelf.getCodeString() || data.isCompleted(before)))
}

function npcSorted(quests) {
  return quests.toArray().sort((a, b) => String(a.getCodeString()) < String(b.getCodeString()) ? -1 : 1)
}

function npcReissue(data) {
  return NPC_REISSUE.filter(entry => data.areDependenciesComplete(npcQuest(entry[1])))
}

// The shelves with something on them. The last one is the standard issue.
function npcShelves(staff, data) {
  const shop = npcQuest(staff.shop)
  if (!data.isCompleted(shop) && !data.canStartTasks(shop)) return []
  const shelves = npcSorted(shop.getDependants()).map(shelf => ({ quest: shelf, count: npcSold(shelf, data).length })).filter(shelf => shelf.count > 0)
  return npcReissue(data).length ? shelves.concat([{ quest: null, count: npcReissue(data).length }]) : shelves
}

function npcShelfRow(shelf, index) {
  const icon = shelf.quest ? npcStepIcon(shelf.quest) : ['minecraft:barrel', '']
  return { tip: shelf.quest ? npcTip(shelf.quest) : '裝備弄丟了、轉職了，還是被苦力怕炸飛了？照那一章的標準配給再發一份，只發你現在的職業。', index: index, name: shelf.quest ? String(shelf.quest.getRawTitle()) : '補發配給', icon: icon[0], tag: icon[1], note: `${shelf.count} 樣`, need: 1, have: 0, done: false, wait: 0, pay: [] }
}

function npcSaleRow(player, talk, data, quest, index) {
  const task = quest.getTasks().toArray()[0]
  const icon = npcStepIcon(quest)
  const full = Number(task.getMaxProgress())
  const off = cpOff(player, talk, full)      // eg_shop_coupon.js
  const price = full - off
  return {
    index: index, name: String(quest.getRawTitle()), icon: icon[0], tag: icon[1], buy: 1, need: price, have: npcMoney(player, data, task),
    tip: npcTip(quest), note: cpNote(player, data, quest, full, off) || (npcChoice(quest) ? '點一下挑款式' : ''), done: false, wait: Number(data.getMilliSecondsUntilRepeatable(quest)), pay: [[String(task.getItemStack().getId()), price]]
  }
}

// What was already paid in through the book counts too, and what is in the wallet.
function npcMoney(player, data, task) {
  return Number(data.getProgress(task)) + npcCarried(player, task) + swFor(player, task)      // eg_shop_wallet.js
}

// The price of the standard issue is taken by its function (data/egsf/functions/
// quartermaster/pay); the quest's text is where a player can read it.
function npcIssuePrice(quest) {
  const said = npcPlain(quest).match(/每份 (\d+) (?:枚|個)(星輝幣|裂隙通量)/)
  return said ? [[said[2] === '星輝幣' ? 'egsf:star_coin' : 'invmod:rift_flux', Number(said[1])]] : []
}

function npcPlain(quest) {
  return quest.getRawDescription().toArray().map(line => String(line)).filter(line => line).join(' ').replace(/&./g, '')
}

// What the quest says, without what the row already shows.
function npcTip(quest) {
  return npcPlain(quest).replace(/(?:報酬|價格) \d+ 枚星輝幣。/g, '').replace(/(?:交完|買完)要等 \d+ 分鐘才能再[接買]。/g, '').replace(/（[^（）]*(?:開放|後開放)）/g, '').trim()
}

function npcPickRow(quest, reward, index) {
  const icon = reward.getItem ? [String(reward.getItem().getId()), String(reward.getItem().nbt || '')] : npcStepIcon(reward)
  const price = NPC_REISSUE.some(entry => entry[1] === String(quest.getCodeString())) ? npcIssuePrice(quest) : []
  // an item without a title is named by the client, a dedicated server has no names
  return { index: index, name: reward.getItem ? '' : String(reward.getRawTitle()), icon: icon[0], tag: icon[1], note: '點一下拿這個', need: 1, have: 0, done: false, wait: 0, pay: price }
}

function npcShopRows(player, staff, talk, data) {
  if (talk.pick) return npcPicks(player, npcQuest(talk.pick)).map((reward, index) => npcPickRow(npcQuest(talk.pick), reward, index))
  const shelf = npcShelves(staff, data)[talk.shelf]
  if (!shelf) return npcShelves(staff, data).map(npcShelfRow)
  if (shelf.quest) return cpRows(player, talk).concat(npcSold(shelf.quest, data).map((quest, index) => npcSaleRow(player, talk, data, quest, index)))
  return npcReissue(data).map((entry, index) => ({ index: index, name: `${entry[0]}的標準配給`, icon: 'minecraft:barrel', tag: '', note: '點一下挑一份', need: 1, have: 0, done: false, wait: 0, pay: npcIssuePrice(npcQuest(entry[1])) }))
}

function npcOpenBook(player, quest) {
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} run ftbquests open_book ${quest.getCodeString()}`)
}

// Reading a notice is what the player does by coming here.
function npcRead(quest, data) {
  if (!data.isCompleted(quest) && data.canStartTasks(quest)) quest.getTasks().toArray().forEach(task => data.setProgress(task, task.getMaxProgress()))
}

// A click in the shop: what is said.
function npcShopClick(player, staff, talk, index) {
  const data = npcData(player)
  if (talk.pick === 'answer') return staff.hello[0]     // a click on what was shown before the answers
  if (talk.pick) return npcPickClick(player, staff, talk, index, data)
  if (index === CP_ROW) return cpClick(player, talk)
  const shelves = npcShelves(staff, data)
  const shelf = shelves[talk.shelf]
  if (!shelf) {
    if (!shelves[index]) return staff.hello[0]
    npcRead(npcQuest(staff.shop), data)
    if (shelves[index].quest) npcRead(shelves[index].quest, data)
    talk.shelf = index
    return shelves[index].quest ? '「都在這裡了。看好再點，賣出不退。」' : '「弄丟了？……第幾章的？錢照算。」'
  }
  const quest = shelf.quest ? npcSold(shelf.quest, data)[index] : npcReissue(data)[index] ? npcQuest(npcReissue(data)[index][1]) : null
  if (!quest) return staff.hello[0]
  const wrong = shelf.quest ? npcTooDear(player, talk, quest, data) : null
  if (wrong) return wrong
  if (!shelf.quest || npcChoice(quest)) {
    talk.pick = String(quest.getCodeString())
    return '「挑一個。只有一個。」'
  }
  return npcSell(player, staff, talk, quest, data, null)
}

function npcPickClick(player, staff, talk, index, data) {
  const quest = npcQuest(talk.pick)
  const picked = npcPicks(player, quest)[index]
  if (!picked) return staff.hello[0]
  if (NPC_REISSUE.some(entry => entry[1] === talk.pick)) return npcIssue(player, staff, quest, picked, data)
  const said = npcSell(player, staff, talk, quest, data, picked)
  if (said === staff.thanks) talk.pick = ''
  return said
}

// The function behind the reward asks for the class and takes the price itself,
// all or nothing, and leaves its answer in a score.
function npcIssue(player, staff, quest, picked, data) {
  const who = player.getStringUuid()
  npcRead(quest, data)
  player.getServer().runCommandSilent(`execute as ${who} run scoreboard players set @s eg_qm_ok 0`)
  const moved = swPocket(player, npcIssuePrice(quest))      // eg_shop_wallet.js
  picked.claim(player, false)
  npcPay(player, quest, data)
  if (player.getServer().runCommandSilent(`execute as ${who} if score @s eg_qm_ok matches 1`) > 0) return staff.thanks
  swUnpocket(player, moved)
  return '「不夠。什麼都沒收，湊齊再來。」'
}

// Why this cannot be sold now, or null. Paid for but not taken home (in the book,
// before it was hidden there) is as good as bought.
function npcTooDear(player, talk, quest, data) {
  if (data.isCompleted(quest)) return null
  if (!data.canStartTasks(quest)) return '「這個限購。晚點再來，我會記得你來過。」'
  const task = quest.getTasks().toArray()[0]
  const full = Number(task.getMaxProgress())
  const short = full - cpOff(player, talk, full) - npcMoney(player, data, task)
  return short > 0 ? `「還差 ${short} 枚。不賒帳。」` : null
}

// All of the price or nothing: the quest would keep a part of it. picked: the one
// chosen where the quest lets the player choose.
function npcSell(player, staff, talk, quest, data, picked) {
  const wrong = npcTooDear(player, talk, quest, data)
  if (wrong) return wrong
  const price = quest.getTasks().toArray()[0]
  if (!data.isCompleted(quest) && !swPay(player, data, price, cpOff(player, talk, Number(price.getMaxProgress())))) return '「……數目不對，再算一次。」'
  cpPay(player, talk, quest, data)      // eg_shop_coupon.js
  if (!data.isCompleted(quest)) quest.getTasks().toArray()[0].submitTask(data, player)
  if (!data.isCompleted(quest)) return '「……數目不對，再算一次。」'
  if (picked) picked.claim(player, true)
  npcPay(player, quest, data)
  player.getServer().runCommandSilent(`execute as ${player.getStringUuid()} at @s run playsound minecraft:entity.experience_orb.pickup player @s ~ ~ ~ 0.5 0.8`)
  return staff.thanks
}

// Nobody need say which department they are.
function npcStepName(staff, quest) {
  const name = String(quest.getRawTitle())
  return NPC_LISTS[staff.steps] ? name.replace(/^(鍛造部|奧術院|後勤部|探險部)：/, '') : name
}

function npcStepRow(staff, step, index) {
  const icon = npcStepIcon(step.quest)
  return { index: index, name: npcStepName(staff, step.quest), icon: icon[0], tag: icon[1], note: step.note, need: 1, have: 0, done: false, wait: 0, pay: [] }
}

// Opens the quest book there. FTB Quests' own command, as the player.
function npcShowStep(staff, player, index) {
  const step = npcSteps(staff, player)[index]
  if (step) npcOpenBook(player, step.quest)
  return !!step
}

// ---- the talk
function npcText(text, extra) {
  return Object.assign({ text: text }, extra || {})
}

function npcLink(text, action, hint) {
  return npcText(text, { color: '#1F5FA8', clickEvent: { action: 'run_command', value: `/egsf_npc ${action}` }, hoverEvent: { action: 'show_text', contents: hint } })
}

function npcWait(ms) {
  return ms >= 60000 ? `${Math.ceil(ms / 60000)} 分鐘後` : `${Math.ceil(ms / 1000)} 秒後`
}

// What the contract pays: item rewards only, which is all the board gives. The
// names are for the client to translate, a dedicated server has none.
function npcPayLine(quest) {
  const style = { color: '#8A6A1F' }
  return quest.getRewards().toArray().filter(reward => reward.getItem && reward.getCount)
    .reduce((all, reward) => all.concat([Object.assign({ translate: String(reward.getItem().getDescriptionId()) }, style), npcText(` ×${reward.getCount()}`, style)]), [npcText('\n　', style)])
}

function npcContractLines(player, data, quest, index) {
  const task = quest.getTasks().toArray()[0]
  const need = Number(task.getMaxProgress())
  // not getTitle(): it throws an AbstractMethodError from a script, which no
  // try/catch here stops (local server, 2026-12-23)
  const name = String(quest.getRawTitle()).replace('訂單：', '')
  const wait = Number(data.getMilliSecondsUntilRepeatable(quest))
  const pay = npcPayLine(quest)
  if (data.isCompleted(quest)) return [npcLink(`▶ ${name}：領錢`, `give ${index}`, '東西交齊了，按一下領報酬')].concat(pay)
  if (wait > 0) return [npcText(`　${name}`, { color: 'gray' }), npcText(`\n　${npcWait(wait)}再收`, { color: 'gray' })]
  const have = Math.min(need, Number(data.getProgress(task)) + npcCarried(player, task))
  return [npcLink(`▶ ${name}`, `give ${index}`, npcIsGoods(task) ? '按一下，從背包交貨' : '打完再來按'), npcText(` ${have}/${need}`, { color: have >= need ? 'dark_green' : 'dark_gray' })].concat(pay)
}

function npcContractPage(player, data, quests, from) {
  return quests.slice(from, from + NPC_PER_PAGE).reduce((all, quest, k) => all.concat([npcText('\n\n')], npcContractLines(player, data, quest, from + k)), [])
}

function npcPages(player, staff, line, talk) {
  const data = npcData(player)
  if (staff.shop) return npcShopPages(player, staff, line, talk, data)
  const closed = npcClosed(staff, data)
  const head = [npcText(staff.title || staff.name, { bold: true, color: staff.color }), npcText(`\n${closed || line}\n`), npcLink('▶ 聊聊', 'talk', '聽他說兩句')]
  if (closed) return [[''].concat(head)]
  if (cdPage(talk)) return cdPages(player, head, talk, data, cdRows(player, talk, data))
  if (foPage(talk)) return foPages(player, head, talk, data)
  if (adPage(talk)) return cdPages(player, head, talk, data, adRows(player, talk, data))
  if (talk.pick !== 'answer') cdLinks(npcHeads(player, talk, data)).forEach(part => head.push(part))
  erPages(player, talk, data).forEach(part => head.push(part))
  if (talk.pick === 'answer') return [[''].concat(head)]
  if (staff.steps) {
    return [[''].concat(head, npcSteps(staff, player).slice(0, NPC_STEPS).reduce((all, step, i) => all.concat([npcText('\n\n'), npcLink(`▶ ${npcStepName(staff, step.quest)}`, `give ${i}`, '翻到這一題')]), []))].concat(cdTail(player, talk, data).length ? [[''].concat(cdLinks(cdTail(player, talk, data)))] : [])
  }
  const quests = npcContracts(staff, data)
  const pages = [[''].concat(head, npcContractPage(player, data, quests, 0))]
  for (let i = NPC_PER_PAGE; i < quests.length; i += NPC_PER_PAGE) {
    pages.push(['', npcText('其他合約', { bold: true, color: staff.color })].concat(npcContractPage(player, data, quests, i)))
  }
  return pages
}

function npcShopPages(player, staff, line, talk, data) {
  const rows = npcShopRows(player, staff, talk, data)
  const pages = [['', npcText(staff.name, { bold: true, color: staff.color }), npcText(`\n${line}\n`), npcLink('▶ 聊聊', 'talk', '聽兩句'), npcText('\n'), npcLink('▶ 返回', 'home', '回到上一層')].concat(talk.shelf < 0 ? erPages(player, talk, data) : [])]
  if (talk.pick === 'answer') return pages
  for (let i = 0; i < rows.length; i += NPC_PER_PAGE * 2) {
    pages.push([''].concat(rows.slice(i, i + NPC_PER_PAGE * 2).reduce((all, row) => all.concat([
      row.wait > 0 ? npcText(row.name, { color: 'gray' }) : npcLink(`▶ ${row.name || row.icon}`, `give ${row.index}`, row.note || '按一下就買'),
      npcText(row.buy ? `　${row.need} 枚\n\n` : '\n\n', { color: '#8A6A1F' })]), [])))
  }
  return pages
}

// A page of its own: with the contracts under it, a long line runs off the page.
function npcTalkPage(staff, line) {
  return [['', npcText(staff.title || staff.name, { bold: true, color: staff.color }), npcText(`\n${line}\n\n`),
    npcLink('▶ 再聊', 'talk', '聽他再說兩句'), npcText('\n'), npcLink('▶ 看合約', 'home', '回到交貨那一頁')]]
}

function npcShow(player, pages) {
  const list = pages.map(page => `'${JSON.stringify(page).replace(/\\/g, '\\\\').replace(/'/g, "\\'")}'`).join(',')
  const book = Item.of('minecraft:written_book', `{title:"egsf",author:"egsf",resolved:1b,pages:[${list}]}`)
  const slot = player.getInventory().selected
  player.connection.send(new NPC_SLOT_PACKET(-2, 0, slot, book))
  player.connection.send(new NPC_BOOK_PACKET(NPC_HAND.MAIN_HAND))
  player.connection.send(new NPC_SLOT_PACKET(-2, 0, slot, player.getInventory().getItem(slot)))
}

function npcTalkLine(player, staff, turn) {
  const own = npcGuard('orrery', () => oyTalk(player, staff))
  if (own) return own
  const data = npcData(player)
  const known = staff.talk.filter(part => (!part.stage || player.stages.has(part.stage)) && (!part.quest || data.isCompleted(npcQuest(part.quest))))
  // the newest first, then the older ones
  const lines = known.reverse().reduce((all, part) => all.concat(part.lines), [])
  const line = lines[turn % lines.length]
  return line.text ? line : { text: line, face: '' }
}

// ---- the window
function npcRow(player, data, quest, index) {
  const task = quest.getTasks().toArray()[0]
  const need = Number(task.getMaxProgress())
  const goods = npcIsGoods(task)
  const icon = goods ? [String(task.getItemStack().getId()), ''] : npcStepIcon(quest)
  return {
    tip: npcTip(quest), index: index, name: String(quest.getRawTitle()).replace('訂單：', ''), icon: icon[0], tag: icon[1], kills: goods ? 0 : 1,
    need: need, have: Math.min(need, Number(data.getProgress(task)) + npcCarried(player, task)),
    done: !!data.isCompleted(quest), wait: Number(data.getMilliSecondsUntilRepeatable(quest)),
    pay: quest.getRewards().toArray().filter(reward => reward.getItem && reward.getCount).map(reward => [String(reward.getItem().getId()), Number(reward.getCount())])
  }
}

// What opens a page of its own, above everything: Rei's classes, the master's
// orders, the stolen arms.
function npcHeads(player, talk, data) {
  return cdHead(player, talk, data).concat(foHead(player, talk, data), adHead(talk, data))
}

// What the window lists: the head's own errand first, then what the counter is for.
function npcRows(player, staff, talk, data) {
  if (cdPage(talk)) return cdRows(player, talk, data)      // eg_class_desk.js
  if (foPage(talk)) return foRows(player, talk, data)      // eg_forge_orders.js
  if (adPage(talk)) return adRows(player, talk, data)      // eg_arms_desk.js
  const errand = npcHeads(player, talk, data).concat(talk.shelf < 0 ? erRows(player, talk, data) : [])      // eg_guild_errands.js
  if (talk.pick === 'answer') return erRows(player, talk, data)
  rdRows(player, talk, data).concat(abRows(player, talk), oyRows(player, talk.kind), hrRows(player, talk.kind)).forEach(row => errand.push(row))      // eg_rocket_desk.js, eg_astral_desk.js
  if (talk.kind === 'egsf:guild_counter_engineering') ccRows(player, data).forEach(row => errand.push(row))      // eg_clockwork_core.js
  if (staff.shop) return errand.concat(npcShopRows(player, staff, talk, data))
  if (staff.steps) return errand.concat(npcSteps(staff, player).map((step, index) => npcStepRow(staff, step, index)), cdTail(player, talk, data))
  return errand.concat(npcContracts(staff, data).map((quest, index) => npcRow(player, data, quest, index)))
}

function npcWindow(player, talk, line, open) {
  const staff = NPC_STAFF[talk.kind]
  const data = npcData(player)
  const closed = npcClosed(staff, data)
  const rows = closed ? rdRows(player, talk, data) : npcRows(player, staff, talk, data)
  const place = npcPlace(player.getServer(), talk.key)
  const front = NPC_SIDES[String(place.level.getBlock(place.x, place.y, place.z).properties.facing)] || NPC_SIDES.north
  const spot = npcSpot(place) || { x: place.x + 0.5 - front[0], z: place.z + 0.5 - front[1] }
  const away = [spot.x - place.x - 0.5, spot.z - place.z - 0.5]
  player.sendData('egsf_npc_talk', {
    open: open ? 1 : 0, x: place.x, y: place.y, z: place.z, dx: front[0], dz: front[1],
    nobody: staff.nobody ? 1 : 0, back: -(away[0] * front[0] + away[1] * front[1]), right: away[0] * front[1] - away[1] * front[0],
    talk: JSON.stringify({ name: staff.title || staff.name, who: staff.name, ask: staff.ask || '', face: closed ? '' : talk.face || '', line: !closed || talk.said ? line : rows.length > 0 ? RD_DESKS[talk.kind].ask : closed, rows: rows, shelf: talk.pick === 'answer' || cdPage(talk) || (foPage(talk) && !foFirst(talk)) || adPage(talk) ? 0 : talk.shelf, pick: talk.pick })
  })
}

function npcSay(player, talk, line, open) {
  talk.says = (talk.says || 0) + 1
  if (talk.book) npcShow(player, open || !talk.chat ? npcPages(player, NPC_STAFF[talk.kind], line, talk) : npcTalkPage(NPC_STAFF[talk.kind], line))
  else npcWindow(player, talk, line, open)
}

// Lets the hidden quests start: for the kills it has to be done before anybody
// comes to the counter.
function npcUnlock(player) {
  const data = npcData(player)
  const lock = npcQuest(NPC_LOCK)
  // by force, as /ftbquests change_progress does: what it waits for never happens
  if (!data.isCompleted(lock)) lock.forceProgress(data, new NPC_CHANGE(NPC_TEAMS.INSTANCE, lock, player.getUuid()).setReset(false))
}

PlayerEvents.loggedIn(event => event.server.scheduleInTicks(40, () => npcGuard('unlock', () => npcUnlock(event.player))))

function npcOpen(player, key, kind) {
  const staff = NPC_STAFF[kind]
  npcUnlock(player)
  const idle = staff.shop ? npcShelves(staff, npcData(player)).length === 0 : staff.steps && npcSteps(staff, player).every(step => step.again) && foHead(player, { kind: kind }, npcData(player)).length === 0 && rdRows(player, { kind: kind, shelf: -1 }, npcData(player)).length === 0 && abRows(player, { kind: kind }).length === 0
  const tea = staff.steps === 'story' && npcGuard('teapot', () => tpHolds(player))      // eg_guild_teapot.js
  const met = tea || npcClosed(staff, npcData(player)) ? null : npcGuard('errand', () => hrMeet(player, kind) || erMeet(player, kind) || hsMeet(player, kind) || cdHello(player, kind) || oyMeet(player, kind))      // eg_hidden_stories.js
  const heard = !tea && !met && staff.steps === 'story' ? npcGuard('radio hello', () => voHello(player)) : null      // eg_guild_radio.js
  const own = heard || (!tea && staff.steps === 'story' ? npcGuard('hello', () => rhHello(player, Date.now())) : null)   // eg_guild_rei_hello.js
  const line = tea ? TP_LINES[0] : met ? met.text : own ? own.text : idle && staff.done ? staff.done : staff.hello[Math.floor(Math.random() * staff.hello.length)]
  const talk = { key: key, kind: kind, turn: 0, book: false, seen: false, chat: false, shelf: -1, pick: '', coupon: false, face: met ? met.face : own ? own.face : '' }
  npcTalks[String(player.getStringUuid())] = talk
  npcSay(player, talk, line, true)
  if (tea) npcGuard('teapot', () => tpRefuse(player, talk))
  npcWaitForWindow(player, talk, tea ? TP_LINES.join('') : line, Date.now())
}

// By the clock, not in ticks: a server that catches up runs many at once, before
// it has read the answer (seen 2026-12-23, right after a start).
function npcWaitForWindow(player, talk, line, since) {
  player.getServer().scheduleInTicks(20, () => npcGuard('book', () => {
    if (talk.seen || npcTalkOf(player) !== talk) return
    if (Date.now() - since < NPC_PATIENCE) return npcWaitForWindow(player, talk, line, since)
    talk.book = true
    npcSay(player, talk, line, true)
  }))
}

// The open talk, if the player is still at that counter.
function npcTalkOf(player) {
  const talk = npcTalks[String(player.getStringUuid())]
  if (!talk) return null
  const place = npcPlace(player.getServer(), talk.key)
  if (place.level !== player.level || npcFar(player, place.x + 0.5, place.y, place.z + 0.5) > NPC_RANGE * NPC_RANGE) return null
  return String(place.level.getBlock(place.x, place.y, place.z).id) === talk.kind ? talk : null
}

// A double click must not press what the next page has in the same place: a class,
// a gun, a piece that takes the materials.
function npcHasty(talk, index) {
  const hasty = index >= CD_ROW && Date.now() - (talk.clicked || 0) < NPC_HASTE
  if (!hasty) talk.clicked = Date.now()
  return hasty
}

// Whose row it is: every script counts its rows from a number of its own.
function npcPage(player, talk, index) {
  if (index >= AD_ROW) return adClick(player, talk, index)
  if (index >= FO_ROW) return foClick(player, talk, index)
  if (index >= CD_ROW) return cdClick(player, talk, index)
  if (index === RD_ROW || index === RD_KIT_ROW) return rdClick(player, talk, index)
  if (index === AB_ROW) return abClick(player, talk)
  if (index === OY_ROW || index === OY_ROW + 1) return oyClick(player, index)
  if (index === HR_ROW) return hrClick(player)
  return index === CC_ROW ? ccClick(player) : erClick(player, talk, index)
}

function npcFirst(player, talk, staff) {
  const own = npcGuard('orrery', () => oyMeet(player, talk.kind))
  return own ? own.text : staff.hello[0]
}

function npcErrand(player, staff, talk, index) {
  if (npcHasty(talk, index)) return 1
  const said = index !== RD_ROW && index !== RD_KIT_ROW && npcClosed(staff, npcData(player)) ? null : npcGuard('errand', () => npcPage(player, talk, index))
  talk.chat = false
  talk.face = said ? said.face : ''
  talk.said = !!said
  npcSay(player, talk, said ? said.text : npcFirst(player, talk, staff), false)
  return 1
}

// From the picks to the shelf, from the shelf to all of them.
function npcStepBack(talk) {
  if (cdBack(talk) || foBack(talk) || adBack(talk)) return
  if (!talk.pick) {
    talk.shelf = -1
    talk.coupon = false
  }
  talk.pick = ''
}

function npcAnswer(player, action, index) {
  const talk = npcTalkOf(player)
  if (!talk) {
    player.setStatusMessage(Text.red('要站在櫃台前面才聊得到。'))
    return 0
  }
  const staff = NPC_STAFF[talk.kind]
  if (action === 'give' && index >= ER_ROW) return npcErrand(player, staff, talk, index)
  if (staff.steps && action === 'give' && npcShowStep(staff, player, index)) return 1
  if (action === 'home') npcStepBack(talk)
  const sold = staff.shop && action === 'give' ? npcShopClick(player, staff, talk, index) : ''
  talk.chat = action === 'talk'
  const said = talk.chat ? npcTalkLine(player, staff, talk.turn++) : null
  talk.face = said ? said.face : ''
  const line = said ? said.text : sold || (action === 'give' ? npcHandIn(player, staff, index) : null)
  npcSay(player, talk, line || npcFirst(player, talk, staff), false)
  return 1
}

NetworkEvents.dataReceived('egsf_npc_seen', event => {
  const talk = npcTalks[String(event.player.getStringUuid())]
  if (talk) talk.seen = true
})

NetworkEvents.dataReceived('egsf_npc_do', event => npcGuard('window', () => {
  const action = String(event.data.getString('action'))
  if (action === 'talk' || action === 'give' || action === 'home') npcAnswer(event.player, action, Number(event.data.getInt('index')))
}))

ServerEvents.commandRegistry(event => {
  const { commands: Commands, arguments: Arguments } = event
  event.register(Commands.literal('egsf_npc')
    .then(Commands.literal('talk').executes(ctx => npcGuard('talk', () => npcAnswer(ctx.source.getPlayerOrException(), 'talk', 0)) || 0))
    .then(Commands.literal('home').executes(ctx => npcGuard('home', () => npcAnswer(ctx.source.getPlayerOrException(), 'home', 0)) || 0))
    .then(Commands.literal('give').then(Commands.argument('index', Arguments.INTEGER.create(event))
      .executes(ctx => npcGuard('give', () => npcAnswer(ctx.source.getPlayerOrException(), 'give', Arguments.INTEGER.getResult(ctx, 'index'))) || 0))))
})

// ---- the clicks
Object.keys(NPC_STAFF).forEach(kind => {
  if (!NPC_STAFF[kind].nobody) BlockEvents.placed(kind, event => npcGuard('placed', () => {
    const block = event.block
    const server = event.level.getServer()
    const key = npcKey(event.level, block.x, block.y, block.z)
    npcStore(server).putString(key, kind)
    server.scheduleInTicks(1, () => npcGuard('move in', () => {
      npcKeep(server, key, kind)
      if (event.entity && event.entity.isPlayer() && !npcSpot(npcPlace(server, key))) event.entity.tell(Text.gold(`[公會] ${NPC_STAFF[kind].name}擠不進去。櫃台後面要留一格站人的地方，不過點櫃台一樣可以交貨。`))
    }))
  }))
  BlockEvents.rightClicked(kind, event => {
    if (event.hand !== 'MAIN_HAND' || event.player.isShiftKeyDown()) return
    npcGuard('counter', () => {
      if (kind === OY_SEAT && oySeat(event.player, event.server, event.level)) return
      const key = npcKey(event.level, event.block.x, event.block.y, event.block.z)
      if (NPC_STAFF[kind].nobody) rbClickTick[String(event.player.getStringUuid())] = event.server.getTickCount()   // the weapon in hand must not go off: eg_guild_repair.js
      else npcStore(event.server).putString(key, kind)   // a counter from a blueprint was never placed by hand
      npcOpen(event.player, key, kind)
    })
    event.cancel()
  })
})

ItemEvents.entityInteracted(event => {
  if (!event.target.getTags().contains(NPC_TAG)) return
  if (String(event.hand) === 'MAIN_HAND') {
    npcGuard('person', () => npcEach(event.server, (server, key, kind) => {
      if (event.target.getTags().contains(npcHomeTag(key))) npcOpen(event.player, key, kind)
    }))
  }
  event.cancel()
})

ServerEvents.recipes(event => {
  event.shaped('egsf:guild_counter_reception', ['PPP', 'WBW', 'WGW'], {
    P: 'minecraft:dark_oak_planks', W: 'minecraft:blue_wool', B: 'minecraft:book', G: 'minecraft:gold_ingot'
  }).id('egsf:guild_counter_reception')
  event.shaped('egsf:guild_counter_engineering', ['PPP', 'WAW', 'WCW'], {
    P: 'minecraft:dark_oak_planks', W: 'minecraft:spruce_planks', A: 'create:andesite_alloy', C: 'create:cogwheel'
  }).id('egsf:guild_counter_engineering')
  event.shaped('egsf:guild_counter_kitchen', ['PPP', 'WCW', 'WBW'], {
    P: 'minecraft:dark_oak_planks', W: 'minecraft:bricks', C: 'farmersdelight:cutting_board', B: 'minecraft:bowl'
  }).id('egsf:guild_counter_kitchen')
  event.shaped('egsf:guild_counter_forge', ['PPP', 'WLW', 'WIW'], {
    P: 'minecraft:dark_oak_planks', W: 'minecraft:polished_deepslate', L: 'minecraft:leather', I: 'minecraft:iron_ingot'
  }).id('egsf:guild_counter_forge')
  event.shaped('egsf:guild_counter_arcane', ['PPP', 'WBW', 'WAW'], {
    P: 'minecraft:dark_oak_planks', W: 'minecraft:purple_terracotta', B: 'minecraft:book', A: 'minecraft:amethyst_shard'
  }).id('egsf:guild_counter_arcane')
  event.shaped('egsf:guild_counter_hunt', ['PPP', 'WRW', 'WBW'], {
    P: 'minecraft:dark_oak_planks', W: 'minecraft:spruce_planks', R: 'minecraft:red_wool', B: 'minecraft:bone'
  }).id('egsf:guild_counter_hunt')
  event.shaped('egsf:guild_counter_appraisal', ['PPP', 'WAW', 'WLW'], {
    P: 'minecraft:birch_planks', W: 'minecraft:quartz_bricks', A: 'minecraft:amethyst_shard', L: 'minecraft:lantern'
  }).id('egsf:guild_counter_appraisal')
  event.shaped('egsf:guild_counter_warehouse', ['PPP', 'WLW', 'WCW'], {
    P: 'minecraft:dark_oak_planks', W: 'minecraft:barrel', L: 'minecraft:blue_wool', C: 'minecraft:chest'
  }).id('egsf:guild_counter_warehouse')
  event.shaped('egsf:guild_counter_armory', ['PPP', 'WIW', 'WCW'], {
    P: 'minecraft:dark_oak_planks', W: 'minecraft:green_terracotta', I: 'minecraft:iron_ingot', C: 'minecraft:copper_ingot'
  }).id('egsf:guild_counter_armory')
  event.shaped('egsf:guild_counter_quartermaster', ['PPP', 'WBW', 'WCW'], {
    P: 'minecraft:dark_oak_planks', W: 'minecraft:deepslate_tiles', B: 'minecraft:book', C: 'minecraft:chest'
  }).id('egsf:guild_counter_quartermaster')
  event.shaped('egsf:guild_counter_exploration', ['PPP', 'WMW', 'WLW'], {
    P: 'minecraft:dark_oak_planks', W: 'minecraft:stripped_oak_log', M: 'minecraft:paper', L: 'minecraft:lantern'
  }).id('egsf:guild_counter_exploration')
  event.shaped('egsf:guild_counter_astral', ['PPP', 'WCW', 'WIW'], {
    P: 'minecraft:dark_oak_planks', W: 'minecraft:cyan_wool', C: 'minecraft:copper_ingot', I: 'minecraft:paper'
  }).id('egsf:guild_counter_astral')
})
