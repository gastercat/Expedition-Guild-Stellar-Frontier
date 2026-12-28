---
name: guild-gear
description: 新增或修改 EG:SF 公會自製的裝備（公會神裝、換色的武器、自訂法杖或槍）時使用：從概念圖、材質 script，到 KubeJS 物品或 TaCZ 槍包，接上懲罰表、tooltip 框、物品格外框等掛鉤，用任務換裝並決定軍需處要不要補發，最後在本機 server 確認讀得到，整理遊戲內測試步驟。
---

# /guild-gear

公會自製裝備的操作步驟。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，格式以 [`VERIFIED_FORMATS.md`](../../../docs/collaboration/VERIFIED_FORMATS.md) 為準。一般的 KubeJS 寫法照 [`/kubejs`](../kubejs/SKILL.md)，任務照 [`/quest`](../quest/SKILL.md)，本 skill 只補充做一件公會裝備特有的部分。

公會神裝的定位：打倒一章的 Boss 之後，公會用 Boss 的素材把那一章的裝備重鑄成自己的版本。它要讓玩家覺得「這是我們公會打出來的」，所以有自己的名字、外觀和 tooltip 框，但不能跳過下一章的關卡。

## 1. 先看已經做過的

| 裝備 | 做法 | 檔案 |
| --- | --- | --- |
| 奧術師 Ch1–6 的十二把法杖（初光到星殞、凜冬、月祈） | KubeJS 註冊的物品，網格模型，零件在手上會動，每把有自己的元素刃 | `kubejs/startup_scripts/eg_arcanist_staffs.js`（一張表，新法杖加一筆）、`kubejs/client_scripts/eg_arcanist_staff_model.js`、`eg_star_mark_blade.js` 的 `SX_BLADES`、`scripts/art/arcanist_staff.py` |
| 其中焚天（`egsf:corona_judgment`）與凜冬（`egsf:ice_dragonsteel_staff`） | 物品與數值沿用原本的檔案，只有外觀在上面那張表 | `kubejs/startup_scripts/eg_corona_staff.js`、`eg_frost_staff.js` |
| 日冕軍令 · 貫日（銃士 Ch5 步槍，`egsf:corona_decree`） | EGSF 自己的 TaCZ 槍包，模型照設計圖自己做，借 Daffa's Arsenal 的骨骼與動作，子彈是自己的 | `tacz/egsf_armory/`、`scripts/art/build_corona_gun.py` |
| 紫電神諭 · 霆鳴、天罰（銃士 Ch6，`egsf:thunder_assault`、`egsf:thunder_marksman`） | 同一個槍包，自己的模型與狀態機（多開配件槽），特效寫在 KubeJS | `scripts/art/build_thunder_guns.py`、`scripts/art/thunder_sounds.py`、`kubejs/server_scripts/eg_thunder_guns.js` |
| 燼魂雙誓 · 叛焰、熔獄機樞 · 轟鳴（銃士，失竊軍械打造，`egsf:dual_mac10`、`egsf:mg3`） | 同上，材質從設計圖投影到模型上。不是神裝，沒有特效，用可重複的任務收材料打造 | `scripts/art/build_stolen_arms_guns.py`、`scripts/art/build_stolen_arms_models.py`、`scripts/build_stolen_arms.py` |
| 長夜守燈 · 歸魂、獸鳴哨衛 · 齊鳴（奧術師 Ch5、Ch6 頭目武器，`egsf:soul_lantern`、`egsf:prowler_turret`） | KubeJS 物品，效果寫在 server script，看到的東西由 client script 畫，沒有實體。砲台的模型是從三視圖拆出來的零件 | `kubejs/*_scripts/eg_soul_lantern.js`、`eg_prowler_turret.js`、`scripts/art/build_soul_lantern.py`、`build_prowler_turret.py`、`build_cat_lantern.py`（守燈的彩蛋） |
| 天穹裁決 · 墜星（銃士，S 級，`egsf:falling_star`） | 同一個槍包，模型是空的，外觀由 client script 每幀畫。彈藥 `egsf:star_core` 是自己的，一顆等於 120 發，裝填寫在 Lua | `scripts/art/build_falling_star_gun.py`、`kubejs/client_scripts/eg_falling_star.js`、`tacz/egsf_armory/data/egsf/scripts/falling_star_logic.lua` |

新的裝備從最接近的那一件開始改。用 `grep -rn '<那件的 id>' kubejs config` 可以一次看到它接到哪些地方，第 4 步的清單就是這樣整理出來的。

## 2. 決定做法

| 要做的 | 做法 | 格式 |
| --- | --- | --- |
| 法杖 | KubeJS startup script 用 `irons_spells_js:staff` 註冊，屬性寫在 `setTier`。一般物品拿起來是平的 | `VERIFIED_FORMATS.md` 的「KubeJS 註冊自訂法杖」 |
| 近戰武器 | KubeJS startup script 註冊物品，屬性用 `modifyAttribute` | `VERIFIED_FORMATS.md` 的「KubeJS 註冊自訂法杖」 |
| 槍 | 在 `tacz/egsf_armory/` 加一把槍，引用已安裝槍包的模型，只放自己的材質 | `VERIFIED_FORMATS.md` 的「TaCZ 自訂槍包」 |
| 防具 | 借 LesRaisins Armor 的 `LrArmorItem` 註冊，可以放自己的 3D 模型；照 `eg_dragon_soul_armor.js` 和 `scripts/art/build_dragon_soul_armor.py` | `VERIFIED_FORMATS.md` 的「KubeJS 註冊 3D 防具」 |

- **先查授權。** 改作別人的模型或材質前，確認授權允許：TaCZ 預設槍的資源是 CC BY-NC-ND，不能換色；Daffa's Arsenal、edsMCJE 是 CC BY-NC，可以改作，要附出處、說明改了什麼、只限非商業。授權寫在槍包的 `credits.txt`（或物品旁的說明），作者名照原作。
- **引用，不要複製。** TaCZ 的槍包共用資源命名空間，`display` 可以直接指向別的槍包的模型、動畫和音效，repo 只放自己畫的材質。代價是我們的槍包依賴那個槍包，要寫進 `COMPATIBILITY.md`。
- **數值由 Project Maintainer 決定。** 先列出原版數值和這一章同職業裝備的數值給 Yoi 比較，再請 Yoi 定。槍的話要提醒：`damage_adjust` 是依距離查表，改 `damage` 時要一起改。

## 3. 美術

外觀照 [`ART_STYLE.md`](../../../docs/design/ART_STYLE.md)，模型照 [`/guild-model`](../guild-model/SKILL.md) 做。下面只補槍包換材質的部分。

1. Yoi 用 GPT 畫概念圖。Claude 先寫一份需求單給 GPT：主題、色票（hex）、哪些部分被模型固定不能改（例如槍的輪廓）、要避免的元素。
2. Claude 寫 `scripts/art/build_<id>.py` 產生所有圖檔（模型、材質、物品欄圖示），預覽輸出到 scratchpad。**不要手改產生出來的檔案**，要改就改 script 再跑一次。
3. 一次給 Yoi 兩三個版本並排比較，Yoi 挑完把參數定在 script 裡，再確認輸出和挑中的版本一樣。
4. TaCZ 的模型是幾百個小方塊，UV 碎成上千塊，所以花紋要用「立體材質」：把每個 texel 換回它在模型上的 3D 位置，在那裡算花紋，相鄰的面才會接得起來。讀模型、旋轉方向的陷阱都寫在 `scripts/art/tacz_geo.py` 的 docstring。

要跟一般附魔的物品分得出來時，照 `/guild-fx` 的 [`glint.md`](../guild-fx/glint.md) 加自訂光澤。槍要多開配件槽時，照 `/guild-model` 的 [`attachments.md`](../guild-model/attachments.md)。

名稱用烈陽金到熾焰紅這類漸層時，每個字一個顏色：一般 KubeJS 物品用 `formattedDisplayName`，法杖類型加進 `global.EG_STAFF_NAMES`，TaCZ 的槍在發槍指令的 `display.Name` 裡寫 JSON。lang 檔的名稱只能是單色。

## 4. 掛鉤清單

一件公會裝備要接到下面這些地方。漏掉任何一個都不會報錯，只會在遊戲裡少一樣東西，所以每一項都要在 PR 說明勾掉或寫出不接的理由。

- [ ] `kubejs/startup_scripts/eg_weapon_penalty.js` 的 `WP_GUN_CHAPTER`／`WP_SWORD_CHAPTER`／`WP_STAFF_CHAPTER`：決定描述欄的「裝備等級」「公會權限要求」，以及拿錯職業的懲罰。
- [ ] `kubejs/assets/legendarytooltips/frame_definitions.json`：公會神裝加進日冕框的 `selectors`：火系用 `tooltip_frames.png` 的 index 3，冰、雷、龍魂用 `tooltip_frames_forged.png` 的 0、1、2。要別的顏色就在 `build_tooltip_frames.py` 的 `VARIANTS` 加一組，不用重畫。物品寫 id，槍寫 `&GunId=<ns>:<id>`。`priority` 是**數字小的先套用**：指名物品的寫 5，靠等級的寫 10。一般裝備靠「裝備等級」自動套框，不用加。
- [ ] 物品格外框：武器與防具不用做，`kubejs/client_scripts/eg_tier_slots.js` 讀懲罰表的章節自動套用那一級的動態外框。沒有章節的遺物與戰利品加進它的 `TS_RELICS`。
- [ ] 星紋：決定這件武器能不能刻，規則見 `docs/design/11` §4。能刻的話：
  - `kubejs/startup_scripts/eg_engravings.js` 的 `EN_WEAPONS`，寫上職業。跟「第 6 章公會武器」不同批時，`enFits` 的文字也要改，它同時用在星紋的描述欄和刻錯時的提示。
  - 槍還要加進 `kubejs/server_scripts/eg_engravings.js` 的 `EN_GUN_KINDS`，並在 `EN_FX.hunter.hits` 給追獵的命中數。全自動的槍用「180 ÷ 單發傷害」換算，不要直接抄別把槍的次數，射速快的會一直觸發。漏掉的話，一般星紋在那把槍上不會觸發。
  - 判斷槍有沒有打空時，開膛式（data 檔的 `bolt` 是 `open_bolt`）不能看 `HasBulletInBarrel`，它會一直是 1。照 `eg_rare_engravings.js` 的 `rareGunEmpty`。
  - 武器自己有觸發特效時，特效的 script 要先檢查 `global.EG_ENGRAVING.of(stack)`，刻了星紋就停用（照 `eg_thunder_guns.js`）。
  - 用新的物品 ID 時，`kubejs/client_scripts/eg_engraving_tooltip.js` 的 `ET_ITEMS` 也要加，不然描述欄看不到星紋。TaCZ 的槍共用一個 ID，已經有了。
- [ ] 配方：KubeJS 註冊的物品本來就沒有配方；拿別的 mod 物品當公會裝備時，要在對應的 gates script 移除配方，否則可以提前合成。
- [ ] Loot Beams：掉在地上要有光柱的話，加進 `config/lootbeams/custom_config.toml` 的 `equipmentRegister.by_name`（武器）或 `light_config.toml` 的 `whitelist_by_name`（稀有品）。劍、斧、弓、防具之外的武器（槍、法杖、法術書）它都不認得。光柱顏色不用另外設：列在懲罰表（`global.EG_GEAR`）裡的裝備，會由 `eg_loot_beam_tiers.js` 照裝備等級上色。
- [ ] 名稱與 lang：`kubejs/assets/egsf/lang/` 或槍包自己的 `assets/egsf/lang/`，`zh_tw.json` 和 `en_us.json` 都要有。
- [ ] 軍需處補發：`kubejs/data/egsf/functions/quartermaster/ch<N>/<class>.mcfunction`。如果它就是這一章該職業的標準武器（日冕聖裁），補發要給它；如果是拿這一章的武器去換的升級（日冕軍令），就不給，弄丟了再換一次。在 PR 寫出選了哪一種。
- [ ] 文件：`docs/PROGRESSION_OVERVIEW.md` 該職業那一列、`CHANGELOG.md`；用到別的 mod 的資源時寫進 `COMPATIBILITY.md`。

## 5. 換裝任務

- 放在打倒 Boss 的任務之後，依賴那個任務（不能依賴可重複的任務，例如討伐令，它領完就重置，後面的任務會鎖回去），加一個 `gamestage` task 限定職業（`eg.class.<class>`）。
- 要交回前一階的裝備，跟前鋒進化武器、奧術師法杖階梯一樣。
  - 一般物品：`item` task 加 `consume_items: true`；「三把任一把」走 mcfunction，用 `clear @s #<tag>` 收（`forge/ch5_corona_judgment`）。不要用 Item Filters 的過濾器，FTB Quests 已經不認得（`VERIFIED_FORMATS.md`）。
  - TaCZ 的槍都是 `tacz:modern_kinetic_gun`，item task 比不了 NBT 的一部分。改用 `checkmark` task 加 command reward 呼叫 `kubejs/data/egsf/functions/forge/` 下的 mcfunction 收槍、發槍（寫法見 `VERIFIED_FORMATS.md` 的「mcfunction 收費與檢查背包」），任務設 `can_repeat: true`，交失敗時才不會白白用掉任務。
  - 交回的裝備有寶石孔（Ch5 起，`eg_guild_gear_sockets.js`）時，一定要走 mcfunction，不要用 `consume_items`：每一行 `clear @s <條件> 1` 前面先放一行 `egsf_refund_gems <同一個條件>`，寶石才會退回背包（`eg_guild_gear_gem_refund.js`）。`consume_items` 會連寶石一起吃掉。
- 文案照 `/quest`：說清楚要交什麼、數值是多少、不夠時會怎樣、能不能重來。

## 6. 本機驗證

照 `/kubejs` 第 4 步啟動 dedicated server，再確認：

- KubeJS 物品：`Loaded script startup_scripts:<檔名>`，探針印出物品的名稱 JSON 和主手屬性。
- 槍：`latest.log` 的 `[tacz/GunPackFinder]` 列出 `egsf_armory`；探針用 `TimelessAPI.getCommonGunIndex` 印出傷害、射速、射擊模式，數字要跟 data 檔一樣。
- mcfunction：在 server console 執行一次，`Executed N command(s) from function '...'` 的 N 要等於檔案的指令行數。少了代表有一行讀不進去。
- 探針驗完就刪，不要留在 repo 或測試 server 上。

**這一步只證明讀得到。** 模型、材質、名稱顏色、tooltip 框都只能在 client 看到。

## 7. 交給 Project Maintainer 測試

在 PR 說明寫測試步驟：

- **先登記職業。** 公會裝備的特效只對對應職業觸發，拿錯職業還會被懲罰表扣傷害。沒登記就測，特效不會出現，看起來像壞掉（2026-12-10 雷龍鋼的槍就是這樣）。
- 怎麼快速到達：`/gamestage add @s eg.class.<class>`，用 `/ftbquests change_progress` 完成 Boss 任務。
- 失敗的路：材料不夠、職業不對時，什麼都不收。
- 成功的路：收走的東西對、拿到的裝備對，名稱、外觀、tooltip 框、物品格外框都正確；槍要試全自動和半自動，數值的效果（例如著火）有出現。
- 可重複的任務再交一次。

Yoi 在遊戲裡確認後，把 `VERIFIED_FORMATS.md` 裡對應的「還沒看過」拿掉，附上日期。
