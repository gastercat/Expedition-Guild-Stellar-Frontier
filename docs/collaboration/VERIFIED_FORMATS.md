# 已驗證格式（Verified Formats）

本文件收錄已經由 Repo diff、既有檔案或遊戲內測試證實可用的格式。Agent 撰寫 FTB Quests、KubeJS、GameStages 相關內容時，優先使用這裡或既有檔案中出現過的格式；第一次使用的新語法，在 PR 中註明來源（官方文件或 mod 原始碼），在遊戲裡確認可用後再補進本文件。

## GameStages command root

遊戲內驗證過：

```mcfunction
/gamestage add @s <stage>
/gamestage check @s <stage>
/gamestage remove @s <stage>
```

## FTB Quests command reward

驗證過的 SNBT 格式：

```snbt
rewards: [{
  auto: "disabled"
  command: "gamestage add @s eg.test.ftb_reward"
  elevate_perms: true
  id: "UNIQUE_ID"
  type: "command"
}]
```

規則：

- `command` 不加開頭的斜線。
- **一律加 `elevate_perms: true`。** FTB Quests 用領獎玩家自己的權限執行指令（`ftb-quests-forge-2001.4.22` 的 `CommandReward#claim` 用 `player.createCommandSourceStack()`，只有 `elevatePerms` 為 true 時才 `withPermission(2)`）。`gamestage`、`function`、`createScroll`、`title`、`tellraw` 都要權限等級 2，所以沒加的話，dedicated server 上的非 OP 玩家領獎時指令會失敗，而且不會報錯。單人世界開了作弊，或用 OP 帳號測試時看不出這個問題。2026-12-04 從 jar 確認，還沒用非 OP 帳號在遊戲內確認。
- `@s` 會正確指向領取獎勵的玩家。
- 每個 reward 的 `id` 必須唯一。
- 一個 quest 可以有多個 command reward。
- `remove` 一個不存在的 stage 是安全的。
- 每個 GameStage 只能有一個 command reward 來源，避免同一個 stage 從多個任務取得。
- **章節、關卡與公會的 stage（`eg.chapter.*`、`eg.gate.*`、`eg.guild.*`）用 `auto: "enabled"`**（2026-12-08 起）。任務完成時 FTB Quests 會替隊伍所有在線成員領取自動獎勵，離線的成員下次登入時補領（`ftb-quests-forge-2001.4.22` 的 `TeamData.checkAutoCompletion`，登入時由 `ServerQuestFile.playerLoggedIn` 對每個任務呼叫），所以 stage 以隊伍的任務書為準，不用每個人自己按領取。`auto: "disabled"` 時 `checkAutoCompletion` 會跳過。可用值是 `default`、`disabled`、`enabled`、`no_toast`、`invisible`（`RewardAutoClaim`）。**職業 stage 不能自動領**，否則全隊會變成同一個職業。從 jar 確認，還沒在遊戲內用兩個人確認。

## FTB Quests kill task

在先前的章節驗證過：

```snbt
{
  entity: "minecraft:zombie"
  type: "kill"
  value: 3L
}
```

除非另外核准，只使用已知可用的原版生物。模組生物目前驗證過 `twilightforest:naga`（Ch3，2026-11-29）。

## FTB Quests 交「同一類的任一件」（`advancement`，不要用 Item Filters）

`ftb-quests-forge-2001.4.22` 的 `item` task **不認得** Item Filters 的 `itemfilters:tag`。過濾改成由外掛註冊 `ItemFilterAdapter`（`ItemMatchingSystem`，javap），pack 裡沒有 mod 註冊它，過濾器只會跟「另一個過濾器」相符，任務永遠不會完成，也沒有任何錯誤。2026-12-13 Project Maintainer 在遊戲內踩到（軍需處的交易所入門四個任務；Ch5 日冕聖裁也是同一個寫法）。`scripts/check_quests.py` 會擋下這個寫法。

- **身上有就好，不收走**：寫一個沒有 `display` 的進度（`kubejs/data/egsf/advancements/guild/has_<名稱>.json`，`minecraft:inventory_changed` 加 `"items": [{"tag": "<tag>"}]`），任務用 `advancement` task（`AdvancementTask`，javap：每 5 tick 檢查一次玩家的進度）：

```snbt
{
  advancement: "egsf:guild/has_wallet"
  criterion: ""
  icon: "lightmanscurrency:wallet_copper"
  id: "420000000000004D"
  title: "背包裡有一個錢包"
  type: "advancement"
}
```

- **要收走**：用 `checkmark` task 加 command reward 呼叫 mcfunction，`clear @s #<tag> <數量>` 收（`forge/ch5_corona_judgment.mcfunction`）。

## FTB Quests 依賴：任一完成即可

2026-11-29 在 Ch1、Ch3 遊戲內確認（ftb-quests-forge-2001.4.22）。依賴清單中任一 quest 完成就解鎖：

```snbt
{
  dependencies: ["1A00000000000006", "1A0000000000000A"]
  dependency_requirement: "one_completed"
}
```

## FTB Quests 帶 NBT 的物品獎勵

2026-11-29 在 Ch1 Gunner 登記獎勵遊戲內確認。`item` 寫成 compound，`count` 寫在 reward 上：

```snbt
{
  count: 60
  id: "6E00000000000107"
  item: {
    Count: 1
    id: "tacz:ammo"
    tag: {
      AmmoId: "tacz:9mm"
    }
  }
  type: "item"
}
```

TaCZ 槍的 NBT 鍵：`GunId`（例如 `"tacz:glock_17"`）、`GunFireMode`（`FireMode` enum 名稱，例如 `"SEMI"`，要是該槍 `fire_mode` 有列出的模式）、`GunCurrentAmmoCount`。鍵名取自 jar 內 `com/tacz/guns/api/item/nbt/GunItemDataAccessor`、`AmmoItemDataAccessor`。

## FTB Quests 獎勵武器帶固定攻擊屬性

2026-12-02 在 Ch3、Ch4 的 Vanguard 進化任務遊戲內確認：六把 Simply Swords 武器的 tooltip 與試驗假人都顯示任務設定的數值，而不是 mod 預設值。在帶 NBT 的物品獎勵（見上一節）的 `tag` 裡寫 `AttributeModifiers`：

```snbt
tag: {
  AttributeModifiers: [{
    Amount: 8.38d
    AttributeName: "minecraft:generic.attack_damage"
    Name: "eg_evolution_damage"
    Operation: 0
    Slot: "mainhand"
    UUID: [I;-885041709,1683771192,-1533567981,-1556236849]
  }, {
    Amount: -2.40d
    AttributeName: "minecraft:generic.attack_speed"
    Name: "eg_evolution_speed"
    Operation: 0
    Slot: "mainhand"
    UUID: [I;-98353636,1098926181,-1340359474,-1752847197]
  }]
}
```

- NBT 的 `AttributeModifiers` 會**整個取代**物品原本的屬性，所以傷害和攻速都要寫。
- `Amount` 是相對玩家基礎值的加值：顯示的傷害 = 1 + Amount，顯示的攻速 = 4 + Amount。
- UUID 用原版武器的 `BASE_ATTACK_DAMAGE_UUID`（`CB3F55D3-645C-4F38-A497-9C13A33DB5CF`）與 `BASE_ATTACK_SPEED_UUID`（`FA233E1C-4180-4865-B01B-BCCE9785ACA3`），tooltip 才會照原版主手屬性的綠字格式顯示。
- 物品任務要消耗交出的物品時，寫 `consume_items: true`，因為 pack 的 `data.snbt` 預設 `default_consume_items: false`（`ftb-quests-forge-2001.4.22` 的 `ItemTask#readData` 用 `Tristate.read` 讀取）。這一條的來源是 jar；2026-12-02 的測試沒有特別確認舊武器有被收走。

## FTB Quests 選擇獎勵（內嵌 reward table）

`type: "choice"` 讓玩家從清單挑一個。清單用 `table_data` 直接寫在 reward 裡，不需要另外的 `reward_tables/` 檔案。要讓多個任務共用同一張表，見下一節的 `table_id`。來源：jar 內 `quest/reward/RandomReward#readData`（`table_id`／`table_data`）與 `quest/loot/RewardTable#readData`（`rewards`、選填 `weight`）。2026-11-29 在 Ch1 Vanguard 登記遊戲內確認：領取時出現選擇畫面，只拿到選的那一項。

```snbt
{
  id: "1A00000000000007"
  table_data: {
    rewards: [{
      id: "6E0000000000010B"
      item: "simplyswords:iron_longsword"
      type: "item"
    }]
  }
  title: "挑一把前鋒武器"
  type: "choice"
}
```

## FTB Quests 隨機獎勵與共用 reward table

2026-12-02 在「遺物鑑定所」遊戲內確認（ftb-quests-forge-2001.4.22）：交出頭像後從共用的表抽 1 個飾品；`can_repeat: true` 的任務領完獎勵會重置，可以再交一次。所以**可重複的任務不能當別的任務的前置**：它一重置，後面的任務就跟著鎖回去（2026-12-15 Project Maintainer 遊戲內發現，失竊軍械的打造單；存檔的 `completed` 裡沒有它，`Quest#checkRepeatable` 會呼叫 `forceProgress`）。

表放在 `config/ftbquests/quests/reward_tables/<id 小寫>.snbt`。這是 FTB Quests 自己存檔的寫法（dedicated server 載入再存回後內容完全不變），`type` 省略時就是 `item`，`weight` 預設 1：

```snbt
{
	id: "6F000000000000A1"
	loot_size: 1
	order_index: 0
	rewards: [
		{ item: "artifacts:anglers_hat" }
		{ item: "artifacts:whoopee_cushion", weight: 0.5f }
	]
	title: "遺物鑑定所：基本池"
}
```

任務用 `type: "random"` 加 `table_id` 引用。`table_id` 是表的 16 位 hex ID 轉成十進位的 long（`6F000000000000A1` → `7998392938210001057L`）。表的 ID 要選 `8000000000000000` 以下，不然轉成 long 會變負數：

```snbt
{
	can_repeat: true
	rewards: [{
		id: "7F00000000000030"
		table_id: 7998392938210001057L
		type: "random"
	}]
	tasks: [{
		consume_items: true
		id: "7F00000000000010"
		item: "twilightforest:naga_trophy"
		type: "item"
	}]
}
```

來源：jar 內 `quest/loot/RewardTable#readData`（`rewards`、`weight`、`loot_size`）、`quest/reward/RandomReward#readData`（`table_id`）、`quest/Quest`（`can_repeat`）。檢查方法：server `latest.log` 的 `Loaded ... N reward tables`。

## 把任務藏起來，但照樣進行（FTB Quests）

2026-12-24 在本機 server 與 client 確認（ftb-quests-forge-2001.4.22，javap）。櫃台（`eg_guild_npc.js`）代辦的任務都這樣藏。

- **不要用章節的 `always_invisible`。** `Reward#getAutoClaimType` 會把那種章節的獎勵改成自動發放：任務一完成就領獎重置，`submitTask` 還在逐格收東西，就會從下一疊繼續扣。
- 任務的 `invisible: true` 是「完成之前看不見」，完成就會出現。適合領完馬上重置的可重複任務（六題「補發配給」）。
- 要一直看不見：任務加 `hide_until_deps_visible: true`，並依賴一題永遠看不見、但已經完成的任務。做法是兩題：`NEVER`（`invisible: true`，永不完成）與 `LOCK`（依賴 `NEVER`、`hide_until_deps_visible: true`）。`LOCK` 由 script 在玩家登入時用 `Quest#forceProgress` 完成；用 `setProgress` 不行，它的前置沒完成。
- 整章都看不見時，章節也會從側欄消失（`Chapter#isVisible`）。
- 任務搬到別的章節檔，ID 不變，進度、冷卻與領獎紀錄都會留著（用舊版存檔測過）。

## 獎勵只發給某個職業的人（FTB Quests）

`gamestage` 任務（`StageTask`）只檢查**交任務的人**，任務完成後獎勵是整隊每個人都能領，領的時候不會再檢查。2026-12-25 起職業裝備改由 `eg_class_desk.js` 發：

- 獎勵放在一題看不見、也永遠不會完成的任務（前置是 `NEVER`）。沒完成的任務，任務書和「全部領取」都領不到。
- script 先檢查賺到它的那題完成了沒、玩家的職業對不對，再呼叫 `TeamData#claimReward(player, reward, true)`。它會標記領過並發獎，不檢查任務有沒有完成；領過的（`isRewardClaimed`）不會再發。
- 紀錄是「玩家＋獎勵 ID」。獎勵搬到別的任務時 ID 不要變，舊存檔領過的才認得。
- `gamestage` 任務的 `stage` 讀的是原版 entity tag，所以 `/tag` 加的 tag（例如 `eg.class.registered`）也能當條件。櫃台做完一件事就 `/tag` 加一個 tag，書上的任務會自己打勾，整隊都算（`職業登記`、`eg.forged.*`）。

## FTB Quests 章節群組

`config/ftbquests/quests/chapter_groups.snbt` 列出群組，章節的 `group` 填群組 ID；`group: ""` 的章節在最上面（主線），群組在下面。群組只有 `id` 與 `title`（jar 內 `quest/ChapterGroup`）。2026-12-02 依 Yoi 回饋把「遺物鑑定所」移進「公會設施」群組；群組的顯示還沒在遊戲內確認。

```snbt
{
	chapter_groups: [{
		id: "6F00000000000002"
		title: "公會設施"
	}]
}
```

## FTB Quests 結構任務（`structure`）

2026-12-06 `/smoke` 遊戲內確認（ftb-quests-forge-2001.4.22，main `24509d0`）：走進結構範圍內，任務自動打勾。`structure` 填結構 ID（不是 tag），Ch3「探險部：地城實習」用的是 Dungeon Crawl 的地城：

```snbt
tasks: [{
	id: "3D00000000000007"
	structure: "dungeoncrawl:dungeon"
	title: "走進地城"
	type: "structure"
}]
```

測試時可以用 `locate structure <結構 ID>` 找位置，再 `tp` 過去。

## FTB Quests 看著方塊（`observation`）

2026-12-12 Project Maintainer 遊戲內確認（ftb-quests-forge-2001.4.22，branch `claude/logistics-facilities` 的 `72f8e55`）：擺好方塊，準星對著它約 1 秒，任務自動打勾。鍵名來自 jar 的 `ObservationTask#writeData`：`timer` 是 long（tick），`observe_type` 是 `ObserveType` 的序號（`BLOCK` = 0、`BLOCK_TAG` = 1），`to_observe` 是方塊 ID。「後勤設施」的進駐任務（`scripts/build_facilities.py`）：

```snbt
tasks: [{
	id: "4600000000000002"
	observe_type: 0
	timer: 20L
	title: "看著本部的烹飪鍋"
	to_observe: "farmersdelight:cooking_pot"
	type: "observation"
}]
```

只確認玩家看過那個方塊，不檢查方塊擺在哪裡。

## FTB Quests 用 tag 當結構或方塊條件

2026-12-20 Project Maintainer 遊戲內試玩（單人，commit `05f464f`，ftb-quests-forge-2001.4.22）。來源是 jar 的 `StructureTask#setStructure` 與 `ObservationTask$ObserveType`（javap）。

- 結構：開頭加 `#`，例如 Ch0「有人來過」的 `structure: "#minecraft:ruined_portal"`，各種廢棄傳送門都算。
- 看著方塊：`observe_type: 1`，`to_observe` 寫方塊 tag，不用加 `#`，例如 `farmersdelight:wild_crops`、`minecraft:banners`。

## FTB Quests 發寫好的書與藥水

同一次試玩。

- 書：`item: { Count: 1, id: "minecraft:written_book", tag: { author, title, pages } }`，`pages` 每一頁是一段文字元件 JSON，例如 `"{\"text\": \"第 1 天\\n\\n今天報到。\"}"`（換行寫 `\\n`）。
- mod 的藥水效果也能用原版藥水瓶發：`tag: { Potion: "irons_spellbooks:instant_mana_two" }`。

## KubeJS 有效果的食物

同一次試玩（`kubejs/startup_scripts/eg_dragon_hunt_bento.js`，`FoodBuilder`，kubejs-forge-2001.6.5-build.26）。`event.create(id).food(food => food.hunger(12).saturation(0.8).alwaysEdible().effect('minecraft:resistance', 3600, 0, 1))`，`effect` 的參數是效果、tick、等級（0 是 I）、機率。

## FTB Quests 任務形狀與大小（`shape`、`size`、`hide_dependency_lines`）

2026-12-12 Project Maintainer 遊戲內確認（ftb-quests-forge-2001.4.22，PR #259 的「公會設施」版面）：形狀、大小和隱藏連線都照設定顯示。鍵名來自 jar 的 `Quest#readData`；形狀名稱是 jar 內 `textures/shapes/` 的資料夾名稱（`circle`、`diamond`、`gear`、`heart`、`hexagon`、`none`、`octagon`、`pentagon`、`rsquare`、`square`）。

```snbt
		hide_dependency_lines: true
		shape: "hexagon"
		size: 1.2d
```

- `hide_dependency_lines: true` 只是不畫連到這個任務的線，依賴照舊。
- 公會設施用三層：入口 `octagon` 1.6、分類 `hexagon` 1.2、項目 `circle` 0.8（`scripts/build_contracts.py` 的 `SHAPES`）。主線 Ch0–6 用四層：開頭與終章 `octagon` 1.4、Boss 與討伐令 `hexagon` 1.1、驗收等里程碑 `diamond` 0.95、其他 `circle` 0.9。
- `scripts/check_quests.py` 的重疊與連線檢查會照 `size` 縮放，並略過 `hide_dependency_lines` 的任務。

## ID 開頭不能是 `8`–`F`

FTB Quests 2001.4.22 的 jar 內 `quest/QuestObjectBase#parseCodeString` 用 `Long.parseLong(id, 16)` 解析 ID（`javap` 確認）。這是有正負號的 long，`8000000000000000` 以上會丟例外，例外被吃掉後回傳 0。

- 2026-12-06 `/smoke` 確認：`ftbquests change_progress <玩家> complete 3C00000000000001` 可以用，`… complete EE00000000000301` 回傳 `Invalid Object ID`。
- 2026-12-12 本機 dedicated server 確認：載入任務檔時，`BaseQuestFile#readID` 拿到 0 就用 `Math.abs(random.nextLong())` 換一個隨機 ID 並 `markDirty`，server 存檔時寫回 snbt。例如章節 `C000000000000002` 變成 `22877C6C907F6027`。pack 更新時 packwiz 用 repo 的版本蓋回去，ID 又重配一次，玩家在這些任務的進度和冷卻就不見了。

所以所有 ID（章節、quest、task、reward、reward table）的第一個字元只能是 `0`–`7`。`scripts/check_quests.py` 會擋開頭 `8`–`F` 的 ID。2026-12-12 已把 repo 裡原本的 `8A…`、`9A…`、`C0…`–`C3…`、`EE…` 等 ID 換掉（`8A`→`58`、`9A`→`59`，其餘清掉最高位元，例如 `EE…`→`6E…`、`C1…`→`41…`）。

## FTB Quests 指令獎勵發放 mod 物品

2026-11-29 在 Ch1 Arcanist 登記遊戲內確認：結構複雜的物品可以改用 mod 自己的指令產生，避免手寫 NBT。例如 Iron's Spells 的捲軸：

```snbt
{
  auto: "disabled"
  command: "createScroll irons_spellbooks:slow 1"
  elevate_perms: true
  id: "6E00000000000109"
  type: "command"
}
```

`createScroll <spell> <level>` 把捲軸給執行指令的玩家（jar 內 `io/redspace/ironsspellbooks/command/CreateScrollCommand`）。

**等級上限要在有人進過 server 之後才對。** 2026-12-08 在本機 dedicated server 的 console 測：剛啟動時所有法術的上限都是 1，`createScroll irons_spellbooks:thunderstorm 5` 回 `Create failed. Max level of thunderstorm is 1`，魔法飛彈也一樣。執行 `reload` 之後就恢復成 jar 的預設值，雷暴 5 級成功，魔法飛彈到 11 級才失敗（上限 10）。原因是 `AbstractSpell#getMaxLevel` 讀 `SpellConfigManager` 的表，表裡沒有這個法術時會退回全域預設值 1，而這張表要等到 datapack 同步（`OnDatapackSyncEvent`：`/reload` 或玩家加入）才會建好（irons_spellbooks-1.20.1-3.16.4，javap）。玩家在遊戲裡領任務時已經加入了，所以不受影響；**在 console 測 1 級以上的捲軸前，要先 `reload`**。

## Jupiter 設定檔（Ice and Fire CE）

2026-11-29 遊戲內確認：Jupiter 的 JSON 設定只寫要覆寫的項目即可，其他維持預設。格式是 `{"<group>": {"<key>": <value>}}`，group 與 key 取自 mod 的設定類別（例如 `IafCommonConfig$WorldGenConfig`）。

```json
{
  "worldgen": {
    "dangerousDistanceLimit": 2000.0
  }
}
```

確認方法：遊戲內「模組 → 設定」畫面顯示的值。檔案沒被改寫不代表設定生效；Jupiter 解析失敗時會用預設值整份覆寫檔案。

## FancyMenu 主選單版面（3.11.0）

2026-12-06 `/smoke` 遊戲內確認（macOS，GUI 自動縮放）：`config/fancymenu/customization/egsf_title_screen.txt` 只寫需要的鍵就能載入，缺少的鍵用預設值（`ElementBuilder` 遇到 null 就跳過）。

- 主選單要寫進 `config/fancymenu/customizablemenus.txt` 才會套用：`net.minecraft.client.gui.screens.TitleScreen {\n}`。
- 背景：`menu_background { background_type = image ... image_path = [source:local]/config/fancymenu/assets/<檔名>.png }`，加上 `customization { action = backgroundoptions  keepaspectratio = true }` 會保持比例鋪滿。
- 原版按鈕：`vanilla_button { element_type = vanilla_button  instance_identifier = mc_titlescreen_singleplayer_button  anchor_point = top-left  x = … }`。隱藏用 `anchor_point = vanilla` 加 `is_hidden = true`。ID 有 `mc_titlescreen_{singleplayer,multiplayer,options,quit,language,accessibility,realms}_button`、`forge_titlescreen_mods_button`、`minecraft_logo_widget`、`minecraft_splash_widget`。
- 按鈕材質：`backgroundnormal`／`backgroundhovered` 加 `nine_slice_custom_background = true`。語言與協助工具按鈕的圖示畫在原版材質上，不要換材質。
- 文字：`element { element_type = text_v2  source_mode = direct  source = <文字> }`。
- **Ice and Fire 會蓋掉主選單**：它預設換成自己的書本主選單，要在 `config/iceandfire/iaf-client.json` 關掉 `customMainMenu`。Create 會在按鈕列插一顆設定按鈕，用 `create-client.toml` 的 `mainMenuConfigButtonRow = 0` 關掉。

## KubeJS 移除配方

2026-11-29 遊戲內確認（kubejs-forge-2001.6.5）。用配方 ID 移除：

```js
ServerEvents.recipes(event => {
  event.remove({ id: 'tacz:gun_smith_table' })
})
```

mod 自訂的配方類型也適用，例如 Iron's Spells 的煉藥釜（`irons_spellbooks:alchemist_cauldron/brew_rare_ink`，2026-11-29 確認）。確認方法：`latest.log` 的 KubeJS 行會寫 `Added 0 recipes, removed 1 recipes, ... with 0 failed recipes`。配方 ID 是 jar 內 `data/<namespace>/recipes/<path>.json` 的路徑。

- 帶 `conditions: [{type: "forge:mod_loaded", ...}]` 的配方，對應 mod 沒裝時根本不會載入，`event.remove` 也就刪不到（不會報錯，只是 `removed` 的數字少一）。刪之前先看配方 JSON 有沒有 `conditions`。2026-12-02 在 `createtaczauto:ray_gun_ammo` 上確認。

## KubeJS 新增其他 mod 的配方（`event.custom`）

2026-12-02 遊戲內確認（kubejs-forge-2001.6.5）：pack 沒有 KubeJS 的 Create addon，所以用核心的 `event.custom` 直接寫 Create 的配方 JSON。鍵名照抄 mod jar 內同類型的配方（這裡是 `create-1.20.1-6.0.8.jar` 的 `data/create/recipes/mixing/dough_by_mixing.json`）。`.id()` 給配方固定的 ID。

```js
ServerEvents.recipes(event => {
  event.custom({
    type: 'create:mixing',
    ingredients: [
      { tag: 'forge:dyes/black' },
      { item: 'minecraft:glass_bottle' },
      { item: 'minecraft:lapis_lazuli' },
      { item: 'minecraft:redstone' },
      { item: 'minecraft:redstone' }
    ],
    results: [{ item: 'irons_spellbooks:common_ink', count: 1 }]
  }).id('egsf:mixing/common_ink')
})
```

確認方法：`latest.log` 的 KubeJS 行 `Added 1 recipes`，JEI 在機械攪拌器底下看得到配方，實際拌得出成品。

2026-12-09 `/smoke` 再確認（單人，commit `ce26789`，`eg_dragonsteel.js`）：下面這些類型照同樣的方式寫，JEI 都顯示在對應的機器底下，`latest.log` 的 `Added N recipes` 數量對得上。鍵名來源是 `create-1.20.1-6.0.8.jar` 的 `milling/bone.json`、`compacting/blaze_cake.json`、`deploying/cogwheel.json`、`sequenced_assembly/precision_mechanism.json`。

- `create:crushing`：`ingredients`、`processingTime`、`results`（`count`、`chance`）。
- `create:compacting`：同一個物品要幾個就在 `ingredients` 放幾次。
- `create:deploying`：`ingredients` 第一個是底下的物品，第二個是機械手拿的，可以寫 `tag`。
- `create:sequenced_assembly`：`ingredient`、`loops`、`results`、`sequence`（每一步是完整的 deploying／pressing 配方，第一個 ingredient 與 result 都是過渡物品）、`transitionalItem`。過渡物品可以是 KubeJS 註冊的一般物品（`egsf:incomplete_dragonsteel_blank_<元素>`）。
- `iceandfire:dragonforge`（Ice and Fire CE 1.2.7，鍵名來自 jar 的 `data/iceandfire/recipes/dragonforge/*.json`）：`dragon_type`、`cook_time`、`input`、`blood`、`result`。JEI 顯示在對應元素的龍爐底下，實際灌注出龍鋼錠。

2026-12-19 `/smoke` 在機器上實際跑過（單人，commit `5fef009`，`eg_tacz_mags.js`）：`create:sequenced_assembly` 裡的 `create:deploying` 與 `create:pressing`，`loops` 1 和 2 都對。輸入用 Forge 的 `{ type: 'forge:partial_nbt', item, nbt }` 比對 NBT（例如 `nbt: '{AttachmentId:"tacz:shotgun_extended_mag_1"}'`），成品的 `results` 可以帶 `nbt` 字串。

只有 JEI 顯示、還沒在機器上實際跑過的：crushing、compacting。

## KubeJS 覆蓋其他 mod 的 client 資源（`kubejs/assets`）

2026-12-04 遊戲內確認（kubejs-forge-2001.6.5，#96）：`kubejs/assets/<namespace>/<路徑>` 會被當成資源包載入，而且優先於 mod jar 自己的 assets，所以放同路徑的檔案就能取代 mod 的材質、模型或 shader，不用另外裝資源包 mod。來源是 KubeJS 的 `client/KubeJSResourcePackFinder`、`GeneratedClientResourcePack`。

```text
kubejs/assets/twilightforest/shaders/core/aurora/aurora.fsh
```

確認方法：Twilight Forest 4.3.2508 原本的 `aurora.fsh` 會讓 Intel 內顯驅動（Windows、Iris Xe、`32.0.101.7088`／`7092`）在啟動時崩潰（`igxelpicd64.dll`，`glLinkProgram`）。放入改過的副本後，同一台電腦、同一個驅動可以正常進遊戲。

- 這個資料夾也會跟著 `packwiz refresh` 進 `index.toml`，client 和 server 都會裝，server 只是用不到。
- 覆蓋的是 mod 某個版本的檔案。升級那個 mod 時要重新比對原檔，上游改過就要重做或刪掉這份覆蓋。
- 複製 mod 的檔案前先確認授權允許修改後散布，並在檔頭註明來源與修改內容。

GUI 材質也一樣可以蓋。2026-12-12 Project Maintainer 遊戲內確認（Lightman's Currency 2.3.0.6，#251）：`scripts/art/build_lc_gui.py` 產生的 48 張 `kubejs/assets/lightmanscurrency/textures/gui/**.png` 取代了原本的灰色介面。販賣機、ATM、交易終端、分頁和按鈕都換成羊皮紙配金框，版面沒有錯位。

- PNG 沒辦法在檔頭寫註解，所以來源、授權和修改內容寫在產生它的 script 開頭，並在 `COMPATIBILITY.md` 那個 mod 的條目註明。
- 圖檔要跟原圖同尺寸、同版面。mod 用固定座標從圖上切出按鈕和分頁，尺寸或位置一變就會切錯。用 script 從 jar 讀原圖、只換顏色最保險。
- 換之前先用 javap 查 mod 怎麼畫這張圖：文字顏色（決定底板能多深）、九宮格的邊框寬度（決定角飾能多大）、上下兩半各代表什麼狀態。Lightman's 的查法寫在 `build_lc_gui.py` 開頭。


## 已驗證的實例（v0.7.x）

以下 gate 曾以上述格式完成，可作為撰寫新 gate 的參考：

| 版本 | Chapter | 驗證過的流程 |
| --- | --- | --- |
| v0.7.1-alpha | 3 | Blaze kill task → 領取獎勵 → `eg.chapter.3.first_hunt` |
| v0.7.2-alpha | 4 | torch／bread／arrow 補給 + zombie／skeleton kill tasks → `eg.chapter.4.first_defense` |
| v0.7.3-alpha | 5 | rotten_flesh／bone／spider_eye／paper 樣本 + zombie／skeleton／spider kill tasks → `eg.chapter.5.calamity_foreshadowing` → `eg.gate.calamity_reported` |

這些都是 FTB Quests 任務層的 MVP gate，不是 wave、raid、Guild Threat、Dragon Disaster 或裝備鎖系統。各版本的說明見 [`CHANGELOG.md`](../../CHANGELOG.md)。

## KubeJS 呼叫原版方法的陷阱

遊戲內已確認（2026-11-29，kubejs-forge-2001.6.5、rhino-forge-2001.2.3）：

- **Server script**（例如 `PlayerEvents`、`GameStageEvents` 的 handler）：Mojang 名稱可以用（`player.getMaxHealth()` 正常），SRG 名稱反而找不到（`m_21233_` 丟出 `Cannot find function`）。
- **Startup script 的 `ForgeEvents.onEvent`**：`DamageSource` 上的原版方法全部找不到，Mojang 名稱和 SRG 名稱都一樣（`getEntity`／`m_7639_`／`getMsgId`／`m_19385_` 都是 `undefined`）。只有 `String(source)` 可以用，輸出 `DamageSource (<msgId>)`，例如 `DamageSource (inWall)`。
- KubeJS 的 `EntityEvents.hurt` 只能讀傷害（`getDamage()`），不能改。要調整武器傷害，改在 server script 的 `EntityEvents.spawned` 裡處理投射物本身（例如 `arrow.setBaseDamage()`），並用 `entity.getPersistentData()` 做標記，避免 chunk 重新載入時重複套用（2026-11-29 遊戲內確認，`kubejs/server_scripts/eg_gunner_arrows.js`）。
- 在 Forge event listener 裡沒有被攔下的例外，會讓 server 直接 crash；KubeJS 自己的事件只會寫 log。
- Rhino：區塊（`if`、`try`、`for` 等的 `{ }`）裡宣告的 `const`，如果被區塊內的箭頭函式（例如 `forEach` 的 callback）引用，同一段程式第二次執行時會丟出 `redeclaration of var`。同樣的 `const` 沒被 closure 引用，或放在函式最外層再被 closure 引用，都正常。做法：需要被 closure 引用的變數，放在一般函式的最外層宣告；handler 的 `try/catch` 只包住呼叫。2026-12-06 在本機 dedicated server 用測試 script 確認三種寫法（`eg_gunner_threat.js` 每分鐘報錯就是這個原因）。2026-12-07 又踩到一次：`EntityEvents.spawned` 的 handler 在 `try` 裡宣告 `const entity`，再被 `scheduleInTicks` 的箭頭函式引用，每一隻生成的怪都報錯。錯誤被 `try/catch` 接住，server 照樣啟動成功，是 smoke test grep `logs/kubejs/server.log` 才抓到的（`eg_gateways.js`）。
- 更廣的情況（2026-12-10 用探針在本機 server 確認，每種寫法各呼叫兩次）：函式裡**只要任何地方有箭頭函式**，宣告在區塊裡、而且有執行到的 `const`，**第一次執行就會**丟 `redeclaration of var`，就算那個 `const` 沒有被任何 closure 引用、箭頭函式在另一個區塊也一樣。同樣的 `const` 放在函式最外層就正常。`eg_thunder_guns.js` 的雷弦落雷從 #215 起就是這樣一直沒觸發（銃士霆鳴的分支沒有區塊裡的 `const`，所以正常）。dedicated server 的 smoke test 抓不到，要有人射中東西才會跑到。做法：有箭頭函式的函式，`const`／`let` 一律放最外層。
- 精確的邊界（2026-12-10 把 pack 的 `rhino-forge-2001.2.3-build.10.jar` 拿出來，用 Java 直接跑 24 種寫法，每種呼叫兩次）：
  - 會爆：`if`／`else`／`for` 本體／`while`／`try`／`case x: { }`／單獨 `{ }` 裡的 `const`（解構也算）。箭頭函式 handler 本身也算「有箭頭函式的函式」，只要它**裡面**再包一個箭頭函式（例如 `forEach`）。外層函式的區塊 `const`，只要內層的一般 `function` 裡有箭頭函式，也會爆。檔案最外層的區塊 `const` 在載入時就會爆。
  - 不會爆但值是錯的：`for`／`while` 迴圈裡的 `const`，每一圈都停在第一圈的值，沒有任何錯誤訊息。要用 `let`，或把整圈的內容抽成函式（2027-01-02 用探針確認，供電座因此多扣了電，銃士的狙擊套從來沒有隱匿效果）。`check_kubejs_rhino.py` 會抓。
  - 不會爆：`let`（就算被 closure 引用）、`for (let i …)`／`for (const x of …)` 的迴圈開頭、`catch (e) { }` 裡的 `const`、`case x:` 後面沒有大括號的 `const`、裡面沒有箭頭函式的箭頭函式。
  - 2026-12-11 推翻「裡面沒有箭頭函式的箭頭函式不會爆」：在 KubeJS 裡，`ForgeEvents.onEvent` 的 callback 在 `try` 裡宣告 `const stack`、`PlayerEvents.tick` 的 callback 在 `try` 裡宣告 `const player`，裡面都沒有箭頭函式，第一次觸發正常，之後每次都丟 `redeclaration of var`（`eg_guild_gear_sockets.js`、`eg_guild_gear_affix_lock.js`，#230）。用 Java 直接跑 Rhino 的探針沒重現，原因未查明。所以 callback（箭頭函式或 function 運算式）本體的巢狀區塊（含 `catch`）裡，`const`／`let` 一律不用：邏輯抽到具名的一般 function，callback 只負責呼叫。
  - `scripts/check_kubejs_rhino.py` 照這份邊界檢查，CI 會跑（#220）。它第一次跑就抓到 `eg_thunder_bow_aim.js` 的 tick handler 在 `try` 裡宣告 `const level`，client.log 每次啟動都有 `redeclaration of var level`，拉弓姿勢其實沒執行（#221 修正）。
  - 自己跑探針：classpath 放 rhino jar 和 Prism `libraries` 裡的 `gson-2.10.1.jar`，用 `Context.enter()` 加 `cx.initSafeStandardObjects()`（`initStandardObjects()` 會丟 `NotImplementedException`），再 `evaluateString`。
- 實體的 `moveTo(x, y, z)` 在 server script 會丟 `The choice of Java method ... m_6027_ matching JavaScript argument types (number,number,number) is ambiguous`：`Entity` 有好幾個接三個數字的方法，Rhino 分不出來。改傳一個 `Vec3`：`entity.moveTo(new Vec3(x, y, z))`（`Java.loadClass('net.minecraft.world.phys.Vec3')`）。2026-12-10 本機 server 探針確認（`eg_thunder_guns.js` 的 `thunderStrike`：出現閃電，目標扣 8 點）。
- 同一類問題也發生在「傳實體」和「傳 `Vec3`」兩種版本並存的方法：KubeJS 會把實體自動轉成座標，Rhino 就分不出來。例如 Iron's 的 `Utils.hasLineOfSight(level, a, b, true)` 丟 `is ambiguous`。用完整簽名在類別上呼叫：`Utils['hasLineOfSight(net.minecraft.world.level.Level,net.minecraft.world.entity.Entity,net.minecraft.world.entity.Entity,boolean)'](level, a, b, true)`。2026-12-10 本機 server 探針確認（`eg_frost_staff.js` 的 `frostDamage`：鐵魔像 100 → 92）。
- Iron's 的施法事件：server script 用 `ISSEvents.spellOnCast(event => ...)`（KubeJS Iron's Spells），`event.getEntity()` 是施法的玩家，`String(event.getCastSource())` 是 `SPELLBOOK`、`SCROLL`、`SWORD`、`MOB`、`COMMAND` 或 `NONE`。用 `AbstractSpell.onCast` 直接放的法術不會發這個事件。2026-12-10 Project Maintainer 遊戲內確認（#218，`eg_frost_staff.js`：拿著冰龍鋼法器用法術書施法，觸發冰霜波並扣血）。
- `Math.PI` 是 `undefined`（`Math.random()`、`Math.cos()`、`Math.round()` 都正常）。`Math.random() * 2 * Math.PI` 會變成 NaN，用 NaN 組出來的指令座標無效，指令也不會報錯。要用到 π 就寫常數，例如 `const DRAGON_FULL_TURN = 6.283185307179586`。2026-12-07 `/smoke` 用測試 script 逐項印出確認；RC 時 Ch5 的火龍沒有從遠方飛來就是這個原因（`eg_dragon_finale.js` 的 `summonDragon`）。`node --check` 抓不到；2026-12-23 起 `scripts/check_kubejs_rhino.py` 會擋 `Math.PI`（CI 也會跑），其他 NaN 還是只能在 server 上印出來看。
- KubeJS 的 `event.cancel()`（以及 `exit`、`success` 這類）是靠**丟出 `EventExit` 例外**結束 handler 的。把它放在 `try` 裡面，例外會被自己的 `catch` 接住，事件沒有被取消，log 只會出現 `JavaException: dev.latvian.mods.kubejs.event.EventExit`。`cancel()` 要放在 `try` 外面、handler 的最後一行。2026-12-08 用聊天探針確認。
- `PlayerEvents.chat` 的 handler 跑在 `Worker-Main` 執行緒，不是 server 主執行緒。要動世界（施法、生成、下指令），用 `server.scheduleInTicks(1, ...)` 排回主執行緒。2026-12-08 從 log 的執行緒名稱確認。
- Java 的多載方法如果參數型別被 KubeJS 自動轉換弄得模稜兩可（例如 Iron's 的 `SpellRegistry.getSpell(String)` 和 `getSpell(ResourceLocation)`，字串兩邊都對得上），Rhino 會丟 `The choice of Java method ... is ambiguous`。用簽名指定版本：`SpellRegistry['getSpell(java.lang.String)'](id)`。2026-12-08 遊戲內確認（`eg_elemental_surge.js`）。
- 護甲算完之後再改傷害：startup script 用 `net.minecraftforge.event.entity.living.LivingDamageEvent` 的 `setAmount`。傷害類型用 `String(event.getSource().getType())`，`getMsgId()` 不存在。2026-12-24 遊戲內確認（`eg_soul_lantern.js`）。
- `player.rayTrace(5)`：`block`（KubeJS 方塊）、`facing`（`'up'` 是頂面）、`hitY`。視線檢查用 `level.clip(new ClipContext(from, to, 'collider', 'none', entity)).getType()`，`MISS` 是沒擋住。2026-12-24 遊戲內確認（`eg_prowler_turret.js`）。
- client 畫光束與軌跡：`RenderType.lightning()`，頂點只有座標與顏色（0～1 的小數），用 `endBatch(RenderType.lightning())` 收尾。兩層疊在一起時，把上面那層往鏡頭拉近一點，不然會閃爍。2026-12-24 遊戲內確認。
- 用 `server.runCommandSilent('attribute ... modifier add ...')` 加屬性，遊戲裡沒有任何效果（玩家資料裡沒有 modifier）。改用 KubeJS 的 `player.modifyAttribute(attributeId, id, amount, operation)`／`player.removeAttribute(attributeId, id)`；`operation` 用小寫的 enum 名稱：`addition`、`multiply_base`、`multiply_total`。

- 本機 server 沒有真人在線時，`ServerLevel` 過 300 tick 就停止更新實體（箭停在半空、怪不會移動），除非有強制載入的區塊。用假玩家的探針要先下 `forceload add`。2026-12-19 本機 server 探針確認。
- Ad Astra 的單一實體重力：startup script 用 `Java.loadClass('earth.terrarium.adastra.api.events.AdAstraEvents$EntityGravityEvent').register((entity, gravity) => ...)`，回傳 1 是正常重力，其他實體要原樣回傳 `gravity`。2026-12-21 本機 server 探針確認（先驅者在月球不再往上飄）。
- Ad Astra 的 `OxygenApi`、`TemperatureApi`、`GravityApi` 從 server script 呼叫時要寫完整簽名，例如 `API['setOxygen(net.minecraft.world.level.Level,net.minecraft.core.BlockPos,boolean)'](level, pos, true)`。氧氣與溫度要分開設定。2026-12-21 本機 server 探針確認。
- 讓怪走到指定位置：server script 每 10 tick 對沒有目標的怪呼叫 `mob.getNavigation().moveTo(x, y, z, 1)`，揮手用 `mob.swing('main_hand')`。有自己閒逛 AI 的怪會改走別的路，所以要重複下。2026-12-21 本機 server 探針確認（Watcher、Prowler、掠奪者、殭屍、蜘蛛；Corrupted Lunarian 走不到）。
- Waystones 的 `WaystoneTeleportEvent$Pre` 會發到 Forge event bus，startup script 的 `ForgeEvents.onEvent` 收得到。`event.setDimensionalTeleportResult(EventResult.DENY)`（`net.blay09.mods.waystones.api.EventResult`）擋下跨維度傳送。2026-12-21 本機 server 探針確認（用豬測，真人玩家沒測）。
- TaCZ 的 `GunShootEvent` 在 startup script 用 `event.setCanceled(true)` 取消，server 回傳 `FORGE_EVENT_CANCEL`，彈藥不變；維度用 `String(event.getShooter().getLevel().getDimension())` 判斷。2026-12-21 本機 server 探針確認（M16A4，client 沒測）。
- `event.custom({ type: 'ad_astra:nasa_workbench', ingredients: [14 個], result: { count: 1, id: '...' } })` 可以新增火箭配方，原配方用 `event.remove({ id: 'ad_astra:nasa_workbench/tier_1_rocket_from_nasa_workbench' })` 移除。2026-12-21 本機 server 探針確認配方讀得到。2026-12-29 本機 client 實際組出一架（`eg_rocket_parts.js`）：每格只扣 1 個，成品會噴到工作台上方，不會進背包。 一階火箭後來改在控制台組裝，pack 裡已經沒有用到這個寫法。
- `BlockState#is(TagKey)` 在 server script 會丟 `is ambiguous`。方塊的 tag 改用 KubeJS 的 `level.getBlock(x, y, z).hasTag('namespace:path')`。2026-12-22 本機 server 探針確認（`eg_road_stake.js`）。
- 實體的 `distanceToSqr(x, y, z)` 在 server script 會丟 `Can't find method ... m_20238_`，三個數字會被對到只收 `Vec3` 的版本。傳實體可以；要比座標就自己相減。2026-12-19 本機 server 探針確認。
- KubeJS 改了部分實體方法名稱（`EntityMixin` 的 `@RemapForJS`），用原版名稱會丟 `Cannot find function`：`getStringUUID` → `getStringUuid`、`getUUID` → `getUuid`、Forge 的 `getPersistentData` → `getForgePersistentData`、`getType` 另有 KubeJS 版本（回傳字串 ID）。`addTag`、`getTags`、`getHealth`、`getMaxHealth` 沒有改名。2026-11-30 遊戲內確認 `getStringUUID` 不存在。
- `DamageSource` 在 server script 也被 KubeJS 改了名字（`core/mixin/common/DamageSourceMixin` 的 `@RemapForJS`）：`getEntity` → `getActual`（真正的攻擊者，例如開槍的玩家）、`getDirectEntity` → `getImmediate`（直接打中的東西，例如子彈）、`getMsgId` → `getType`，另外有 `getPlayer()`（攻擊者是玩家才有值）。2026-12-06 `/smoke` 確認原版名稱不存在：`EntityEvents.hurt` 裡 `event.getSource().getEntity()` 丟出 `Cannot find function getEntity in object DamageSource (tacz.bullet)`。`getActual` 等新名稱是從 jar 查到的，用上之後再補遊戲內確認。
- server script 共用同一個 scope：一支 script 可以呼叫另一支 script 的函式，但只能在事件裡呼叫，不能寫在檔案最上層（載入順序是檔名字母序）。2026-12-06 `/smoke` 確認：`eg_classes.js` 在事件裡呼叫 `eg_difficulty_tiers.js` 的 `diffPlayerTier`，前鋒的段數加成正確（第 5 段：最大生命 41、韌性 5，重連與重生後保留）。因為共用 scope，最上層的名稱跨檔不能重複：2026-12-21 `const LAPIS` 和 `function skRally` 都撞過，`scripts/check_kubejs_rhino.py` 會檢查。
- Immersive Armors 的防具屬性在建構時就做成不可變的 `ImmutableMultimap`，`ItemEvents.modification` 加不進去。要給穿整套的人加屬性，改成在玩家身上加：每 20 tick 檢查穿著，用 `player.modifyAttribute(..., 'multiply_base')`。2026-12-06 `/smoke` 確認：穿滿戰士甲 `irons_spellbooks:spell_resist` 是 1.1；同一件防具放在 Cosmetic Armor 的裝飾欄不會被算進去（`eg_vanguard_spell_resist.js`，2026-12-08 法術抗性改綁職業後移除，做法仍然有效）。
- `entity.getPersistentData()` 拿到的是 **KubeJS 自己的資料**，不是 Forge 的 persistent data：KubeJS 用 `@RemapForJS("getPersistentData")` 蓋掉了這個名字（`core/WithPersistentData`）。要讀其他 mod 寫在 Forge persistent data 的值，從實體 NBT 讀：`entity.nbt.getCompound('ForgeData')`（`core/EntityKJS#kjs$getNbt`）。2026-11-30 遊戲內確認：原本的寫法讀不到 Invasion 的 `invmodWaveNumber`，也沒有任何錯誤。

- 讀物品的 NBT 用 KubeJS 的 `.nbt`（`String(stack.nbt)` 再用正規表示式取值），不要用原版的 `getTag()`：在 startup script 的 `ForgeEvents` handler 裡丟 `Cannot find function getTag`。2026-12-11 本機 server 探針確認（`eg_guild_gear_sockets.js` 的 `gsOnCanSocket`，#236）。錯誤被 `try/catch` 接住，結果看起來就像 script 沒效果，要看 `logs/kubejs/startup.log` 的 ERROR。
- 呼叫 Java 方法、參數要 `ItemStack` 時，`Item.of('id{nbt}')` 把 ID 和 NBT 寫在同一個字串會被整串當成 ID，丟 `Non [a-z0-9/._-] character in path of location`。分開寫：`Item.of('id', '{nbt}')`。2026-12-11 本機 server 探針確認。
- `new SimpleContainer(3)` 在 Rhino 會配到 `SimpleContainer(ItemStack...)`，做出 1 格的容器。要 3 格就直接傳三個物品：`new SimpleContainer(ItemStack.EMPTY, a, b)`。2026-12-11 本機 server 探針確認。

規則：

- 優先使用 KubeJS 自己的方法（`stages`、`getProfile()`、`getServer()`、`isPlayer()`、`modifyAttribute`）。
- 能用 server script 解決就不要用 startup script 的 `ForgeEvents`：server script 會 remap 原版方法名稱，也能 `/reload`。
- 真的要用 Forge event handler 時一律包 `try/catch`，出錯時只寫 log。
- SRG 名稱可以用 Prism 的 `client-1.20.1-*-mappings.txt`（Mojang → 混淆）對照 `mcp_config-1.20.1-*-mappings-merged.txt`（混淆 → SRG）查到。
- `level.players()` 不能用：KubeJS 的 `getPlayers()` 讓 `players` 變成清單，蓋掉同名方法，錯誤是 `It is not a function, it is "object"`。改用 `level.getPlayers()`（2026-12-19 client log 確認）。
- 同名方法分別收 `String`、`Component`、`FormattedCharSequence` 時（例如 `GuiGraphics#drawCenteredString`、`Font#width`），KubeJS 會自動互轉，每種寫法都丟 `is ambiguous`。用 `物件['方法名(完整參數類型)'](...)` 可以指定版本，但 Rhino 會用混淆後的名稱回頭查，所以原版方法找不到，只有 mod 與 Forge 加的方法可以。在畫面上寫字用 Forge 加的 `drawString(net.minecraft.client.gui.Font,java.lang.String,float,float,int,boolean)`，回傳值是文字結尾的 x，可以拿來算寬度（2026-12-19 遊戲內確認）。
- `player.openChestGUI(...)` 會先清空玩家整個背包，關閉介面後才還原（`ServerPlayerKJS#captureInventory`，javap -c）。開著的時候手上是空的，server 當機可能掉物品。改成自己建立 `CustomChestMenu`：`playerSlots = true`、`capturedInventory = player.getInventory()`，再用 `SimpleMenuProvider` 開（2026-12-19，server 探針確認背包不變，待遊戲內確認）。
- 不要把 JS 函式傳給參數沒有型別的 Java 方法（泛型的 `register(T)` 編譯後是 `Object`，例如 Better Combat 的 `BetterCombatClientEvents.ATTACK_START.register`）。KubeJS 不知道要轉成哪個介面，會原封不動傳進去，之後呼叫時丟 `ClassCastException` 讓遊戲崩潰，函式裡的 `try/catch` 攔不到。改成每 tick 讀狀態，或用參數有寫明介面的方法（2026-12-19 crash report）。
- 拿雙手武器時，Better Combat 會讓 `getOffhandItem()` 回傳空的。要讀真正的副手格，用 `player.getInventory().getItem(40)`（2026-12-19 server 探針確認）。

## KubeJS 物品觸發的主動技能（嘲諷）

2026-12-02 遊戲內確認（`kubejs/server_scripts/eg_vanguard_war_cry.js`，kubejs-forge-2001.6.5）：

- `ItemEvents.rightClicked('minecraft:goat_horn', event => ...)`：第一個參數可以指定物品 ID，只監聽這個物品（`ItemEvents.RIGHT_CLICKED` 帶 `SUPPORTS_ITEM`）。`event.getEntity()` 是玩家，`event.getItem()` 是手上的 `ItemStack`。物品在冷卻中時，這個事件不會觸發。
- `player.level.getEntitiesWithin(player.getBoundingBox().inflate(半徑))`：取範圍內的實體，回傳 `EntityArrayList`，可以直接 `forEach`。
- `entity.isMonster()`：生物分類是 `MONSTER` 才回傳 `true`。鐵魔像（`MISC`）、村民、被馴服的動物都是 `false`，適合拿來當「只影響敵人」的白名單。
- `mob.setTarget(player)` 可以改變怪物的攻擊目標，但被別人打到後 `HurtByTargetGoal` 會立刻把目標換掉。2026-12-02 `/smoke` 實測：每 20 tick 用 `scheduleInTicks` 重設一次不夠，殭屍被鐵魔像打到後會在兩個目標之間來回擺頭。要用 `ServerEvents.tick` 每個 tick 檢查並重設（`kubejs/server_scripts/eg_vanguard_war_cry.js`）；2026-12-02 單人世界確認：被鐵魔像攻擊的怪會一直鎖定 Vanguard，不再轉頭。Ice and Fire CE 的 `iceandfire:fire_dragon` 被設定目標後會鎖定該玩家，但不會因此降落，會從空中噴火。
- **讓 Ice and Fire 的龍降落**：每個 tick 呼叫 `mob.setFlying(false)`、`mob.setHovering(false)`（`EntityDragonBase` 的 public 方法）。龍的 `move()` 會依「是否在飛或盤旋」決定 `setNoGravity`，兩者都是 false 時，龍自己的物理會打開重力而落地；直接改座標或速度會被飛行 AI 拉回去。2026-12-03 `/smoke` 確認：龍從約 y=89 不到 2 秒落到地面，過程順暢不抖動，停止設定後也沒有立刻飛回去（`eg_vanguard_war_cry.js` 的 `groundFlyer`）。
- 自然生成的龍骨骸也是 `iceandfire:fire_dragon` 實體（沒有標籤、血量很低），選擇器要加 `tag=` 才不會選錯，戰吼也會拉住它們。
- 驗證「目標有沒有被搶走」時，檢查要在重設之前、同一個 tick 裡做。在重設之後檢查（或排在跟重設同一個 tick），永遠只會看到剛設好的目標。
- 原版的 `InstrumentItem.use`（山羊角）在事件之後才設定自己的冷卻（140 tick），所以自訂冷卻要用 `scheduleInTicks(1, () => player.getCooldowns().addCooldown(item, ticks))` 晚 1 tick 再設，才不會被蓋掉。
- 判斷兩個實體是不是同一個，比對 `String(entity.getStringUuid())`。用這種比法已經確認可以正確判斷（debug log 的 `held`）。用 `===` 直接比對 Java 物件沒有測過，因為 Rhino 可能會把 Java 物件另外包一層，所以先避開。

## KubeJS 檢查玩家背包裡的物品（`PlayerEvents.inventoryChanged`）

2026-12-02 `/smoke` 遊戲內確認（kubejs-forge-2001.6.5，`kubejs/server_scripts/eg_gun_enchant_gates.js`）：物品進到玩家背包的任何一格時觸發，可以用來擋住各種來源（寶箱、釣魚、村民交易、附魔台）的物品，不用一條條管道分開處理。

```js
PlayerEvents.inventoryChanged(event => {
  const item = event.item
  if (String(item.id) !== 'minecraft:enchanted_book') return
  const replacement = item.copy()
  // ...修改 replacement 的 NBT...
  event.player.inventoryMenu.getSlot(event.slot).set(replacement)
  event.player.tell('§7[公會] ……')
})
```

- **`event.slot` 是 InventoryMenu 的格子編號，不是 Inventory 的編號**（快捷欄第一格在 Inventory 是 0，在 menu 是 36）。`KubeJSInventoryListener#slotChanged` 直接把 menu 編號傳下去（bytecode 確認）。所以要用 `player.inventoryMenu.getSlot(slot).set(stack)` 替換，不要用 `player.inventory.setItem(slot, ...)`，否則會蓋掉別格的物品。2026-12-02 在快捷欄與背包上排各測一次，都改到正確的格子，隔壁格的物品沒被動到。
- `Slot.set` 會同步到 client，也會讓同一格再觸發一次事件。替換後的物品要讓檢查直接 return，才不會無限循環。
- 只會在玩家自己的背包格觸發；物品還在箱子裡時不會。
- 修改附魔書：`item.copy()` 後用 `nbt.getList('StoredEnchantments', 10)` 取得清單，從後往前 `remove(i)`。
- `player.tell('...')` 可以送訊息給單一玩家（`§7` 顏色碼有效）。

## KubeJS 接管滑鼠左鍵、在世界裡畫發光的圖

2026-12-28 遊戲內確認（`eg_star_mark.js`、`eg_star_mark_blade.js`、`eg_arcanist_staff_model.js`，單人連本機 server）：

- **接管攻擊鍵**：startup script 監聽 `net.minecraftforge.client.event.InputEvent$MouseButton$Pre`，`event.setCanceled(true)` 之後遊戲完全不知道按過，不會挖方塊，Better Combat 也不會揮。`getAction()`：1 按下、0 放開。放開也要攔，不然按鍵狀態會對不上。
- **server 端用編號找實體**：`level.getEntity(<數字>)` 在 server 會被當成 UUID 版本而回傳 null，要用 `level.getEntity(uuid 字串)`；client 端用數字沒問題。
- **不受明暗影響的半透明圖片**：`RenderType.beaconBeam(new ResourceLocation('egsf:textures/….png'), true)`，頂點要給齊 `.vertex().color().uv().uv2(15728880).normal().endVertex()`。材質不用進圖集。會跟後面混色、不寫深度。
- `renderBuffers().bufferSource()` 裡不是固定的 render type 共用一個 builder：兩種交錯畫會丟錯，一種畫完先 `endBatch(type)`。
- 物品的半透明零件會依遠近排序，畫在玻璃「裡面」的光會被前面的玻璃蓋暗。要亮的東西等玻璃 `endBatch()` 之後再畫，並往鏡頭拉到玻璃外面。
- Better Combat 的 `weapon_attributes` 可以用 `"parent": "irons_spellbooks:graybeard_staff"` 沿用別的 mod 的揮法。
- `global.<名稱>` 跨檔案撞名，`check_kubejs_rhino.py` 抓不到。取名前先 `grep`。

## FTB Quests 任務發的附魔書

2026-12-02 遊戲內確認：用「帶 NBT 的物品獎勵」發 `minecraft:enchanted_book`，附魔寫在 `StoredEnchantments`，等級用 short（`2s`）。可以另外加自訂鍵當標記（這裡是 `egsf_guild_issued: 1b`），讓 KubeJS 分辨「任務發的」與「其他來源」；FTB Quests 存檔時會保留自訂鍵，鐵砧把書合到槍上也正常。

```snbt
item: {
	Count: 1
	id: "minecraft:enchanted_book"
	tag: {
		StoredEnchantments: [{
			id: "enchanted_arsenal:hollow_point"
			lvl: 2s
		}]
		egsf_guild_issued: 1b
	}
}
```

## KubeJS 改原版物品的名稱、稀有度與 tooltip

2026-12-06 `/smoke` 遊戲內確認（kubejs-forge-2001.6.5，前鋒戰號角）：

- **稀有度**（startup script，改完要重開遊戲）：`ItemEvents.modification(event => event.modify('minecraft:goat_horn', item => { item.rarity = 'epic' }))`。名稱顯示成附魔金蘋果那種紫色。
- **tooltip**（client script）：`ItemEvents.tooltip(event => event.add('minecraft:goat_horn', [Text.darkGray('…').italic(), Text.gold('…'), Text.gray('…')]))`，每個元素一行，接在原本的 tooltip 後面。
- **名稱**：`kubejs/assets/minecraft/lang/zh_tw.json`、`en_us.json` 放 `{"item.minecraft.goat_horn": "前鋒戰號角"}`，會和原版語言檔合併，只蓋掉這個 key。這只影響 client 顯示，server 的指令回覆仍是原版英文名稱（`Gave 1 [Goat Horn]`）。

## KubeJS 註冊自訂法杖（startup script）

2026-12-08 在本機 server 用探針印出物品的名稱 JSON 與主手屬性確認（kubejs-forge-2001.6.5，`kubejs/startup_scripts/eg_corona_staff.js`），名稱、lore、模型在遊戲畫面上的樣子還沒看過：

- `StartupEvents.registry('item', e => e.create('egsf:<id>')...)`，`.modifyAttribute('<屬性 id>', '<識別字串>', 數值, 'addition' | 'multiply_base')`：屬性 id 和運算都可以直接寫字串，加成只在主手生效（`BasicItemJS#getDefaultAttributeModifiers`）。Iron's 的法杖魔法屬性用 `multiply_base`。
- `.formattedDisplayName(Text.of({ text: '', italic: false, extra: [{ text: '日', color: 0xffd54a }, ...] }))`：名稱保留每個字的顏色，可以做漸層。lang 檔的名稱只會是單色純文字。
- **顏色要給數字或直接寫出來的字串。** 用 JS 串接出來的字串（例如 `'#' + r + g + b`）在 `Text.of` 的 map 裡會變成 `#000000`：Rhino 串接後是 `ConsString`，不是 Java 的 `String`。`color: 0xffd54a`、`color: '#ffd54a'`、`Text.of('a').color(0xffd54a)` 都正常。
- 3D 模型放 `kubejs/assets/<ns>/models/item/<id>_model.json`，物品用 `.parentModel('<ns>:item/<id>_model')` 指過去。KubeJS 會自己產生物品模型，所以不要用跟物品同名的模型檔。
- 動畫材質：`<name>.png` 把每格直向排列，旁邊放 `<name>.png.mcmeta`（`{"animation":{"frametime":3}}`）。

法杖類型（2026-12-13 Project Maintainer 遊戲內單人測試沒有問題，數值用本機 server 探針核對；`eg_corona_staff.js`、`eg_frost_staff.js`）：

- 法杖用 `event.create('<id>', 'irons_spells_js:staff')` 註冊（KubeJS Iron's Spells 的 `CustomStaff`，繼承 Iron's 的 `StaffItem`）。一般 KubeJS 物品拿起來是平的；這個類型會直立拿，按右鍵施放選中的法術。
- 屬性寫在 `.setTier(tier => tier.setDamage(8).setSpeed(-2.5).addAttribute('<屬性 id>', 0.18, 'multiply_base'))`。`modifyAttribute` 和 `formattedDisplayName` 只對一般 KubeJS 物品有效，名稱要寫在語言檔。
- 說明框的漸層名稱在 client script 用 `addAdvanced` 的 `text.set(0, <Component>)` 換掉第一行（`eg_staff_names.js`）。

一般材料用的物品（2026-12-09 `/smoke` 確認，`eg_dragonsteel_items.js`）：`event.create('egsf:<id>')` 不指定模型時，KubeJS 自己用 `kubejs/assets/egsf/textures/item/<id>.png` 當材質，名稱讀語言檔的 `item.egsf.<id>`；`.rarity('rare')` 與 `.tooltip(Text.of({...}))` 都有效。

## KubeJS 註冊 3D 防具（借 LesRaisins Armor）

2026-12-13 本機 server 探針確認註冊、數值、耐久與 Apotheosis 分類（`kubejs/startup_scripts/eg_dragon_soul_armor.js`）。**Client 的模型與材質還沒在遊戲內看過。** 來源：`lrarmor-1.20.1-0.1.4.4`、`geckolib-forge-1.20.1-4.8.4` 的 javap。

- 註冊：`StartupEvents.registry('item', ...)` 裡用 `event.createCustom('egsf:<套裝>_helmet', () => new LrArmorItem('<套裝>', ArmorItem$Type.HELMET, new Item$Properties(), null))`，四件各一次。最後一個參數是套裝藥水效果，`null` 就沒有。
- 數值：`kubejs/data/egsf/armor_data/<套裝>.json`，欄位照 `data/lrarmor/armor_data/defender.json`。物品 ID 必須是 `<namespace>:<檔名>_<slot>`。
- 外觀固定讀 `lrarmor` 的命名空間：`kubejs/assets/lrarmor/geo/item/armor/<套裝>.geo.json`、`textures/item/armor/<套裝>.png`、`armor_display/<套裝>.json`（穿上時藏起玩家的哪些部位）。骨架名稱是 `armorHead`、`armorBody`、`armorRightArm`…，見 `scripts/art/geo_armor.py`。
- 物品模型、名稱要自己放（`egsf` 命名空間）；`createCustom` 沒有 tooltip 的設定，改在 client script 加。
- GeckoLib 會把 x 反過來：檔案裡 `east` 面是穿戴者的右側（-x）。

## TaCZ 自訂槍包（`tacz/<pack>/`）

2026-12-08 在本機 dedicated server 確認槍包會載入、槍的資料讀得到（TaCZ 1.2.0，`tacz/egsf_armory`）。client 的模型、材質、名稱還沒在遊戲裡看過。來源：`GunPackLoader#discoverExtensions`、`PackMeta`、`BulletData`、`IgniteSerializer`（javap），以及 Daffa's Arsenal 的 `aksopmod` 檔案。

- TaCZ 掃描 `<遊戲目錄>/tacz/` 底下有 `gunpack.meta.json` 的資料夾或 zip。`gunpack.meta.json` 只讀 `name`（可以是翻譯鍵）和 `dependencies`。啟動 log 會出現 `[tacz/GunPackFinder]: - <資料夾名>`。
- 一把槍要四個檔：
  - `data/<ns>/index/guns/<id>.json`：`name`、`display`、`data`、`tooltip`、`type`、`sort`。
  - `data/<ns>/data/guns/<data id 的 path>.json`：數值。可以寫 `//` 註解。
  - `assets/<ns>/display/guns/<display id 的 path>.json`：模型、材質、動畫、音效。
  - `data/<ns>/tacz_tags/attachments/allow_attachments/<id>.json`：可裝的配件。
- 自訂彈藥（2026-12-24 遊戲內確認，`egsf:star_core`）：`data/<ns>/index/ammo/<id>.json`（`name`、`display`、`stack_size`、`sort`）加 `assets/<ns>/display/ammo/<display>.json`（`model`、`texture`、`slot`、`tracer_color`、`transform`）。物品是 `tacz:ammo{AmmoId:"<ns>:<id>"}`。
- 槍的 Lua（同日確認）：data 檔寫 `"script": "<ns>:<檔名>"`，檔案放 `data/<ns>/scripts/<檔名>.lua`。`start_reload`／`tick_reload` 可以讓一顆彈藥等於很多發（`consumeAmmoFromPlayer` 收物品、`putAmmoInMagazine` 補發數），`tick_heat` 取代內建散熱，只在拿在手上時執行；背包裡由 `heat.inventory_cooling_per_tick` 散熱。`rpm` 1200 會漏發，要每 tick 一發就寫 1500。
- 槍的 NBT `HideFlags` 可以藏說明欄的段落，位元依序是說明、彈藥、基本數值、額外傷害、改裝提示、槍包名（28 藏掉中間三段）。
- 自訂配件（2026-12-24 遊戲內確認，`egsf:supernova_prism`）：`data/<ns>/index/attachments/<id>.json`（`name`、`tooltip`、`display`、`data`、`type`、`sort`）、`data/<ns>/data/attachments/<data>.json`（數值，只寫 `{"weight": 0}` 也可以）、`assets/<ns>/display/attachments/<display>.json`（`slot`、`model`、`texture`、`sounds`）。物品是 `tacz:attachment{AttachmentId:"<ns>:<id>"}`；裝上後存在槍的 NBT `Attachment<類型大寫>.tag.AttachmentId`，script 讀得到，可以自己寫 TaCZ 沒有的效果。
- 能裝配件要兩個地方都開：data 檔的 `allow_attachment_types` 決定改裝畫面出現哪幾格（`scope`、`muzzle`、`stock`、`grip`、`laser`、`extended_mag`），`allow_attachments` 只決定格子裡能放哪些配件。特殊彈藥（`ammo_mod_*`）的類型是 `extended_mag`，跟擴充彈匣共用一格。只改 `allow_attachments` 時，多開的格子不會出現（2026-12-09 Yoi 遊戲內發現，日冕軍令）。
- 格子開了，模型也要配合（TaCZ 1.2.0 `BedrockGunModel`，2026-12-09 Yoi 遊戲內發現，日冕軍令）：
  - 配件掛在 `<類型>_pos` 骨骼上（`grip_pos`、`stock_pos` 等），改裝畫面的鏡頭是 `refit_<類型>_view`。
  - 裝上配件時，會藏起名字是 `<類型>_default` 的骨骼（例如 `muzzle_default`、`stock_default`）。原本的零件沒照這個命名，就會跟新配件疊在一起。
  - 擴充彈匣會把 `mag_standard` 換成 `mag_extended_1`～`3`。模型沒有這些骨骼時，彈匣會消失。複製時要連子骨骼一起：SCAR-H 的 `mag_standard` 是空的，方塊都在子骨骼 `magazine2`，只複製那一根，彈匣一樣會消失（2026-12-10 Yoi 遊戲內發現並確認修好，紫電神諭 · 霆鳴）。
  - 狀態機會依擴充等級播 `reload_*_xmag_<等級>`，動畫檔裡沒有這些動畫就換不了彈。Daffa's 的 `ak47_state_machine` 就是這樣。
  - 別的槍包模型缺了這些，就照 `scripts/art/build_stolen_arms_models.py` 的做法，從 jar 產生公會自己的模型和狀態機。狀態機放在 `assets/<ns>/scripts/<id>.lua`，`display` 用 `"state_machine": "<ns>:<id>"` 指定。
- **材質可以換成更大的尺寸**：UV 的單位是模型 `description` 的 `texture_width`，不是像素。`makten_geo` 宣告 128、原材質 512，重畫成 1024 時每個 UV 單位就是 8 像素，模型不用改。重畫前先看這個值，不要假設 1 單位等於 1 像素（2026-12-14，`scripts/art/build_stolen_arms_guns.py`；**遊戲內還沒確認**）。
- **display 可以引用別的槍包的資源**（例如 `"model": "daffas_arsenal:gun/aksopmod_geo"`），槍包共用同一個資源命名空間。只換 `texture`、`lod.texture`、`slot` 就能做一把換色的槍，不用複製模型。
- 子彈的鍵（`BulletData`）：`life`、`bullet_amount`、`damage`、`extra_damage`（`armor_ignore`、`head_shot_multiplier`、`damage_adjust`）、`speed`、`gravity`、`knockback`、`friction`、`pierce`、`ignite`、`ignite_entity_time`、`tracer_count_interval`、`explosion`。`ignite` 可以是布林值，或 `{ "entity": true, "block": false }`。 `ignite_entity_time` 的單位是秒（`EntityKineticBullet` 把它傳給 `Entity#setSecondsOnFire`），沒寫時是 2。
- 從 KubeJS 讀槍：`Java.loadClass('com.tacz.guns.api.TimelessAPI').getCommonGunIndex(new ResourceLocation('<ns>:<id>'))` 回傳 `Optional`，`.get().getBulletData().getDamageAmount()`、`.getGunData().getFireModeSet()`、`.getAmmoId()`、`.getRoundsPerMinute()`。 所有槍：`getAllCommonGunIndex()` 回傳 `Set<Map.Entry<ResourceLocation, CommonGunIndex>>`，依 `getKey().getNamespace()` 分組就能數每個槍包讀到幾把。
- 發槍用 `give @s tacz:modern_kinetic_gun{GunId:"<ns>:<id>",GunFireMode:"AUTO",GunCurrentAmmoCount:0}`，可以加 `display:{Name:'<JSON>'}` 做漸層名稱。
- 不想讓槍出現在創造模式分頁：index 的 `type` 設成 TaCZ 七種分頁（`pistol`、`sniper`、`rifle`、`shotgun`、`smg`、`rpg`、`mg`）以外的值。`AbstractGunItem#fillItemCategory` 只放 `type` 等於分頁名稱的槍。tooltip 的類型那一行會讀 `tacz.type.<type>.name`，要補 lang。多把槍可以共用同一個 `data`，數值就不會分岔。TaCZ 1.2.0 javap 確認，**還沒在遊戲內確認**，JEI 會不會顯示也還沒看（日冕軍令 · 淬火，2026-12-09）。
- 換彈不吃子彈：data 檔的 `"reload"` 加 `"infinite": true`（`GunReloadData#isInfinite`）。骨骼名稱結尾是 `_illuminated` 就會全亮（`BedrockModel`）。兩者 2026-12-20 由 javap 與本機 server 確認讀得到，**遊戲內還沒看過**。
- 自己的配件：`data/<ns>/index/attachments/`、`data/<ns>/data/attachments/`、`assets/<ns>/display/attachments/` 各一個檔，`type` 寫 `extended_mag`，`extended_mag_level` 決定用 `extended_mag_ammo_amount` 的第幾個彈量。2026-12-20 本機 server 確認。
- 槍自帶瞄具（2026-12-27 遊戲內確認，`egsf:equipoise`；寫法照 TaCZ 預設槍包的 AUG）：data 檔寫 `"builtin_attachments": {"scope": {"attachments": ["<ns>:<id>"], "display_attachment": "<ns>:<id>"}}`，配件的 index 加 `"hidden": true` 與 `"builtin_attachment": true`，`allow_attachments` 也要列。沒裝別的瞄具時會顯示並用它瞄準。倍率切換只對**裝在 NBT 上**的瞄具有效（`LivingEntityAim#zoom` 讀 `getAttachmentId`），所以發槍時要寫 `AttachmentSCOPE:{id:"tacz:attachment",Count:1b,tag:{AttachmentId:"<ns>:<id>"}}`。
- 瞄具模型的骨骼（同日確認）：`scope_body`、`ocular_ring`、`ocular`（鏡內畫面的遮罩，用不透明的面）、`division`（刻度）、`scope_view`（眼睛）。配件模型的原點就是槍的 `scope_pos`。display 的 `zoom` 可以寫多段，`views` 對應每一段。
- 自己的槍聲（同日確認能載入、不報錯）：`assets/<ns>/tacz_sounds/<路徑>.ogg`，display 的 `sounds` 寫 `"shoot": "<ns>:<路徑>"`，另有 `shoot_3p`、`silence`、`silence_3p`。
- 槍口火光（同日確認）：display 的 `"muzzle_flash": {"texture": "<ns>:flash/<名稱>", "scale": 2}`，貼圖在 `textures/flash/`。TaCZ 畫兩次，第二次用相加而且不看透明度，沒亮的像素 RGB 要是 0。
- 任務的 item task 比對不了 NBT 的一部分，收特定的槍改用 command reward 呼叫 mcfunction，寫法見下一節。

## KubeJS 右鍵用掉物品、同時給新物品（`ItemEvents.rightClicked`）

2026-12-14 Project Maintainer 在創造模式遇到戰備箱開出來的裝備消失，本機用假玩家走 `ServerPlayerGameMode#useItem` 重現並確認修好（`kubejs/server_scripts/eg_stolen_arms.js`）。

- handler 裡把手上最後一個用掉、又用 `placeItemBackInInventory` 給東西時，新物品可能放進手上那一格。事件沒取消的話，原版會繼續處理這次右鍵；創造模式會把手上物品的數量設回事件後讀到的 0，新物品就消失。生存模式不受影響。
- 做完一律 `event.cancel()`。它會丟 `EventExit`，要放在 `try/catch` 外面。
- 測試要走 `player.gameMode.useItem(player, level, stack, hand)`，創造與生存都測。只呼叫自己的函式測不到這個問題。

## TaCZ 子彈的數量（戰利品表與 `give`）

2026-12-14 本機 dedicated server 探針確認。`tacz:ammo` 沒有 `AmmoId` 時堆疊上限是 1，有了才是彈種的上限（多數 60、`.308` 48、狙擊彈 30）。

- 戰利品表：`set_nbt`（寫 `AmmoId`）要放在 `set_count` 前面，順序反過來只會給 1 發。超過彈種上限的部分會被截掉。
- `give`：一次最多 100 發，101 發以上整條失敗，log 也沒有錯誤。要多給就分好幾行。

## mcfunction 收費與檢查背包

原版指令，轉職費（`class/switch/pay.mcfunction`）、軍需處補發（`quartermaster/pay/`）、鍛造部換槍（`forge/ch5_corona_decree.mcfunction`）都用這個寫法。2026-12-08 在本機 dedicated server 確認 function 讀得進去（`Executed N command(s) from function '...'` 的 N 等於指令行數）。**實際扣款和發放還沒在遊戲裡確認**：#90、#166、#170 都還在 `PROGRESS.md` 的待測清單。

- 由任務的 command reward 呼叫（`elevate_perms: true`），`@s` 是按下領取的玩家。
- 先把結果分數歸零，例如 `scoreboard players set @s eg_qm_ok 0`。計分板在 `kubejs/data/egsf/functions/load.mcfunction` 建立，新的計分板也加在那裡。
- 數量：`execute store result score @s eg_qm run clear @s <item> 0`。`clear` 的數量寫 0 時只數不扣，回傳身上有幾個。
- 夠了才扣：`execute if score @s eg_qm matches 12.. run clear @s <item> 12`，再把結果分數設成 1。後面的每一行都用 `execute if score @s <ok> matches 1 run ...` 擋住，付不起時什麼都不發。
- 不夠時用 `tellraw` 說清楚缺什麼、什麼都沒扣。
- 檢查背包裡有沒有某把槍（NBT 的一部分）：`execute if entity @s[nbt={Inventory:[{id:"tacz:modern_kinetic_gun",tag:{GunId:"tacz:svd"}}]}]`。比對是部分比對，彈藥數這類會變的鍵不用寫。收一把：`clear @s tacz:modern_kinetic_gun{GunId:"tacz:svd"} 1`。
- 職業：`eg_classes.js` 會把 `eg.class.*` stage 同步成玩家的原版 tag，所以 mcfunction 可以寫 `@s[tag=eg.class.gunner]`。
- 可以交好幾種東西其中一種時，用分數記住選中哪一種（例如 1/2/3），依序判斷，已經有值就跳過，最後依分數各收一種。
- 收費的任務設 `can_repeat: true`。不能重複的任務一旦按下領取就完成了，付不起也拿不回來。
- 機率：1.20.1 沒有 `/random`（1.20.2 才加）。改用 predicate：`data/<ns>/predicates/<path>.json` 寫 `{"condition": "minecraft:random_chance", "chance": 0.05}`，mcfunction 用 `execute if predicate <ns>:<path> run ...`。結果先存進計分板再分支，不要每一行各自擲一次（`forge/ch5_corona_decree`，2026-12-09，**還沒在遊戲內確認**）。

## KubeJS 擋玩家進入維度（startup script 的 `ForgeEvents`）

2026-12-06 `/smoke` 遊戲內確認（`kubejs/startup_scripts/eg_dimension_gates.js`）：沒有 `eg.gate.nether_permit` 時走進下界傳送門會被擋下，留在主世界，提示訊息只出現一次；拿到 stage 後進得去，也回得來。

- `ForgeEvents.onEvent('net.minecraftforge.event.entity.EntityTravelToDimensionEvent', event => …)`，`event.setCanceled(true)` 就擋下。
- 維度 ID 從 `String(event.getDimension())`（`ResourceKey[minecraft:dimension / <id>]`）用正規表示式取出，不依賴 startup script 裡沒有 remap 的方法名稱。
- 站在傳送門裡每個 tick 都會觸發一次，訊息要自己加冷卻（這裡用每位玩家 5 秒）。
- handler 一律包 `try/catch`：Forge 事件裡沒攔下的例外會讓 server crash。

Java 的清單（例如 `getEntitiesOfClass`）在 JS 裡用 `filter`、`map` 可以，但 `sort` 不會回傳東西，要先放進自己的 JS 陣列。`Level#clip` 從方塊中心出發會先撞到自己，要從方塊外面開始算。自製方塊用 server script 處理右鍵時，註冊要加一個空的 `.rightClick(click => {})`：只在 server 端 `event.cancel()` 的話，client 還會再用一次手上的東西（電容器會自己開關）。物品充電有單次上限（Ad Astra 電容器 250 FE），`receiveEnergy` 要重複呼叫到回傳 0。用 script 立傳送石碑：上下兩半用 `set` 放好，下半 `initializeWaystone(level, null, WaystoneOrigin.UNKNOWN)`、上半 `initializeFromBase`，再 `WaystoneManager.updateWaystone` 改名（`eg_orrery.js`）。script 要讀 mod 類別的私有欄位時，`Java.loadClass` 拿到的東西叫不到 `getDeclaredField`，要從實體身上拿：`entity.getClass().getSuperclass().getDeclaredField(...)`（`eg_harbinger.js`）。`ProjectileImpactEvent` 可以在箭打中之前攔下並取消，兩端都會觸發。Ad Astra 的 `EntityGravityEvent.register` 可以對單一生物改重力，回傳 1 是地球。`global` 的名稱沒有檢查工具會抓撞名，新增前先搜尋一次（2027-01-02，`eg_outpost_turrets.js`）。

生物的 `.type` 與 `.persistentData` 不能用（2027-01-02，兩端都用探針確認）：要寫 `entity.getType()`、`entity.getPersistentData()`。

- 原因：EpicFight Nightfall 夾帶的 `ModelLoader-1.0.4` 用 access transformer 把 `Entity` 與 `LivingEntity` 的全部欄位改成公開。Rhino 只有在沒有同名欄位時，才把 `.x` 當成 `getX()`，所以 `.type` 變成 `entity.minecraft.zombie`，`.persistentData` 變成還沒建立的 `null`。
- `.type` 不會報錯，只是永遠比對不到。`getType()` 和 `getPersistentData()` 是 KubeJS 另外命名的方法，不受影響。
- `server.persistentData` 不受影響。`level`、`server` 也撞名，但值一樣。

擋傳送時的陷阱（2027-01-02，本機 server，`eg_dimension_gates.js`、`eg_moon_signal.js`）：

- 取消 `EntityTravelToDimensionEvent` 只擋掉換維度。Iron's 的 Recall 和 Ad Astra 的 `ModUtils#land` 還是會把玩家移到目的地的座標，留在原本的世界。Recall 要改成取消 `SpellPreCastEvent`。
- Waystones 在 `WaystoneTeleportEvent$Pre` 取消，不會扣等級。
- Ad Astra 的火箭先消失、先把人移到 y 600，才換維度，所以事件裡看到的是落點高度，不是起飛的位置。

## 改傷害數字的格式（MmmMmmMmmMmm，client script）

2026-12-29 本機 server 與 client 單人確認（`kubejs/client_scripts/eg_astral_units.js`）。

- 怪物身上的數字用 `Dummmmmmy.DF2`（`java.text.DecimalFormat`）排版。`DF1` 只用在打木人爆擊，而且同時排「1.5x」的倍率，不要改它的倍率。
- 先 `applyPattern('#,##0')`，再 `setMultiplier(1000)` 和 `setPositiveSuffix(' ✦')`。`applyPattern` 會把倍率和後綴清掉，順序不能反。
- `player.stages.has(...)` 在 client script 讀得到，用來決定每個玩家自己的格式。
- 數字是真的扣掉的傷害：會算進 Apotheosis 的爆擊，也會因為無敵時間只剩差額，跟武器傷害不一樣不代表格式壞了。

## KubeJS 註冊流體、Diesel Generators 蒸餾配方、中止 Ad Astra 的發射

2026-12-29 本機 server 與 client 單人確認（`eg_rocket_fuel.js`，startup 與 server 各一份）。

- `StartupEvents.registry('fluid', event => event.create('egsf:rp1').thinTexture(0xE9C98F).bucketColor(0xE9C98F).noBlock())`：會自動有桶子 `egsf:rp1_bucket`，倒不出來。
- 蒸餾：`event.custom({ type: 'createdieselgenerators:distillation', ingredients: [{ fluidTag, amount }], heatRequirement: 'heated', processingTime, results: [{ fluid, amount }, …] })`，結果從下層往上層放，塔要有對應的高度。
- 發射中止：玩家騎著 `Rocket` 且 `isLaunching()` 時，`rocket.getEntityData().set(Rocket.IS_LAUNCHING, false)`。燃料在倒數開始那一刻就扣了，晚一點再用 `fluidContainer().internalInsert(FluidHolder.ofMillibuckets(fluid, amount), false)` 還；馬上還的話，按住空白鍵會立刻重新點火。
- 換火箭外觀：`kubejs/assets/ad_astra/textures/entity/rocket/tier_1_rocket.png` 放透明圖，`models/item/tier_1_rocket.json` 改成 `item/generated` 就有平面圖示，再用 `RenderLevelStageEvent` 在實體的位置畫自己的模型（`eg_rocket_stand.js`，2026-12-29 本機 client 確認）。座位 `RocketProperties.ridingOffset` 在 `Map.of` 與 private final 欄位裡，script 改不到，只能移動鏡頭（`ComputeCameraAngles` 加 `camera.move`）並取消 `RenderPlayerEvent$Pre`。
- 自訂方塊多一個狀態：`event.create(id, 'cardinal').property(BlockStateProperties.OPEN).defaultState(s => s.set(BlockStateProperties.OPEN, false))`，再把 builder 的 `blockstateJson` 欄位設成自己的 `{ variants: … }`，每個狀態各自指定模型。server script 用 `block.set(id, { facing: 'north', open: 'true' })` 切換（`eg_rocket_stand.js`，2026-12-29 本機 client 確認）。
- `BlockContainerJS#popItem(Item.of(id))` 把物品掉在方塊的位置，`level.createEntity(id)` 後 `setPosition`、`setYaw`、`spawn()` 生成實體。同一天確認。
- 擋火箭要在點火時擋。`EntityTravelToDimensionEvent` 取消得了傳送，但 Ad Astra 已經先把火箭收掉，玩家會從 600 格高空掉下來。
- **不要用 script 把數字寫進 `SynchedEntityData`**：Rhino 的數字是 `Double`，寫進 `Integer` 欄位時 server 不會報錯，送封包時才丟 `ClassCastException`，玩家直接斷線。布林值沒問題。

## KubeJS startup 與 server script 共用 Java 物件、改受到的傷害

2026-12-08 在本機 server 用探針確認（`kubejs/startup_scripts/eg_weak_point_vulnerability.js`）：server script 把一隻殭屍放進 startup script 建立的 map，倍率 1.0，同一下 `attack(4)` 從 4 點變成 8 點。

- startup script：`global.EG_WEAK_POINT = new (Java.loadClass('java.util.WeakHashMap'))()`。server script 直接 `global.EG_WEAK_POINT.put(mob, 0.35)`，startup script 用 `get(event.getEntity())` 讀得到同一隻怪。Entity 沒有覆寫 `equals`，所以是用物件本身比對；怪卸載或死掉後會自己從 `WeakHashMap` 消失。這樣不用在 startup script 讀 NBT 或 UUID（原版方法名稱在 startup script 可能沒有 remap）。
- `ForgeEvents.onEvent('net.minecraftforge.event.entity.living.LivingHurtEvent', e => e.setAmount(e.getAmount() * k))` 可以改所有來源的傷害（在護甲計算之前）。
- 函式也可以放進 `global`，讓 server script 呼叫 startup script 的邏輯（`global.EG_GEAR.refresh`，#164；同一種機制，還沒在遊戲內確認）。

## KubeJS 替其他 mod 的方塊供能（Ice and Fire 龍爐）

2026-12-09 `/smoke` 遊戲內確認（單人，commit `ce26789`，`eg_dragonsteel.js`）：龍爐輸入口旁放超熱的 Blaze Burner，灌注出火龍鋼錠，log 有 `Dragonforge input registered` 與 `Dragonforge powered by a Blaze Burner`，兩行之間的空檔就是燃燒室還沒超熱、爐子沒燒的時間。

- `BlockEvents.placed(event => ...)`：`event.block` 是 `BlockContainerJS`（`getId()`、`getX/Y/Z()`、`getDimension()`、`offset('north')` 接受方向字串），`event.entity` 是放方塊的玩家。
- `block.getProperties().get('blaze')` 讀方塊狀態；Create Blaze Burner 的值是 `none`／`smouldering`／`fading`／`kindled`／`seething`（`BlazeBurnerBlock.HEAT_LEVEL`）。
- `block.getEntity()` 拿到 mod 的 block entity，可以直接呼叫它的 public 方法，例如龍爐爐芯的 `transferPower(1)`。
- `server.getLevel('minecraft:overworld')` 用字串拿維度；`level.getBlock(x, y, z)` 拿方塊；`level.isLoaded(pos)` 用 Mojang 名稱可以呼叫，用來跳過沒載入的區塊。
- Ice and Fire CE 1.2.7 的龍爐：`transferPower` 把 `lastDragonFlameTimer` 設成 40，計時器大於 0 時 `cookTime` 每 tick 加 1，所以每 20 tick 呼叫一次就會連續燒（javap 與遊戲內都確認）。

## Gateways to Eternity 的門（公會討伐令）

版本：`GatewaysToEternity-1.20.1-4.2.6`（前置 Placebo `8.6.3`、Apothic Attributes `1.3.7`）。範例：`kubejs/data/egsf/gateways/ch4_dead_king.json`。操作步驟見 `/gateway` skill。

2026-12-07 `/smoke` 遊戲內確認（單人，commit `19fe621`）：

- 門放在 `kubejs/data/<namespace>/gateways/<name>.json`，門的 ID 是 `<namespace>:<name>`。Server log 的 `Registered N gateways.` 會多算這一個，代表 JSON 讀得到。
- 門的名稱用翻譯鍵：門的 ID 把 `:` 換成 `.`，例如 `egsf.ch4_dead_king`，寫進 `kubejs/assets/egsf/lang/*.json`。珍珠的名稱和 tooltip 都會用它。
- 波次怪的 `nbt` 可以放 `CustomName`，用 `translate` 鍵顯示中文名稱（`{"translate":"name.egsf.dead_guard","color":"gray"}`），`desc` 用同一個鍵，tooltip 也會顯示。
- Entity 層級的 `modifiers` 寫 `{"type": "gateways:gear_set", "gear_set": "gateways:iron"}` 會穿上整套鐵裝；寫 `{"attribute": ..., "operation": "ADDITION", "value": ...}` 只加在這一種怪身上，例如死者之王 500 + 2500 = 3000 血。波次層級的 `modifiers` 則套在整波。
- `rules` 的 `leash_range` 有效：怪被引到範圍外會被放回門邊（`fail_on_out_of_bounds` 預設 false）。
- 獎勵 `{"type": "gateways:stack", "stack": {"item": "invmod:rift_flux", "count": 2}}` 在每波清完時從門吐出來。
- `max_wave_time`（tick）到了還沒清完，門會失敗，珍珠也跟著消失。
- 原版的不死族在門裡照樣會被太陽燒，要在 `nbt` 加頭盔（見下面的頭盔寫法）。
- 移除 mod 附帶的門配方：`event.remove({ mod: 'gateways' })`，JEI 裡就看不到 Gate Pearl 的配方。

用 FTB Quests 發門（同一次 `/smoke` 確認）：

```snbt
{
	id: "6E00000000000416"
	item: {
		Count: 1
		id: "gateways:gate_pearl"
		tag: {
			gateway: "egsf:ch4_dead_king"
		}
	}
	team_reward: true
	type: "item"
}
```

- `team_reward: true` 的鍵名正確：FTB Quests 載入再存回後這個鍵還在，單人領得到。**隊友領過之後別人還能不能領，還沒有多人確認。**
- 交綠寶石重領的任務用 `can_repeat: true`（格式見上面「FTB Quests 隨機獎勵與共用 reward table」），領完會恢復成可以再交。
- 2026-12-08 起，公會討伐令的任務不再直接發上面的珍珠，改成 command reward `egsf_warrant <id>`（`elevate_perms: true`、`team_reward: true`），由 `eg_gateways.js` 依隊伍在線人數發單人／小隊／滿隊的門。上面的寫法仍然有效，指令裡給珍珠用的是同一個 `gateway` 標籤。2026-12-08 `/smoke`（單人、OP 帳號）確認：領取後拿到單人版的門，聊天室出現說明，log 有 `Warrant egsf:ch4_dead_king for <玩家> (1 online)`；也就是 KubeJS `ServerEvents.commandRegistry` 註冊的自訂指令可以被 FTB Quests 的 command reward 呼叫，`FTBTeamsAPI` 在 server script 裡用得到。**小隊／滿隊版（要兩人以上在線）和非 OP 帳號還沒測。**

2026-12-07 `/smoke` 再確認（單人，PR #149 的 Ch5 兩道門）：

- 防曬頭盔（下面的寫法）有效：戴頭盔的骷髏白天不會被燒。
- 豬布林蠻兵加 `"nbt": {"IsImmuneToZombification": 1}` 在主世界不會變成殭屍豬布林（原版 `AbstractPiglin` 的 NBT 鍵），可以當門的怪。
- `/kill` 掉門的波次怪算「清除」，不算失敗：最後一波只剩一隻時 kill 掉它，門就完成。
- Iron's Spells 的火焰術士（`irons_spellbooks:pyromancer`）繼承 `NeutralWizard`，是商人 NPC，不會主動攻擊，不要放進門裡（javap，沒有放進遊戲測）。

Ice and Fire CE 1.2.7 的龍（同一次 `/smoke` 確認，`eg_dragon_finale.js`）：

- KubeJS 的 `EntityEvents.death` **收不到龍的死亡**（同一個測試 script 收得到殭屍的）。要知道龍有沒有被打死，就去看屍體。
- 龍被打死後會留下屍體，`isAlive()` 不可靠（屍體的血量可能被設回來），要用 `EntityDragonBase` 的 `isModelDead()` 判斷是不是屍體。
- `/kill` 不能拿來模擬「玩家打死龍」：`EntityDragonBase#kill` 會直接把龍移除，不留屍體。要測打死龍，用 `attribute <龍> minecraft:generic.max_health base set 1`（先移除 script 加的血量 modifier），再讓玩家打。`effect give ... minecraft:instant_damage` 對龍沒效。
- `entity.discard()` 會直接移除龍，不留屍體，也就拿不到龍心。

2026-12-09 `/smoke` 確認（單人，commit `ce26789`，Ch6 冰龍、雷龍討伐令）：

- 使者在門 JSON 的 `Tags` 多帶 `egsf_dragon_kind_ice`／`egsf_dragon_kind_lightning`，`eg_dragon_finale.js` 就召喚 `iceandfire:ice_dragon`／`lightning_dragon`，血量照 `DRAGON_KINDS`（log：`Dragon health: 15000 / 15000`）。沒有這個 tag 的 Ch5 火龍使者照舊是火龍、10000 血。
- 打倒冰龍、雷龍後同樣留下屍體，`isModelDead()` 判斷得到，script 清掉使者，門完成並吐出最後一波的 `gateways:stack` 獎勵（龍血）。
- 測試時要扣龍的血，用 `/damage @e[type=iceandfire:<種類>_dragon,limit=1] <數值>` 比上面的 `attribute` 方法簡單：龍還是由玩家補最後一擊，會留下屍體。
- **創造模式會讓測試失真**：使者的 `Invulnerable:1` 擋不住創造模式玩家的攻擊（原版規則），打死使者等於清完那一波，門直接完成，script 則把還活著的龍送走（`Gate dragon retreated`）。創造模式用討伐令珍珠也不會扣，可以重複開門。測門的流程要用生存模式。

只從 jar 反編譯確認、還沒在遊戲裡看到效果的：

- 防曬頭盔（2026-12-07 已確認，見上）：`"nbt": {"ArmorItems": [{}, {}, {}, {"id": "minecraft:leather_helmet", "Count": 1, "tag": {"Unbreakable": 1}}], "ArmorDropChances": [0.0, 0.0, 0.0, 0.0]}`。原版 `Mob` 的 NBT 格式；`finalizeSpawn` 只會補空的裝備欄，所以骷髏的弓不受影響。
- `rules` 的鍵名與預設值（`gate/GateRules`）：`spawn_range` 8、`leash_range` 32、`allow_discarding` false、`allow_dim_change` false、`player_damage_only` false、`remove_mobs_on_failure` true、`fail_on_out_of_bounds` false、`spacing` 0、`follow_range_boost` 32、`default_drop_chance` 0。
- `spawn_algorithm`：`gateways:open_field`、`gateways:inward_spiral`（`gate/SpawnAlgorithms`）。
- 獎勵類型（`gate/Reward`）：`stack`、`stack_list`、`entity_loot`、`loot_table`、`chanced`、`command`、`experience`（鍵 `experience`、`orb_size`）、`summon`。失敗懲罰（`gate/Failure`）：`explosion`、`mob_effect`、`summon`、`command`、`chanced`。
- Entity 層級 `modifiers` 不寫 `type` 時就是 attribute（`WaveModifier` 的 `setDefaultCodec`）。
- 生成流程（`gate/Wave#spawnWaveEntity`）：建立實體 → 寫入 Forge persistent data 的 `gateways.owner`（門的 UUID）→ 套 modifier、把血補滿 → `finalizeSpawn` → 加進世界。所以 KubeJS 的 `EntityEvents.spawned` 已經讀得到 `entity.nbt.getCompound('ForgeData').contains('gateways.owner')`，用它判斷是不是門的怪（`eg_gateways.js`、`eg_difficulty_tiers.js`）。
- 門失敗的原因（`GatewayEntity$FailureReason`）：`SPAWN_FAILED`（空間不夠放怪）、`ENTITY_TOO_FAR`、`TIMER_ELAPSED`、`ENTITY_DISCARDED`、`ENTITY_LEFT_DIMENSION`。
- Apotheosis 的討伐令擴充（Apotheosis `7.4.8` 的 `adventure/compat/GatewaysCompat`）。2026-12-11 `/smoke` 遊戲內確認（單人，`main` @ `b08168c`，`egsf:ch5_affix_bounty`）：`apotheosis:boss` 生出來的 Boss 頭上有詞綴名稱；門關閉時 `gateways:loot_table`（`egsf:gateway_rewards/bounty_ch5`，`apotheosis:random_gem`）給了一顆寶石；Boss 身上的詞綴裝備一定會掉（這次是 uncommon 皮革頭盔）。`apotheosis:affix` 獎勵與 `random_affix_item` 還沒在遊戲裡看。格式：波次 entity `{"type": "apotheosis:boss", "boss": "apotheosis:overworld/zombie"}`，不寫 `boss` 時依維度隨機抽；獎勵 `{"type": "apotheosis:affix", "rarity": "apotheosis:rare"}`。`gateways:loot_table` 獎勵的鍵是 `loot_table`、`rolls`、`desc`（翻譯鍵），產生時會把開門的玩家放進 `THIS_ENTITY`，所以 Apotheosis 的 `random_affix_item`、`random_gem`（`min_rarity`、`max_rarity`）抽得出東西。
- 指令：`/open_gateway <pos> <gateway> <summoner>`（`command/GatewayCommand`），可以不用珍珠直接開門。

Boss 自己的縮放要先查：Iron's Spells 的死者之王在 `DeadKingBoss#finalizeSpawn` 會數 60 格內的玩家（不含旁觀、創造模式），把最大血量乘上 `1 + 0.4n + 0.1n²`（n 為人數減 1，modifier `player_scale`、`MULTIPLY_TOTAL`）。兩個階段共用同一個血量池，一階的血條只顯示上半段，打到一半時假死再進二階（`DeadKingBoss#tick`）。所以 `eg_gateways.js` 不對它套人數曲線，只限制上限（`GATE_SELF_SCALING`）。

## Apotheosis 寶石孔與鑲寶石（startup script 的 `ForgeEvents`）

2026-12-11 `/smoke` 遊戲內確認（單人，`main` @ `b08168c`，`kubejs/startup_scripts/eg_guild_gear_sockets.js`）：日冕聖裁（Ch5）的 tooltip 顯示 1 個空孔，三顆寶石都能在鍛造台鑲上；SVD 1 孔、格洛克 0 孔。

- 孔數：`ForgeEvents.onEvent('dev.shadowsoffire.apotheosis.adventure.event.GetItemSocketsEvent', event => …)`，`event.getStack()` 讀物品、`event.setSockets(n)` 設孔數。`SocketHelper#getSockets` 每次讀孔數都會發這個事件，所以不用寫進 NBT，之前發出去的裝備也會跟著變。改了要重開遊戲（startup script）。
- 鍛造台鑲寶石：模板格空著、中間放裝備、右邊放寶石。
- 鑲上去的寶石存在裝備的 `affix_data.gems`，是一個 ItemStack 清單（`/data get entity <玩家> SelectedItem` 看得到），寶石本身的 ID 在寶石的 `gem` tag，例如 `{id:"apotheosis:gem", tag:{gem:"irons_spellbooks:blood", affix_data:{rarity:"apotheosis:ancient"}}}`。
- 創造模式物品欄裡的寶石可以是任何稀有度，測試時注意它跟抽獎表給的不一樣。

只用本機 server 探針確認、還沒在遊戲裡看的：

- 擋某種寶石：`ItemSocketingEvent$CanSocket`（`event.getInputStack()`、`event.getInputGem()`），`event.setResult(Java.loadClass('net.minecraftforge.eventbus.api.Event$Result').DENY)` 就不能鑲；`ALLOW` 會跳過類別檢查，`DEFAULT` 照 `GemInstance#canApplyTo`（`SocketingRecipe#matches`，javap）。2026-12-11 探針：SVD＋鮮血寶石 false、＋ballast true；鑽石頭盔＋鮮血寶石 true（#236）。
- Modern Ragnarok 8.0.1 的 `EnderSurgeGemCompatMixin` 會把四種槍類別加進所有鍵為 `anything` 的寶石類別。Iron's Spells 的 13 種寶石有 12 種用這個鍵，所以預設鑲得進槍（#236 擋掉）。

## KubeJS 註冊自訂法術（KubeJS Iron's Spells）

2026-12-13 Project Maintainer 遊戲內單人測試沒有問題（#281，焚城、震獄，`eg_boss_spells.js`，startup 與 server script 各一支）；倍率與設定值用本機 server 探針核對。多人還沒測。

- `StartupEvents.registry('irons_spellbooks:spells', event => event.create('egsf:<id>')...)`。讀條法術用 `.setCastType('long')` 加 `.setCastTime(<tick>)`；冷卻是 `.setCooldownSeconds(<秒>)`；`.setManaCostPerLevel(0)` 讓魔力固定。
- 只給任務發的法術：`.setAllowLooting(false)` 不進隨機捲軸戰利品，`.canBeCraftedBy(player => false)` 不能在捲軸鍛造台製作。任務照樣用 `createScroll egsf:<id> 1` 發。
- 說明框多幾行：`.setUniqueInfo((level, caster) => [Text.translate(...), ...])`，回傳文字的陣列。`caster` 可能是 `null`，要自己處理。
- 施放條件：`.checkPreCastConditions(ctx => ...)` 回傳 `false` 就放不出來，用 `ctx.getEntity()` 拿施法者。
- 冷卻、稀有度、學派、最高等級由 Iron's 的法術設定提供，資料包同步時才建立。dedicated server 剛啟動、還沒有玩家進來時讀到的是預設值（冷卻 10 秒、common、evocation）。探針要先呼叫 `server.getPlayerList().reloadResources()`。
- script 自己造成的傷害不會經過 Iron's 的傷害事件，章節懲罰要自己乘（`global.egSpellChapter`）。
- 只借用其他 mod 的實體當特效：生成後 `addTag`，在 `EntityEvents.hurt` 用 `event.source.immediate` 認出來並 `event.cancel()`，再用 `scheduleInTicks` 提早 `discard()`。`EntityEvents.spawned` 也擋掉帶著這個 tag 進入世界的實體，避免存檔留下的殘餘（這一項只用本機 server 探針確認）。

## Apotheosis 自訂裝備類別與重鑄上限

2026-12-13 Project Maintainer 遊戲內單人測試沒有問題（#279，`eg_reforge_rules.js`、`eg_guild_gear_affix_lock.js`）。多人還沒測。

- 新的裝備類別：在 `StartupEvents.postInit` 呼叫 `LootCategory.register(LootCategory.SWORD, '<名稱>', Ingredient.of(ids), [EquipmentSlot.MAINHAND])`，會排在第一個參數的類別前面，物品歸到第一個符合的類別。顯示名稱是語言檔的 `text.apotheosis.category.<名稱>` 與 `.plural`，寶石說明用 `gem_class.<名稱>`。
- 這個類別的詞綴放 `kubejs/data/<ns>/affixes/`，`types` 填類別名稱；`apotheosis:attribute` 可以直接用其他 mod 的屬性（例如 `irons_spellbooks:spell_power`）。
- 換了類別後，寶石要另外補上新類別的加成，不然鑲上去的寶石會失效。直接改寶石的 JSON；兩個注入同一顆寶石的檔案會互相覆蓋。
- 重鑄與切割的上限：`PlayerEvents.tick` 用 `player.containerMenu.getClass().getName()` 認出選單，再檢查輸入格，超過上限就退回背包。只能動輸入格；重鑄的 3–5 格和鍛造台的結果格是預覽，搬走會複製物品。
- 材料的稀有度：`RarityRegistry.getMaterialRarity(stack.getItem())`，先看 `isBound()` 再用 `getId()`。

## KubeJS 自訂指令的物品條件參數（`ITEM_PREDICATE`）

2026-12-11 `/smoke` 遊戲內確認（`kubejs/server_scripts/eg_guild_gear_gem_refund.js`，#235）：鍛造部 function 呼叫 `egsf_refund_gems egsf:corona_judgment`，鑲在日冕聖裁上的寶石回到背包，聊天欄出現訊息，接著 `clear` 收走法杖、發霜淵聖諭。

- 參數：`Commands.argument('item', Arguments.ITEM_PREDICATE.create(event))`，取值 `Arguments.ITEM_PREDICATE.getResult(ctx, 'item')`，拿到的是原版 `/clear` 用的同一種條件（ID 加部分 NBT，例如 `celestisynth:solaris{AttributeModifiers:[{Name:"eg_evolution_damage",Amount:23.00d}]}`），用 `predicate.test(stack)` 比對。指令註冊的其他寫法見上面討伐令的 `egsf_warrant`。
- 在 mcfunction 裡跟 `clear` 寫同一個條件，找背包的順序也照 `clear`（slot 0 到 `getContainerSize()`），兩邊會挑到同一件。
- 放回背包用 `player.getInventory().placeItemBackInInventory(stack)`，滿了會掉在腳邊。

## 停用其他 mod 的 global loot modifier

2026-12-11 Project Maintainer 單人世界確認（#234）：勾「獎勵箱」建新世界，箱子裡沒有 TaCZ 預設槍包的 Taurus 943 和 .22 WMR 子彈。

- 在 `kubejs/data/<mod>/loot_modifiers/<name>.json` 放一份同 ID 的 modifier，保留原本的 `type`，`conditions` 改成永遠不成立：`[{"condition": "minecraft:random_chance", "chance": 0.0}]`。不用改 `forge:loot_modifiers/global_loot_modifiers.json` 的清單。
- 範例：`kubejs/data/tacz/loot_modifiers/loot_table_injector.json`、`kubejs/data/customglint/loot_modifiers/glint_trim_loot_modifier.json`。每個資料夾放一份 README 說明擋了什麼、要重新開放時刪哪個檔案。
- 本機驗證：用 `FakePlayerFactory` 塞進 `THIS_ENTITY` 抽戰利品表 300 次（`/loot-gate` skill），抽到的數量要歸零。

要拿掉寫死在程式裡的戰利品（`LootTableLoadEvent` 加的，沒有 modifier 可以關），用 Farmer's Delight 的 `farmersdelight:replace_item`，`added_item` 填 `minecraft:air`。它是新的 modifier，要加進 `kubejs/data/forge/loot_modifiers/global_loot_modifiers.json` 的 `entries`（`"replace": false`）。條件一定要限定 `forge:loot_table_id`，不然每次掉落都會多一格空氣。範例：`kubejs/data/egsf/loot_modifiers/no_uchigatana.json`，2027-01-02 用 server 探針抽樣確認。

## Epic Fight 20.15.5 與 Nightfall 3.4.2（KubeJS）

2027-01-02 在本機 server 與 client 確認。範例：`eg_astral_tachi.js`（三種 script）、`eg_astral_tachi_moves.js`。

- 一件物品要用 Epic Fight 的動作：`kubejs/data/<ns>/capabilities/weapons/<item>.json` 寫 `type`（例如 `efn:hf_blade`）與 `collider`；鞘與刀光寫在 `kubejs/assets/<ns>/item_skins/<item>.json`。
- 切換模式：`EpicFightCapabilities.getServerPlayerPatch(player)` 的 `toEpicFightMode(true)`／`toVanillaMode(true)`。
- 關掉某種怪物的動作：`kubejs/data/<ns>/epicfight_mobpatch/<entity>.json` 寫 `{"disabled": true}`。
- `getSkill` 有多個同名方法，Rhino 分不出來，要寫完整簽名：`patch['getSkill(yesman.epicfight.skill.SkillSlot)'](slot)`。
- 在 JS 裡對 Java `Map` 呼叫 `containsKey()`，Rhino 會當成讀取鍵值而出錯。放進 `global` 給 render 用的資料改用 JS 陣列。
- 被 Epic Fight 取消的 `LivingAttackEvent`，取消「取消」沒有用。要讓部分傷害通過，下一個 tick 另外呼叫 `player.attack(source, amount)`，先把 `invulnerableTime` 設成 0，並用旗標避免自己再觸發一次。
- 玩家換世界、重生或重新登入後，玩家端會忘記模式與武器招式，伺服器卻以為它還記得，太刀會變成普通的劍。要先 `toVanillaMode(true)`、清空 `WEAPON_INNATE`，再呼叫 `CapabilityItem#changeWeaponInnateSkill`（`eg_astral_tachi.js` 的 `agRenew`）。
- **client script 的最上層不要載入 `yesman.epicfight.skill.SkillSlots`**，要用時才載入。技能插槽的編號照類別載入的順序給，太早碰到會讓這個玩家端的編號跟伺服器不同，招式全部沒反應，也不會有錯誤訊息。單人遊戲看不出來。
- `PlayerEventListener` 的 `ANIMATION_BEGIN_EVENT` 聽得到是哪一招；傷害在 `LivingHurtEvent` 改。飛行模式下不會出地面的招式。
- 玩家剛連進來的那一兩秒下 `/reload`，會被踢出去，訊息是「Below animations are missing or don't exist in the server」。動作清單正在重建，重新連線就好；已經進場的玩家不受影響。
- Epic Fight 畫手上的武器時，傳給 `ItemEvents.modelProperties` 的 entity 是 null，只能靠 stack 判斷。

## 公會神裝的自訂光澤（Glint & Glamour 1.9.0）

物品 NBT 寫 `customglint`，由 Glint & Glamour 畫出光澤。用在 `forge/ch6_fire_dragonsteel_starforged.mcfunction` 的 `give`。2026-12-09 Project Maintainer 在遊戲內確認：物品欄和第一人稱手持都看得到，GeckoLib 畫的 Solaris 也有。

- 格式：`customglint:{glowing:1b,layers:[{design:"customglint:textures/glint/<花紋>.png",colors:[I;<色>,...],speed:0.5f,interpolate:1b,scale:1.0f,simultaneous:0b},...]}`，最多 8 層、每層 8 色。花紋名稱是 jar 內 `assets/customglint/textures/glint/*.png` 的檔名。
- 顏色是 ARGB 的有號 32 位元整數，alpha 是亮度倍率，所以全亮要寫 `0xFF` 開頭，換成有號整數是負數（`#FF3B2F` → `-50385`）。
- 光澤是疊加混色：顏色越亮、層數越多就越亮。只換顏色不夠亮時，加一層 `sheen` 或 `glow`。
- 花紋不在主 jar，在內嵌的 `META-INF/jarjar/glint-and-glamour-api-1.9.0.jar` 的 `assets/customglint/textures/glint/`（50 種）。名稱打錯不會報錯，只會沒有光澤。
- 試色不用重新打包：在測試世界的 `datapacks/` 放一個暫時的資料包，每個版本一個 function，`/reload` 後用 `/function` 拿，指令太長打不進聊天框時也這樣做。

## KubeJS Boss 死亡時發東西（`EntityEvents.death`）

2026-12-12 Project Maintainer 遊戲內確認（`kubejs/server_scripts/eg_boss_medals.js`，PR #260）：打倒 Boss 後，附近的玩家拿到討伐獎章。事件名稱 `death` 來自 kubejs-forge-2001.6.5 的 `bindings/event/EntityEvents`，`event.entity` 是死掉的實體（`LivingEntityDeathEventJS#getEntity`）。

- `String(boss.getType())` 是實體 ID，用它查表就不用每種 Boss 各註冊一次。
- Twilight Forest 的 Boss 用 `/kill` 也會觸發（本機 server 探針確認 Naga、Lich、Knight Phantom）。Ice and Fire 的龍不會觸發（`eg_dragon_finale.js` 的說明）。
- 一場戰鬥有好幾個 Boss 實體時（Knight Phantom 6 隻、Terramity 的暗影巫師 3 隻），在 64 格內數還活著的同組實體，最後一隻倒下才發。Lich 的影分身也是 `twilightforest:lich`，用 `isShadowClone()` 排除。

## KubeJS 命中觸發的武器特效（`EntityEvents.hurt`）

2026-12-10 Project Maintainer 遊戲內確認（`kubejs/server_scripts/eg_thunder_guns.js`）：登記成銃士後，紫電神諭 · 霆鳴的子彈命中會放出連鎖閃電，紫電神諭 · 雷弦的箭命中會劈下一道雷，雷弦的箭傷害 ×6（`EntityEvents.spawned` 加 `setBaseDamage`，#216）。

- 判斷武器打中：`event.getSource().getActual()` 是玩家，`getImmediate()` 是投射物，`String(getImmediate().getType())` 是 `tacz:bullet` 或 `minecraft:arrow`。要求有投射物，法術自己打出的傷害就不會再觸發一次。TaCZ 的子彈傷害來源也是這樣組的（`EntityKineticBullet#createDamageSources`，javap）。
- 特效延後 1 tick（`server.scheduleInTicks(1, ...)`），並先把目標的 `invulnerableTime` 設成 0，不然剛被子彈或箭打中的無敵時間會吃掉追加的傷害。
- 從命中點施放需要目標的 Iron's 法術：`magic.setAdditionalCastData(new TargetEntityCastData(target))` 再 `onCast`，寫法同 `/irons-spell` 第 3 步。
- `global.EG_SPELL_EXEMPT` 只擋得住 `onCast` 當下就打出傷害的法術（熾焰斬擊）。連鎖閃電、血刃、魔法箭是生成實體，之後幾個 tick 才打中，那時旗標已經關了，會被當成非職業法術扣到 25%。這種法術改用 `global.EG_ENGRAVING.allowSpell(player, spellId, ms)` 給一小段通行時間（2026-12-13 霆鳴）。
- 只有特效的雷：`EntityType.LIGHTNING_BOLT.create(level)`、`setVisualOnly(true)`、`moveTo`、`level.addFreshEntity(bolt)`。不會點火，也不會打到旁邊的人，傷害另外用 `target.attack(player.damageSources().magic(), n)` 補。
- 只對某個職業觸發的特效，測試前要先登記那個職業。沒登記時什麼都不會發生，也沒有錯誤訊息，看起來像壞掉。

## KubeJS 直接生成其他 mod 的法術實體、換彈事件

2026-12-13 Project Maintainer 在遊戲內確認（稀有星紋），實例在 `kubejs/server_scripts/eg_rare_engravings.js`：

- 法術做不到想要的樣子時（例如引導型、一次只出一把），用 `Java.loadClass` 載入實體 class，`new` 出來、設好傷害再 `level.addFreshEntity(entity)`。type 從 mod 的 `EntityRegistry.<NAME>.get()` 拿。
- 這種實體會打到動物、村民和玩家：先 `entity.addTag(...)`，再用 `EntityEvents.hurt` 看 `event.source.immediate` 的 tag，對不該打的目標 `event.cancel()`（放在 `try` 外面）。
- 換彈用 `TimelessGunEvents.gunReload(event => ...)`，`event.getEntity()`、`event.getGunItemStack()`。單人遊戲的 client 端也會觸發，要用 `player.getServer()` 判斷。剩餘子彈看 NBT 的 `GunCurrentAmmoCount` 和 `HasBulletInBarrel`。
- `level.playSound(null, ...)` 在 Rhino 會因為多載而報 ambiguous，改跑 `playsound` 指令。

只在本機 server 確認：startup script 最外層不能 `Java.loadClass` Iron's 的 `IronConfigParameters`，它的 static 區塊要讀學派註冊表，太早載入會丟 `ExceptionInInitializerError`。改成第一次觸發事件時才載入，實例在 `kubejs/startup_scripts/eg_apprentice_codex.js`。

## 原版物品模型的 `custom_model_data` 分支

2026-12-10 Project Maintainer 遊戲內確認（`kubejs/assets/iceandfire/models/item/dragonbone_bow.json`，`scripts/art/build_thunder_bow.py` 產生，#216）：帶 `CustomModelData:1` 的龍骨弓換成雷弦的模型，拉弓四段依序切換，一般的龍骨弓不變。

- 用 `kubejs/assets` 覆蓋 mod 的物品模型（見上面「KubeJS 覆蓋其他 mod 的 client 資源」），保留它原本的 `overrides`，在後面加 `{"predicate": {"custom_model_data": 1}, "model": "egsf:item/..."}`。後面符合的會蓋過前面的，所以帶 `CustomModelData:1` 的物品會換成我們的模型，一般的不變。
- 弓的拉弓階段：同一個 `custom_model_data` 再加 `pulling: 1`、`pull: 0.65`、`pull: 0.9`，跟原版弓的切換點一樣。
- 物品要帶 NBT `CustomModelData:1`，發物品的指令要加上。之前發出去的不會自己變。
- 模型的 `display` 縮放是以模型中心為準。握的地方不在中心時，放大會讓它離開手，平移要依旋轉後的位置補回去（`build_thunder_bow.py` 的 `keep_grip`）。旋轉的順序照 `ItemTransform`：`rotationXYZ` = Rx·Ry·Rz。
- 模型方塊的 `from`／`to` 每個座標都要在 -16 到 32 之間，旋轉角度只能是 -45、-22.5、0、22.5、45。超出範圍時整個模型檔會被拒絕（`'from' specifier exceeds the allowed boundaries`），物品變成紫黑方塊；dedicated server 不載入模型，本機驗證看不到。2026-12-10 冰龍鋼法器的杖尾放到 y -17 就是這樣，`build_frost_staff.py` 現在會先檢查。
- 每個 override 的模型可以有自己的 `display`。拉弓的模型可以換一個手持角度，例如拉弓時把弓打橫（`DISPLAY_DRAWN`，2026-12-10 Project Maintainer 遊戲內確認，#217）。

2026-12-27 本機 client 確認（雷弦重做）：

- override 的模型可以是 Forge 的 OBJ（`"loader": "forge:obj"`），`pull` 可以切成十段以上，每段一個模型。
- 一個 `.mtl` 裡的材質可以用不同的貼圖，其中一張可以是逐格貼圖。

## 畫在世界裡的箭矢特效與 TaCZ 槍的光澤（KubeJS client script）

2026-12-27 本機 client 確認（`eg_thunder_arrow.js`、`eg_thunder_glint.js`）。

- `RenderType.lightning()` 是相加混色，紫色在草地上變灰、在天空前變白。要看得出顏色，用 `RenderType.debugQuads()` 畫底色，只有中間的亮線用 `lightning()`。兩種要先後畫，拿第二個 buffer 會結束第一個。
- 不想讓原版的箭被畫出來：每一幀在 `AFTER_SKY` 把它的 `BoundingBox` 設成沒有大小。
- 拿掉某個音效：`PlaySoundEvent` 的 `setSound(null)`。
- TaCZ 的骨骼可以掛工作：`BedrockGunModel#setFunctionalRenderer(骨骼, part => { model.delegateRender((pose, buffer, context, light, overlay) => ...); return null })`。直接回傳 JS 函式會轉型失敗，要回傳 `null`，工作交給 `delegateRender`。
- 花紋的移動方向可以自己定：光澤的 `RenderType` 呼叫 `setupRenderState()` 之後，再用 `RenderSystem.setTextureMatrix(...)` 換成自己的矩陣。`design` 可以指向自己的灰階貼圖（`egsf:textures/glint/<名稱>.png`）（2026-12-28 本機 client 確認）。
- 讀貼圖用 `NativeImage.read(resource.open())`，它會自己關檔。在 script 裡呼叫那個 stream 的 `close()` 會丟 `IllegalAccessException`（同上）。
- client script 只在開遊戲時載入，重新載入材質包（F3+T）不會重讀。
- 實體的上下角度用 `getPitch()`，`getXRot` 在 KubeJS 找不到。

## playerAnimator 的玩家動作（KubeJS client script）

2026-12-10 寫在 `kubejs/client_scripts/eg_thunder_bow_aim.js`，Project Maintainer 遊戲內確認（#217：拉雷弦時第三人稱的手臂姿勢正確，放開就恢復）。來源是 player-animation-lib-forge-1.0.2-rc1+1.20 的 javap。

- **動作檔最上層要寫 `"version": 3`，`torso` 才是軀幹，位移單位是像素。** 沒寫（或小於 3）時 `torso` 會被當成 `body`：整個人一起轉，位移單位是格，`z: -6` 就是往前 6 格（player-animation-lib 1.0.2 `AnimationJson`，2026-12-28 維修台的錘擊動作踩到，本機 client 確認）。變形神兵與雷弦的動作檔沒有寫版本，是照 `body` 的效果調好的，不要只補版本號。
- 動作檔放在 `kubejs/assets/<ns>/player_animation/<檔名>.json`。id 是 `<ns>:<檔案裡 "name" 的小寫>`，不是檔名。格式是 emote JSON：`emote.moves` 每一格寫 `tick`、`easing`，加上身體部位（`rightArm`、`leftArm`、`torso`、`head`、`rightLeg`、`leftLeg`）的 `pitch`／`yaw`／`roll`／`x`／`y`／`z`。`degrees: false` 時角度用弧度。
- 播放：`PlayerAnimationAccess.getPlayerAnimLayer(player).addAnimLayer(優先度, new ModifierLayer())`，每個玩家只加一次。要播時 `layer.setAnimation(new KeyframeAnimationPlayer(PlayerAnimationRegistry.getAnimation(id)))`，停的時候 `setAnimation(null)`。
- 「每個玩家只加一次」要用 `getPlayerAnimLayer(player)` 回傳的 `AnimationStack` 當 `WeakHashMap` 的鑰匙，不要用玩家。`Entity#equals` 只比 ID，重生後的玩家沿用舊 ID（1.20.1 javap），會拿到舊身體上的動作層，動作不見又沒有錯誤訊息。
- 只在 client 發生，`ClientEvents.tick` 裡把 `player.level.getPlayers()` 每個人都檢查一次，其他玩家的動作才看得到。不要寫 `level.players()`：KubeJS 的 `getPlayers()` 讓 `players` 變成清單，呼叫它會丟 `TypeError`，姿勢不會播（#321 修正，2026-12-20 Project Maintainer 遊戲內確認；CI 的 `check_kubejs_rhino.py` 會檢查）。dedicated server 不載入 client script，本機驗證看不到。

## 讓怪物不能換目標（KubeJS startup script）

2026-12-28 本機 server 確認（`eg_war_cry_hold.js`）：`LivingChangeTargetEvent` 的 `setNewTarget(玩家)` 在怪物換目標的當下就改掉。只在每 tick 結束時 `setTarget` 不夠，有些 Boss 在同一 tick 裡換了目標就出手（Iron's 的提洛斯：三隻鐵巨人圍毆時，打在前鋒身上的比例從 11% 變成 72%）。

- startup script 要呼叫 server script 的函式時，用 `global.<名稱>` 傳。**`global` 裡的值不能設成 `null`**：Rhino 讀到會丟 Java 的 `NullPointerException`，JS 的 `try/catch` 接不住，server 直接 crash。不要用時改成回傳 `null` 的函式。

## 鏡頭運鏡與取代 HUD 的介面（KubeJS）

2026-12-20 Project Maintainer 單人遊戲內確認（`eg_repair_bench_scene.js`、`eg_transform_bench_scene.js`，client 與 startup 各一份）。事件在 startup script 登記，再透過 `global` 呼叫 client script。

- 移動鏡頭：`ViewportEvent$ComputeCameraAngles` 裡用 `event.setYaw`／`setPitch`，位置用 `event.getCamera().move(前, 上, 左)`。`Camera#move` 在原版不公開，是 Ice and Fire CE 與 Cataclysm 的 access transformer 打開的；世界座標的位移要投影到 `getLookVector`、`getUpVector`、`getLeftVector`。
- 只在畫面上換掉手上的物品：`RenderPlayerEvent$Pre` 把鎚子放進選取的格子，`$Post` 馬上還原，每 tick 再補還原一次。第一人稱的手用 `RenderHandEvent` 取消。
- 取代 HUD：在 `RenderGuiEvent$Pre` 畫完自己的東西再 `setCanceled(true)`，其他 HUD 就不畫。滑鼠用 `mouseHandler.releaseMouse()` 放開。
- Gnetum 會快取 HUD，取消 `RenderGuiEvent$Pre` 之後舊的快捷列和小地圖還留在畫面上。窗口開著時把 `Gnetum.config.enabled` 換成 `new TwoStateBoolean(AnyBooleanValue.OFF)`，關掉再換回來，不會寫進設定檔（2026-12-23，`eg_guild_talk_scene.js`）。
- 藏名牌：`RenderNameTagEvent` 設 `setResult(DENY)`。
- 等玩家端回報時看真實時間，不要用 tick 數：伺服器補趕進度時幾十個 tick 會一口氣跑完。
- 點擊：`InputEvent$MouseButton$Pre` 只取消按下（`getAction() === 1`）。放開也取消的話，遊戲會以為那個鍵一直按著。

## 在世界裡畫貼圖面（KubeJS）

2026-12-23 Project Maintainer 單人遊戲內確認（晨昏絕響的刀光：`eg_vanguard_forms_star.js`、`eg_vanguard_forms_slash.js`）。

- startup script 用 `ForgeEvents.onEvent('net.minecraftforge.client.event.RenderLevelStageEvent', ...)`，包在 `Platform.isClientEnvironment()` 裡，透過 `global` 呼叫 client script。這個事件每幀會發很多次，先確認有東西要畫，再用 `Stage.AFTER_PARTICLES.equals(event.getStage())` 挑階段。
- 圖層用 `RenderType.eyes(貼圖)`：全亮、疊加發光、黑色等於透明、不寫深度。它只畫單面，兩面都要看到就把四個角反過來再畫一次。
- 從 `Minecraft.getInstance().renderBuffers().bufferSource()` 拿 buffer，畫完呼叫 `endBatch(圖層)`。頂點用 14 個參數的 `vertex(x, y, z, r, g, b, a, u, v, overlay, light, nx, ny, nz)`，一個頂點只呼叫 Java 一次。
- 座標要自己減掉相機位置，再乘 `event.getPoseStack().last().pose()` 的旋轉。
- 整段包 `try/catch`，出錯就停止繪製，不要每幀重試。
- 沒有 shader 時，會變化的效果（碎裂、消失）先畫成一格一格的貼圖，再依時間換 UV。

## 從 KubeJS 啟用資源包（client script）

2026-12-12 寫在 `kubejs/client_scripts/eg_chinese_bridge_enable.js`，Project Maintainer 用新的實例遊戲內確認（#243）：第一次進世界重新載入一次，ChineseBridge 轉的 Apotheosis 變成中文；退出再進一次不會再重新載入。來源是 kubejs-forge-2001.6.5 `ClientEvents` 的 javap、1.20.1 官方 Mojang mappings，以及 client jar 裡 `Options#updateResourcePacks` 的 bytecode。

- `ClientEvents.loggedIn(event => …)`：玩家進入世界時觸發。這時其他 mod 在背景產生的資源包已經寫好，初始載入也結束了，重新載入不會被吃掉。
- `Minecraft.getInstance().getResourcePackRepository()` 拿到 `PackRepository`。先 `reload()` 重新掃描 `resourcepacks/`，再用 `getAvailableIds()`、`getSelectedIds()` 查 id。資料夾裡的資源包 id 是 `file/<檔名>`。
- 已選清單越後面優先度越高。把 id 加到 `new ArrayList(repo.getSelectedIds())` 的最後面再 `repo.setSelected(清單)`，就是放在最上層。
- 接著呼叫 `mc.options.updateResourcePacks(repo)`：它照已選清單重建 `options.txt` 的 `resourcePacks`、存檔，清單有變才重新載入。只呼叫 `setSelected` 不會存檔，下次啟動就沒了（ChineseBridge 260731 就是這樣）。
- 這些都是原版方法，在 client script 裡直接用 Mojang 名稱就可以。dedicated server 不載入 client script，本機驗證看不到。

## KubeJS 擋鐵砧的結果（startup script 的 `AnvilUpdateEvent`）

2026-12-19 `/smoke` 遊戲內確認（單人，commit `5fef009`，`kubejs/startup_scripts/eg_guild_gear_anvil.js`）。

- `ForgeEvents.onEvent('net.minecraftforge.event.AnvilUpdateEvent', event => { … })`：`event.getLeft()`、`event.getRight()` 是兩個輸入，`event.setCanceled(true)` 之後鐵砧不出結果，也不花材料。右邊空著（只改名）時不要取消。
- 事件處理要包 `try/catch`，沒接住的錯誤會讓 server 崩潰。

## KubeJS 取消右鍵方塊，同時擋住手上物品

2026-12-19 `/smoke` 遊戲內確認（單人，commit `5fef009`，`kubejs/server_scripts/eg_guild_repair.js`）。

- 只在 `BlockEvents.rightClicked` 取消，擋不住接下來的「使用物品」，有右鍵技能的武器照樣會放。要記下點擊的 tick，再用 `ItemEvents.rightClicked` 取消同一個 tick 和下一個 tick 的使用。
- `event.cancel()` 會丟 `EventExit`，要放在 `try/catch` 外面（CI 的 `check_kubejs_rhino.py` 會檢查）。

## KubeJS 退回其他 mod 介面裡的材料

2026-12-19 `/smoke` 遊戲內確認（單人，commit `5fef009`，`kubejs/server_scripts/eg_scroll_training.js`，Iron's 奧術鐵砧）。

- `PlayerEvents.tick` 裡用 `String(player.containerMenu.getClass().getName())` 認介面，`menu.getSlot(n).getItem()` 讀結果。不合規定就把一個輸入 `slot.set(EMPTY)`、`placeItemBackInInventory(copy)`，再 `menu.broadcastChanges()`。實測快速搶點拿不到結果。
- 只搬輸入格。結果格是預覽，搬走會複製物品。

## KubeJS 註冊 3D 方塊、動態貼圖與 client 粒子

2026-12-19 Project Maintainer 遊戲內確認（#319，公會維修台，`eg_guild_repair_items.js`，粒子的 script 後來併進 `eg_upgrade_altar.js`）。來源是 `kubejs-forge-2001.6.5-build.26` 的 javap。

- 方塊：`event.create(id).model('egsf:block/<檔名>').box(0, 0, 0, 16, 11.5, 16).notSolid().renderType('cutout').lightLevel(0.5)`。`box` 的單位是 1/16 格，`lightLevel` 是 0–1 再乘 15。模型檔名不要跟方塊 ID 一樣，KubeJS 會自己產生那一個。物品模型會跟著用，`display` 寫在方塊模型裡。
- 不是完整方塊就要 `notSolid()`，不然下面的地板不會畫出來。
- 發光的面要兩個設定：`forge_data` 的 `block_light`／`sky_light` 15 只管光照，直立的面仍會依朝向壓暗，白色看起來是灰的；再加 `"shade": false` 才會全亮（後者待遊戲內確認）。
- 方塊可以用 Forge 的 OBJ（2026-12-28 雲端 client 確認，`guild_repair_bench_model.json`）：模型 json 同時寫 `"parent": "minecraft:block/block"` 與 `"loader": "forge:obj"`，物品圖示就有原版方塊的角度。`.mtl` 的 `Ka` 在方塊上一樣是自己的亮度。
- 在 client 找附近的某種方塊：`LevelChunkSection.maybeHas` 先篩，`getStates().count` 數有幾個，數量變了才逐格讀。Rhino 逐格讀一個 section 要十幾毫秒，每秒一次會頓。
- 鏡頭移走時要藏起 TaCZ 的槍：取消 `RenderHandEvent` 沒用，在 `com.tacz.guns.api.client.event.BeforeRenderHandEvent` 把 `getPoseStack()` 推到鏡頭後面（2026-12-28 雲端 client 確認，`eg_repair_bench_scene.js`）。
- 在 HUD 顯示物品冷卻：`graphics.renderItem(stack, x, y)` 之後 `graphics.renderItemDecorations(mc.font, stack, x, y)`，會自動畫出玩家自己那個物品的冷卻灰底，不用 server 另外送（2026-12-28 雲端 client 確認，`eg_class_skill.js`）。TaCZ 有沒有在瞄準：server 端 `IGunOperator.fromLivingEntity(player).getSynIsAiming()`。
- 一行以 `[` 開頭時，上一行要有分號，不然會接成同一句（`push(...)[...]`），錯誤訊息是 `Cannot call method "forEach" of undefined`。
- 動態貼圖直向排列影格，旁邊放 `.png.mcmeta`。單格邊長用 16 的倍數，否則整個方塊圖集的 mipmap 等級會被拉低。
- client 粒子：`level.spawnParticles(options, false, x, y, z, vx, vy, vz, 0, 1)`，數量寫 0 會放一顆帶速度的粒子。自訂顏色用 `DustParticleOptions`、`DustColorTransitionOptions` 加 `org.joml.Vector3f`。`end_rod` 近看是很大的白色方塊，不適合放在小模型旁邊。

## KubeJS 用書本當對話畫面、代收 FTB Quests 的任務

2026-12-23 本機 server 探針與遊戲畫面確認（`kubejs/server_scripts/eg_guild_npc.js`）：

- **開畫面**：連續送三個封包：把手上那格換成 `minecraft:written_book`（`ClientboundContainerSetSlotPacket(-2, 0, slot, book)`）、`ClientboundOpenBookPacket`、再換回真正的物品。只有那位玩家看得到，物品沒有真的被動到。文字的 `clickEvent` 用 `run_command` 跑自己註冊的指令。
- 一頁 14 行，中文一行約 12 字，超過的會直接被切掉，沒有提示。
- 物品名稱用 `{translate: stack.getDescriptionId()}` 交給玩家端翻譯。dedicated server 沒有 `kubejs/assets` 的語言檔，`getString()` 只會得到 `item.egsf.…`。
- **交貨**：`task.submitTask(data, player)`，付款 `data.claimReward(player, reward, true)`。`claimReward` 不檢查有沒有完成，可重複任務付完就重置，再叫一次會再付一次，所以前面一定要先問 `data.isCompleted(quest)`。
- `getOrCreateTeamData(player)` 對 Rhino 有歧義，改傳隊伍 ID。
- **可重複的任務有沒有做過**：付款後任務會重置，`data.isCompleted(quest)` 又變回 false，要問 `data.getCompletionCount(quest) > 0`。次數是整隊的（2026-12-23 本機 server 探針）。
- **任務的圖示**：`rawIcon` 是 private，先 `quest.writeData(new CompoundTag())`，再讀裡面的 `icon`（字串，或帶 `id`、`tag` 的 compound）。變形神兵、TaCZ 槍的 NBT 都在，client 用 `Item.of(id, tag)` 畫得出來（2026-12-23，變形神兵在遊戲裡看過，槍還沒）。
- **不要叫 `quest.getTitle()`**：會丟 `AbstractMethodError`，`try/catch` 接不住，`tick` 會整個中斷。用 `getRawTitle()`。
- 實體的 `moveTo(x, y, z, yaw, pitch)` 與 `distanceToSqr(x, y, z)` 找不到方法，用 `setPositionAndRotation` 與自己算的距離。
- 會轉向的方塊：`event.create(id, 'cardinal')`，模型正面朝北，放下時正面朝玩家。

## 吃東西之後做事（KubeJS `ItemEvents.foodEaten`）

2026-12-25 在本機 server 用一位真人玩家的 client 確認（`eg_guild_dishes.js`）：

- server script 的 `ItemEvents.foodEaten(event => …)`，`event.player`、`event.item.id` 可用。包括 KubeJS 自己註冊的食物。
- 事件當下食物自己的效果還沒算完，用 `scheduleInTicks(1, …)` 延後一 tick 再加自己的。
- `player.potionEffects.getActive('minecraft:speed')` 拿得到目前的效果，沒有就是 `null`；移除用 `player.removeEffect('minecraft:speed')`。
- 遊戲時間用 `level.getTime()`，`getGameTime()` 叫不到。

## 把一隻生物換成自己的 3D 模型（KubeJS）

2026-12-23 遊戲畫面確認（`eg_guild_figures.js`，client 與 startup 各一份）：

- `RenderLivingEvent$Pre` 裡自己畫，再 `setCanceled(true)`，原本的生物就不畫；影子還在，名牌不會出現。畫的時候原點在腳底、還沒轉向，要自己照 `yBodyRot` 轉。
- 模型借一個沒人拿得到的物品（`egsf:npc_part`），每個零件一個 `CustomModelData`，`ItemBuilder.modelJson` 寫 `overrides`。用 `ItemRenderer.renderStatic(stack, ItemDisplayContext.NONE, 光, NO_OVERLAY, pose, buffers, level, 0)` 畫，物品方塊的中心在原點。
- 關節：先移到關節、轉、再移回來。`Axis.YP.rotationDegrees(角度)` 給 `PoseStack.mulPose`。
- 認出是哪一隻：玩家端看不到 tag，用名字加 `isNoAi()`。
- 沒有 AI 的生物，身體（`yBodyRot`）在玩家端會慢慢跟著頭轉，頭離正面太遠就整個人轉走。要固定朝向就用 `getYaw()` 畫，並限制 `setYHeadRot` 的角度。給 `setYHeadRot` NaN 時，玩家端會當成 0（朝南），伺服器的 `Rotation` 看起來仍然正常，所以四個方向都要在遊戲裡看過。
- 模型座標上限 32，人形整個往下移 4 單位才放得下（`scripts/art/npc_figure.py` 的 `DOWN`）。
- 顏色要比設計圖亮一點，遊戲會把每一面都壓暗。

## Patchouli 的書與多方塊提示（不用另外做 mod）

2026-12-30 在本機 server 與真的 client 確認，Patchouli 1.20.1-85。範例：`patchouli_books/stellar_rites/`、`eg_stellar_rites.js`。

- 書放在遊戲資料夾的 `patchouli_books/<名稱>/`，ID 是 `patchouli:<名稱>`。內容一律放 `en_us/`，直接寫中文也可以；其他語言資料夾只是翻譯，不能單獨存在。
- 用自己的物品當書：`dont_generate_book` 加 `custom_book_item`，在 server script 的右鍵事件呼叫 `PatchouliAPI.get().openBookGUI(player, id)`。
- 秘密條目：條目加 `secret: true` 與 `advancement`，沒解鎖時目錄完全不顯示。成就要有 `display`（可以 `hidden: true`），沒有 `display` 的成就不會送到 client。這一點是讀原版規則得知，沒有另外測過少了會怎樣。
- 世界裡的半透明提示：client script 用 `makeSparseMultiblock` 加 `showMultiblock`，自帶進度條與「完成！」。給的位置要比中心低一格。完成後要自己呼叫 `clearMultiblock`。
- `version` 寫數字會顯示成「1st 版」，寫文字會顯示「編者 版」。
- 半透明的閱讀畫面（`eg_rites_book.js`）：`ScreenEvent$Render$Pre` 用 `RenderSystem.colorMask(false, …)` 讓原版的深色背景畫不出來，`$BackgroundRendered` 再打開，並呼叫 `enableBlend()`，`book_texture` 的透明度才會有作用。
- 字的顏色在 `book.json`：`text_color`、`header_color`，`$(thing)` 用 `macros` 覆寫。`$(li)` 的圓點固定是黑色，深色底要自己寫符號。
- 閱讀時藏快捷列，除了取消 `RenderGuiEvent$Pre`，還要呼叫 `global.EG_TALK_HUD(false)` 停掉 Gnetum 的快取，關閉後傳 `true`。
- 第一人稱要連續的動作時，在 `RenderHandEvent` 取消原版，自己依時間算位置再畫。物品模型的 `predicate` 只會一格一格跳，而且數值限制在 0 到 1。
