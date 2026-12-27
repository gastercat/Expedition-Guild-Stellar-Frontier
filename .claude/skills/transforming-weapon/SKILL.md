---
name: transforming-weapon
description: 新增或修改 EG:SF 前鋒的「變形神兵」（永晝、碎星、裂空、燎原、星焰、殘月、落日、晨昏）時使用：從概念圖、共用零件模型、型態之間的變形，到第一人稱與第三人稱的視角和動作、Better Combat 手感、右鍵技能、充能與冷卻、輪盤，最後用工具與本機 server 驗證，並整理遊戲內測試步驟。
---

# /transforming-weapon

一把會變形的武器，所有型態共用同一組零件。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，設計決定以 [`11`](../../../docs/design/11_EGSF_Guild_Arsenal.md) §2 為準，KubeJS 寫法照 [`/kubejs`](../kubejs/SKILL.md)。一般的單一武器外觀用 [`/guild-model`](../guild-model/SKILL.md)，不用這份。配色與分量照 [`ART_STYLE.md`](../../../docs/design/ART_STYLE.md)。

**目前狀態**：武器、配置台與技能都已實作，進度與測試狀態以 [`PROGRESS.md`](../../../PROGRESS.md) 和 `11` §2 為準。測試可以用 `/egsf_vanguard step <1-8>` 直接跳，或用 `/egsf_form <工作>` 照任務的規則走；兩個都只能由玩家（OP）在遊戲裡打，不能從 RCON 送。

只在需要時再讀的附檔：

- [`model-and-poses.md`](model-and-poses.md)：概念圖、模型與變形、第一人稱、第三人稱的動作（第 3–6 節）。
- [`crossbow.md`](crossbow.md)：落日（TaCZ 的槍、箭匣、爆炸、瞄準鏡）。
- [`bench-and-wheel.md`](bench-and-wheel.md)：輪盤與變形配置台。

## 1. 已經定案的規則

Project Maintainer 2026-12-19 決定，要改先問：

- 名稱是「變形神兵 · 兩個字」，不寫「三」。
- 同時最多帶 4 個型態，四格都由玩家在變形配置台自選，順序也是。
- 每個型態的面板 DPS 相同，差別只在手感、範圍與技能。有附加傷害（例如燎原的火焰）就把基礎傷害等量調低。
- 外觀看公會階級，只換發光、飾邊與底色，造型不變。階級記在武器的 `EgTier`，不跟玩家即時變。後期才拿得到的型態，只做拿到時的階級以上：燎原（打完 Ch5 火龍）與星焰（Ch6）都從 C 起跳，晨昏（Ch4）從 D 起跳，寫在 `build_triform.py` 的 `FLOOR` 與技能 script 的 `SK_FROM_C`。新型態先查 `eg_guild_tier.js` 的 `GT_RANKS`。**失竊軍械來的型態不分階級**，跟同一隻頭目的公會改裝槍同系列：殘月（Ch5）跟叛焰一樣是焦黑、骨白與魂火，寫在 `OWN` 與 `SK_SOUL_FORMS`；落日（Ch6）跟轟鳴一樣是暗鋼、黃銅與熔岩（`TIERS['MAGMA']`，特效顏色是 `SB_LAVA`）。低階武器也顯示 C。
- 充能最多 5 格。一般格擋也給充能。有傷害往來就不會掉，脫戰 20 秒後每 3 秒掉 1 格（`skChargeAt`，輪盤的 `vwCharge` 要一起改）。
- 每個型態的冷卻各算各的，收起來照樣倒數。放完技能後，其他型態鎖 3 秒；永晝的格擋不鎖也沒有冷卻。

## 2. 檔案在哪裡

| 要改的 | 檔案 |
| --- | --- |
| 零件、姿勢、變形、階級顏色、拿在手上的位置 | `scripts/art/build_triform.py`（加 `--pack` 寫進 `kubejs/assets/egsf/models/item/`） |
| 技能的人物動作 | `scripts/art/build_triform_poses.py` |
| 輪盤的圓環圖 | `scripts/art/build_triform_wheel.py <型態數>` |
| 型態清單、名稱、說明、傷害、攻速、物品註冊、模型條件 | `kubejs/startup_scripts/eg_vanguard_forms_model.js`（`EG_FORM_SETS`） |
| 切換、NBT 搬移、冷卻鎖 | `kubejs/server_scripts/eg_vanguard_forms.js` |
| 綁在副手的暮影、充能、所有技能 | `kubejs/server_scripts/eg_vanguard_forms_skills.js` |
| 變形播到哪一格、第一人稱跳過哪一段、鎖鏈伸長 | `kubejs/client_scripts/eg_vanguard_forms_morph.js` |
| 變形與技能的動作播放、踏步 | `kubejs/client_scripts/eg_vanguard_forms_pose.js` |
| 配置台的方塊、帶哪四個的規則 | `scripts/art/build_transform_bench.py`、`kubejs/startup_scripts/eg_vanguard_forms_bench.js`（`EG_FORM_LOADOUT`） |
| 配置台的懸浮圓盤 | `kubejs/client_scripts/eg_transform_bench_scene.js`（位置、文字），圖用 `scripts/art/build_form_discs.py`，鏡頭在 `eg_repair_bench_scene.js` 的 `bsEnter` |
| 配置台寫入型態、備用的箱子介面 | `kubejs/server_scripts/eg_vanguard_forms_bench.js` |
| 落日的爆炸、釘住、換成槍 | `eg_vanguard_forms_shoot.js`，startup（TaCZ 掛鉤）與 server 各一份；槍在 `tacz/egsf_armory/`（`setting_sun`、`*_bolt_case`） |
| 強度階段、每階的 DPS 與型態 | `kubejs/startup_scripts/eg_vanguard_forms_growth.js`（`EG_FORM_STEPS`） |
| 任務、配給與補發做什麼、收什麼材料 | `kubejs/server_scripts/eg_vanguard_forms_quests.js`（`VQ_JOBS`、`VQ_ISSUE`） |
| 解鎖紀錄、強化武器、測試指令 | `kubejs/server_scripts/eg_vanguard_forms_growth.js` |
| 輪盤介面 | `kubejs/client_scripts/eg_vanguard_forms_wheel.js`，按鍵與掛鉤在 `kubejs/startup_scripts/eg_vanguard_forms_wheel.js` |
| 攻擊範圍、連段、持握姿勢、音效 | `kubejs/data/egsf/weapon_attributes/triform_*.json` |

型態用編號互相指認：0 永晝、1 碎星、2 裂空、3 燎原、4 星焰、5 殘月、6 落日、7 晨昏。`EG_FORM_SETS` 與 `build_triform.py` 的 `GAME_FORMS` **順序必須一樣**，編號會存在武器上，新型態只能加在最後。

`build_triform.py` 要三張設計圖，順序是型態總圖、重弩、塔盾，都在 `.claude/art-briefs/`。動手改之前，先原封不動重跑一次（約 45 秒），`git status` 應該是乾淨的（2026-12-23 確認）：

```bash
python3 scripts/art/build_triform.py .claude/art-briefs/vanguard_triform_forms.webp .claude/art-briefs/vanguard_triform_blast_crossbow.webp .claude/art-briefs/vanguard_triform/tower_shield.webp <scratchpad 裡的資料夾> --pack
```

重弩要用 `blast_crossbow` 那張。用 `scythe_crossbow` 也跑得完，但弩的模型會變。

美術 script 需要 numpy 與 Pillow，系統的 `python3` 不一定有；先確認，沒有就問 Yoi 要用哪個環境，不要自己安裝到系統。script 會讀的設計圖要 commit 進 `.claude/art-briefs/`（不會進 pack），換一台電腦才重跑得出來；缺圖時跟 Yoi 要。

## 3–6. 概念圖、模型、第一與第三人稱

改外觀、變形、拿法或人物動作之前，先讀 [`model-and-poses.md`](model-and-poses.md)。只改數值、技能或任務時不用讀。最容易出事的四條：

- 模型座標全部在 −16 到 32，超出一點整個模型就變成紫黑方塊。
- 第一人稱畫面中央的遮擋不超過 10%。
- 技能要有自己的動作，武器離身體的最短距離保持在 −0.6 以上。
- 不要把 JS 函式登記給 Better Combat 的 `ATTACK_START`，揮任何武器都會崩潰。

## 7. 普通攻擊的手感

- 先借現成的連段給 Yoi 試，喜歡再調。裂空用的是 Simply Swords 的長戟，燎原用的是戰刃（warglaive），殘月用的是 Better Combat 的鐮刀。動畫只用名稱引用，不複製檔案。
- 所有倍率的平均必須是 1，否則 DPS 會偷偷變高。
- 拿雙手武器時副手不作用。晨昏是雙持，其他型態都是雙手（永晝 2026-12-21 起也是）。
- 雙持時 Better Combat 會加快 1.2 倍，`EG_FORM_SETS` 的傷害要先除掉。兩把的 `category` 相同，才會用到 `DUAL_WIELDING_SAME_CATEGORY` 的連段；主手與副手各寫一份，平均倍率都是 1。

## 8. 技能、充能與冷卻

- 右鍵用 `ItemEvents.rightClicked`，再交給 `skCast(玩家, 物品, 動作名, 冷卻, 打擊)`。它會上冷卻、通知附近的 client 播動作，並在第 10 tick 確認武器沒換才出手。
- 新技能要在 `SK_BUSY` 填動作長度，這段時間不能切換型態。數值集中在檔案頂端的常數。
- **有兩招的型態（碎星的格擋與橫掃）不能把冷卻放在自己身上**：原版不讓冷卻中的物品被使用，連格擋一起擋掉。冷卻改掛在替身物品上（startup 的 `EG_FORM_COOLDOWN_ITEM`），輪盤與切換鎖都讀它；KubeJS 的劍用 `useAnimation('block')` 只拿得到姿勢，擋傷害要自己在 `EntityEvents.hurt` 取消（`skGuardHit`）。格擋自己的冷卻由 startup 的 `use` 回傳 false 擋下，client 與 server 都會問，畫面才不會對不上。
- 要幫技能加刀光，動作定案後照 `/guild-fx` 的 [`slash.md`](../guild-fx/slash.md)。
- 同一個型態有第二招時（晨昏絕響），冷卻記在玩家狀態裡，不要搶物品冷卻。
- 假玩家對所有傷害免疫，受傷事件不會觸發；探針直接呼叫判定函式（`zz_guard.js`）。
- 每一招要在「存充能、花充能、控場」裡有明確的位置，不要跟現有的重複：

| 型態 | 右鍵 | 冷卻 | 充能 |
| --- | --- | --- | --- |
| 永晝 | 雙手塔盾，按住格擋，完美格擋震退；擋下時放震波（不擊退）與小戰吼 | 格擋無；震波 8 秒 | +1，完美 +2 |
| 碎星 | 按住格擋，擋下自動反劈；Shift+右鍵橫掃並破甲，滿 5 格變迴旋 | 擋下第一擊後再舉 1 秒，冷卻 5 秒（`egsf:triform_guard_cooldown`）；橫掃 8 秒（`egsf:triform_sweep_cooldown`） | 格擋 +1；反劈不花；橫掃全部用掉 |
| 裂空 | 突刺 8 格、抓人、護盾心 | 12 秒 | +1 |
| 燎原 | 甩鎖兩圈，點燃再引爆 | 10 秒 | 每圈 +1 |
| 星焰 | 插旗，15 格內隊友增傷、減傷、回復，8 格內的怪被星焰燒 | 20 秒 | 全部用掉 |
| 殘月 | 普攻疊印記，收割吃掉印記換傷害與回血 | 9 秒 | 吃到滿印記 +1 |
| 晨昏 | 往前衝約 7 格，穿過的怪各中一刀；Shift+右鍵晨昏絕響：原地 16 刀，前 15 刀不擊退 | 衝刺 8 秒，有命中變 5 秒；連斬 20 秒（記在玩家身上） | 衝刺有命中 +1；連斬全部用掉 |
| 落日 | 沒有技能，右鍵是瞄準。釘箭匣：釘住 1.5 秒後引爆 | 無，靠換彈 | 釘箭命中時全部用掉，換範圍與傷害 |

- 要影響全隊所有傷害（近戰、槍、法術），在 startup script 用 `LivingHurtEvent`，加成放在 `global` 的 `WeakHashMap`，照 `eg_vanguard_forms_banner.js`。
- 持續給「回復」時，等效果結束再給下一次。原版只在剩餘時間是 50 tick 的倍數時補血，一直重設就永遠不補。
- 加在玩家身上的屬性，離開範圍、收旗、換旗都要收回（`skRallied`）。
- 立在場上的東西要比玩家高才看得到，旗面至少離地 2 格。用 `item_display`，直接顯示武器本身就有階級顏色。一定要處理收掉、重複施放，以及存檔後留下來的舊實體。
- Boss（`bospIsBoss`，血量 150 以上）會受傷，但不能被抓、拖動或震退。
- 抓人要**每 tick 重新算方向**，只推一次會停在不固定的位置。
- 多段攻擊時，前一段的擊退會把怪推出範圍，打完要把速度改掉。
- 普攻要有附加效果，在 `skKindle()` 依物品分流。技能自己的攻擊也會走到這裡，不想觸發就設旗標（殘月的 `skReaping`）。
- 附加傷害在下一 tick 才打，先存好 `invulnerableTime` 再還原，否則會吃掉隊友的攻擊。
- 特效跟著刀刃走，逐 tick 產生，角度與動作檔一致。不要用 `end_rod`，近看是白色大方塊。

落日是 TaCZ 的槍，規則不一樣，改它之前先讀 [`crossbow.md`](crossbow.md)。其他型態也要記得：判斷「是不是落日」一律用 `vfId()`／`global.EG_FORM_ID`，不要直接比物品 ID。

暮影（晨昏的副手）：

- 暮影只存在於拿著晨昏時的副手，離開副手就消失，耐久算在武器上。副手有東西時不動它，只提示（`vfBindOffhand`、`vfIsBound`）。永晝沒有副手物品；舊存檔副手裡的盾會被同一套程式收走。
- 副手揮擊時，Better Combat 用**副手那件物品**的屬性與附魔算傷害，所以暮影要帶一份（`skCopyToDusk`）。詞綴與寶石先算成數字再寫進去，本體與星紋不帶，免得效果算兩次。它的磨損每 4 tick 轉到主手。
- Better Combat 會讓 `getOffhandItem()` 在拿雙手武器時回傳空的，要讀真正的副手格用 `player.getInventory().getItem(40)`。

## 9–10. 輪盤與配置台

改輪盤（按住 R）或變形配置台之前，先讀 [`bench-and-wheel.md`](bench-and-wheel.md)。

## 11. 解鎖與成長

- **會哪些型態記在玩家身上**（GameStage `eg.form.<型態>`），**強度記在武器上**（NBT `EgStage` 1–8，決定傷害與 `EgTier`）。沒有 `EgStage` 的武器用 22 DPS 的基準值。
- 任務之後只呼叫兩個函式：`vgLearn(player, key)` 與 `vgRaise(player, step)`。`vgRaise` 直接改原本那把，不會變弱，附魔與寶石都留著。
- 輪盤、蹲下＋F 與配置台都看**拿著的人**會什麼。拿到自己不會的型態會退回碎星；不是前鋒就不能變形。
- 可用的型態少於 2 個時不開輪盤；會 4 個以內自動全部帶著。加型態時要在 `EG_FORM_SETS` 填 `source`（從哪裡學）。
- 測試用 `/egsf_vanguard step <1-8>`、`learn`／`forget <型態>`、`show`（需要 OP）。
- 公會裝備規則的章節寫在 `EG_FORM_STEPS` 的 `chapter`。新增型態時，`eg_weapon_penalty.js` 的 `WP_FORM_ITEMS` 也要加，漏掉就沒有框、也修不了。
- 技能的右鍵要先問 `skUse`：它會擋掉點配置台與維修台的那一下。指定物品的 `ItemEvents.rightClicked` 比不指定的先跑，維修台自己擋不到。
- KubeJS 給假玩家的 `player.stages` 永遠是空的，登記 GameStages 的假玩家資料也沒用。探針要測懲罰規則，就在測試 server 的 startup script 包住 `wpCheck`，傳入自己的 stage 清單。
- 星紋的規則在 `11` §4。用玩家名義造成、但不是近戰的傷害（落日的爆炸），要在 `enMuted` 為 true 時打，否則會觸發近戰星紋。技能的右鍵要走 `skClicked`，副手的武器才不會跟著放技能。
- 把滑鼠放開的介面只攔「按下」，不要攔「放開」：打開它的那個右鍵還按著，放開的訊號被吃掉，遊戲會以為一直按著。新增第九個型態時，`BD_FORMS` 要多一個圓盤位置。箱子介面一排只有 9 格，再多就要改排法。
- 讀寫 stage 一律經過 `vgStages`：GameStages 不替假玩家存紀錄，本機 server 的探針要換掉它。所以**真正的 stage 讀寫只有遊戲內測得到**。

## 12. 驗證

先跑不用開遊戲的檢查，需要 numpy：

```bash
python3 .claude/skills/transforming-weapon/check_form.py
```

它會檢查模型有沒有缺檔或超出範圍、每一種變形在每個階級有沒有選對模型、第一人稱的遮擋、平均倍率。遮擋超過時加 `--windows`，印出新的 `VM_FIRST` 貼回去。

改過 client script 就再跑這個。它用替身執行整支腳本，會抓到 server 測不出來的崩潰：

```bash
node .claude/skills/transforming-weapon/check_client.js kubejs/client_scripts/eg_vanguard_forms_pose.js
node .claude/skills/transforming-weapon/check_wheel.js
node .claude/skills/transforming-weapon/check_slash.js   # 晨昏絕響的刀光
```

再照 [`/kubejs`](../kubejs/SKILL.md) 第 4 步啟動本機 server，用假玩家的探針確認：

- 每個型態互相切換，耐久、附魔、`EgTier` 都還在；晨昏的暮影有出現也有收走。
- 技能的傷害、範圍、充能、冷卻，Boss 的例外，範圍外的怪沒受傷。
- 先 `forceload add` 測試區塊。沒有真人在線時，server 過 15 秒就停止更新所有實體，箭會停在半空、怪不會動，測試卻可能照樣通過。
- 假玩家的冷卻與使用時間不會自己倒數。測技能前先清掉冷卻與 `busy`，否則點了沒反應會誤判成壞掉。

**server 看不到模型、動作與輪盤。** 回報時照實說。

## 13. 交給 Yoi 測試

- 一般版和離線版一起給（[`/offline`](../offline/SKILL.md)）。給 `/give @s egsf:triform_sword`，再給一把 `{EgTier:"C"}`。
- 請 Yoi 看：第一、第三人稱的變形與技能、刀有沒有插進身體、怪的落點、踏步距離、輪盤的字。
- **Yoi 測完先看那個 Prism instance 的 `logs/kubejs/client.log` 與 `crash-reports/`**，再相信「正常」。動作曾經每 tick 出錯、完全沒播，試玩卻回報通過。
- 修改後只重跑受影響的檢查；改到共用的檔案才全部重跑。

## 14. 新增一個型態的順序

1. 定位、來源章節、技能先寫進 `11` §2，跟 Yoi 確認。
2. 概念圖（第 3 節）→ 模型與「碎星 → 新型態」的變形（第 4 節）→ 給 Yoi 看預覽圖。
3. `EG_FORM_SETS`、`VF_MODEL_ITEMS`、`vfRegisterWeapon`、`weapon_attributes`、中英文名稱。
4. 技能動作、`VP_SKILLS`、`VP_STEPS`，並把物品和技能加進 `check_client.js`。
5. 技能與 `SK_BUSY`。
6. 更新 `VM_FIRST`，`check_form.py`、`check_client.js`、`check_wheel.js` 都通過。
7. 驗證、匯出、更新 `11` §2。新踩到的陷阱補進這份與 `VERIFIED_FORMATS.md`。
