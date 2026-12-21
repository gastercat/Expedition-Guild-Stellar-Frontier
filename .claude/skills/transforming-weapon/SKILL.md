---
name: transforming-weapon
description: 新增或修改 EG:SF 前鋒的「變形神兵」（永晝、碎星、裂空、燎原、星焰、殘月、落日、晨昏）時使用：從概念圖、共用零件模型、型態之間的變形，到第一人稱與第三人稱的視角和動作、Better Combat 手感、右鍵技能、充能與冷卻、輪盤，最後用工具與本機 server 驗證，並整理遊戲內測試步驟。
---

# /transforming-weapon

一把會變形的武器，所有型態共用同一組零件。規則以 [`AGENTS.md`](../../../AGENTS.md) 為準，設計決定以 [`11`](../../../docs/design/11_EGSF_Guild_Arsenal.md) §2 為準，KubeJS 寫法照 [`/kubejs`](../kubejs/SKILL.md)。一般的單一武器外觀用 [`/weapon-model`](../weapon-model/SKILL.md)，不用這份。

**目前狀態**：武器、配置台與技能都已實作，Project Maintainer 單人試玩過（2026-12-20）。Ch1–6 的任務、補發與配置台都接好了，還沒在遊戲內走過一遍。測試可以用 `/egsf_vanguard step <1-8>` 直接跳，或用 `/egsf_form <工作>` 照任務的規則走。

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
| 綁在副手的盾與暮影、充能、所有技能 | `kubejs/server_scripts/eg_vanguard_forms_skills.js` |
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

型態用編號互相指認：0 永晝、1 碎星、2 裂空、3 燎原、4 星焰、5 殘月、6 落日、7 晨昏。`EG_FORM_SETS` 與 `build_triform.py` 的 `PROBE` **順序必須一樣**，編號會存在武器上，新型態只能加在最後。

`build_triform.py` 要三張設計圖：型態總圖、重弩的圖與塔盾的圖（`.claude/art-briefs/vanguard_triform/tower_shield.webp`）。改完先不動任何東西重跑一次，`git status` 應該是乾淨的。美術 script 需要 numpy 與 Pillow，系統的 `python3` 不一定有；先確認，沒有就問 Yoi 要用哪個環境，不要自己安裝到系統。設計圖不放進 repo，跟 Yoi 要。

## 3. 概念圖

先看圖再動手，有問題先說：

- 只能有一端是刀刃。兩端都有刀刃，拿起來會插進身體。
- 要看得出哪些是現有零件（日輪、盾片、劍刃、握把）。需要新畫的零件越少越好。
- 純色背景、正面平視、左右各一格、大塊的面。光暈與特效之後由遊戲產生。
- 輪廓清楚、底色單純的圖可以直接取樣（落日：`floodfill` 去背、用多邊形切零件、只取一半再鏡射），比重畫更像原圖。發光的顏色跟黃銅太近時，用位置框出來。
- 看整體輪廓像什麼。兩道弧並排會變成 M 字，刀刃與配重要連成一道弧。
- 旗子與鎖鏈是一節一節的方塊，看起來會比圖上硬，先跟 Yoi 說明。

## 4. 模型與變形

1. 新零件照 `draw_glaive` 的做法：畫一條中線和寬度，再用 `RAMPS` 的固定色階上色。能量色會自動發光，也會跟著階級換色。
2. 把零件加進 `PIVOT`、`TIMING`，在 `FORMS` 放上新型態的姿勢。其他型態沒有的零件設成 `HIDDEN`。
3. 變形**只做「碎星 → 新型態」一段**（`change()`）。其他組合由 `path()` 經過碎星自動接起來，倒著播就是變回去，不用另外產生模型。
4. 新零件要從其他零件後面滑出來，不要憑空出現。
   - 例外是永晝（2026-12-21 起是雙手塔盾）：它跟任何型態都不共用零件，從碎星的劍身展開（`expand()`：先一條劍寬的盾，再用 `clipped_x()` 往兩側打開），拿法用 `blended()` 從大劍的轉到塔盾的。其他型態照舊經過碎星。貼圖轉過的方塊不能切，整塊進入範圍才顯示。塔盾與碎星格擋的拿法（`TOWER_SHOWN`／`TOWER_RAISED`／`GREAT_RAISED`）是從手勢的手臂角度反推的：最終方向 = 手臂 × 持握點 × display，已知前兩個就能解出 display。改了 `triform_tower*.json`、`triform_great_guard.json` 的手臂角度要一起重算，並量盾或劍離身體的距離（盾擊整段 ≥ 0）。
5. 攻擊時要伸長的武器，另外做幾個長度的模型（燎原的 `WHIP`、`stretched()`），用條件值快速切換。燎原是鎖鏈戰刃：整把戰刃橫著飛出去，握把留在手上。
6. 布料切成 1 單位寬的直條，逐條前後移動做出幾個模型輪播（星焰的 `waving()`），就會飄。這類模型排在變形之後，會蓋掉變形，所以變形期間條件值要回傳 0。
7. 刀鋒要朝模型的 −x，+x 會朝向手臂。

不跟其他型態共用零件的武器（晨昏）用自己的材質圖：`Parts` 另開一份（`b.twin`），零件標 `own`，模型用 `#2`、`#3`。從概念圖直接取樣又雜又不對稱，照輪廓用座標重畫才乾淨（`twin_texels`，左右對稱）。

限制：

- 座標全部在 −16 到 32，超出一點整個模型就變成紫黑方塊。太長的模型用 `packed()` 縮小存檔，`display()` 再放大回來，燎原這樣伸到約 4 格。
- 方塊只能轉 −45 到 45 度、每 22.5 度一格，而且一次一個軸。90 度由 script 換面處理。
- `overrides` **不會從 parent 繼承**，也是最後一個符合的生效。物品模型要自己有一份檔案，不能用 `.parentModel` 指過去。
- 先用 `preview_weapon.py` 畫正面、側面、變形中途與伸長的圖給自己看，再給 Yoi。Yoi 說可以才接下一步。

## 5. 第一人稱

- 拿在手上的位置由 `display()` 算，`PROBE` 的第三個數字是手握的高度。
- 變形時，盾會飛過畫面正中央。第一人稱只播 `VM_FIRST` 列出的那一段，其他人看到的仍然是完整動畫。
- 加型態或改姿勢後，用第 12 節的工具重算。**畫面中央的遮擋不超過 10%**。
- 第一人稱要等手舉起來才開始播。等待時顯示的是那一段的第一格，所以第一格也不能擋視線。
- 舉盾時的位置另外寫在 `shield_block`。盾平常約占畫面 7%，舉起來約 15%。

## 6. 第三人稱的動作

| 動作 | 檔案 | 優先度 |
| --- | --- | --- |
| 變形（接盾、展開、收合，各有倒播版） | `triform_{dock,spread,undock,swap}[_back].json` | 1500 |
| Better Combat 的攻擊 | 模組自帶 | 2000 |
| 技能 | `triform_{sweep,spin,haul,whirl,plant,reap,dash}.json` | 2050 |
| 左手架盾、舉盾 | `triform_{guard,block}.json` | 2100 |

- 變形用哪個動作由 `vpPoseOf()` 決定，擴充型態會自動沿用碎星的動作，通常不用改。
- 永晝是雙手塔盾（2026-12-21）：持盾手勢 `triform_tower` 的優先度 1990，在 Better Combat 的攻擊（2000）下面，盾擊的動作才看得到；舉盾 `triform_tower_block` 在格擋層（2100）。舊的單手劍盾時期，左手架盾（`triform_guard`）的寫法還留著，給副手裡還有舊盾的情況。
- **技能要有自己的動作，不要借用普通攻擊的動畫**（試玩時覺得少了東西）。分三段：蓄力、出手、收尾。出手只有 3–4 格，份量來自前後兩段。
- 在 `build_triform_poses.py` 用角度寫：0 是正前方，正數往右。每一列是身體轉向、前傾、手臂、刀刃方向、腳步，其他角度由 script 換算，並列出武器離身體的最短距離。負數就是插進身體，單位是 1/16 格；整段保持在 −0.6 以上。超過時跑 `python3 .claude/skills/transforming-weapon/tune_pose.py <動作名>`，它連兩格中間一起檢查，並把角度寫回去。還是不行就改兩件事：出手時每格不要轉超過 60 度；握的位置往柄尾移，柄尾太長一定會掃到身體。
- **轉身時前傾要是 0**，前傾只放在蓄力與收尾，否則頭會繞著髖部畫圓。身體要比刀刃晚一點，不要先轉。整圈的動作要在 `FEET` 填起訖角度，腳才會跟著轉，不會瞬間跳半圈。
- 武器的方向要用 `rightItem` 轉，只轉手臂時刀會翹起來。
- 要跟著普通攻擊的時機，每 tick 讀 `getUpswingTicks()`，數字變大就是開始揮。**不要把 JS 函式登記給 Better Combat 的 `ATTACK_START`**，會在揮任何武器時直接崩潰。
- 雙手各拿一把時，每一列多寫兩組：左手臂與左手刀刃。script 用鏡像算左手（`leftItem`）。
- 衝刺由玩家自己的 client 每 tick 設定速度（`VP_DASH`），server 只負責沿路判定（`SK_DASH`）。
- 傷害在第 10 tick 生效（`SK_WINDUP`；要更快的招寫進 `SK_QUICK`，晨昏的衝刺是 3），動作的出手也要對在第 10 tick。
- **動作層用 `AnimationStack` 當鑰匙存，不要用玩家。** 實體的 `equals` 只比 ID，重生後的玩家沿用舊 ID，`WeakHashMap` 會給回死掉那個身體的動作層，動作就全部不見，而且沒有錯誤訊息（2026-12-20 試玩）。`check_client.js` 會模擬死一次再放技能。
- 踏步只能由玩家自己的 client 執行（`VP_STEPS`）；蹲下或在空中時不移動。

## 7. 普通攻擊的手感

- 先借現成的連段給 Yoi 試，喜歡再調。裂空用的是 Simply Swords 的長戟，燎原用的是戰刃（warglaive），殘月用的是 Better Combat 的鐮刀。動畫只用名稱引用，不複製檔案。
- 所有倍率的平均必須是 1，否則 DPS 會偷偷變高。
- 拿雙手武器時副手不作用。只有永晝與晨昏是單手。
- 雙持時 Better Combat 會加快 1.2 倍，`EG_FORM_SETS` 的傷害要先除掉。兩把的 `category` 相同，才會用到 `DUAL_WIELDING_SAME_CATEGORY` 的連段；主手與副手各寫一份，平均倍率都是 1。

## 8. 技能、充能與冷卻

- 右鍵用 `ItemEvents.rightClicked`，再交給 `skCast(玩家, 物品, 動作名, 冷卻, 打擊)`。它會上冷卻、通知附近的 client 播動作，並在第 10 tick 確認武器沒換才出手。
- 新技能要在 `SK_BUSY` 填動作長度，這段時間不能切換型態。數值集中在檔案頂端的常數。
- **要按住右鍵的型態（碎星的格擋）不能把技能冷卻放在自己身上**：原版不讓冷卻中的物品被使用，連格擋一起擋掉。冷卻改掛在替身物品上（startup 的 `EG_FORM_COOLDOWN_ITEM`），輪盤與切換鎖都讀它；KubeJS 的劍用 `useAnimation('block')` 只拿得到姿勢，擋傷害要自己在 `EntityEvents.hurt` 取消（`skGuardHit`）。
- 同一個型態有第二招時（晨昏的星爆連斬），冷卻記在玩家狀態裡，不要搶物品冷卻。
- 假玩家對所有傷害免疫，受傷事件不會觸發；探針直接呼叫判定函式（`zz_guard.js`）。
- 每一招要在「存充能、花充能、控場」裡有明確的位置，不要跟現有的重複：

| 型態 | 右鍵 | 冷卻 | 充能 |
| --- | --- | --- | --- |
| 永晝 | 雙手塔盾，按住格擋，完美格擋震退；擋下時放震波（不擊退）與小戰吼 | 格擋無；震波 8 秒 | +1，完美 +2 |
| 碎星 | 按住格擋，擋下自動反劈；Shift+右鍵橫掃並破甲，滿 5 格變迴旋 | 橫掃 8 秒（掛在 `egsf:triform_sweep_cooldown`），反劈至少隔 1.5 秒 | 格擋 +1；反劈不花；橫掃全部用掉 |
| 裂空 | 突刺 8 格、抓人、護盾心 | 12 秒 | +1 |
| 燎原 | 甩鎖兩圈，點燃再引爆 | 10 秒 | 每圈 +1 |
| 星焰 | 插旗，15 格內隊友增傷、減傷、回復，8 格內的怪被星焰燒 | 20 秒 | 全部用掉 |
| 殘月 | 普攻疊印記，收割吃掉印記換傷害與回血 | 9 秒 | 吃到滿印記 +1 |
| 晨昏 | 往前衝約 7 格，穿過的怪各中一刀；Shift+右鍵星爆連斬 16 刀 | 衝刺 8 秒，有命中變 5 秒；連斬 20 秒（記在玩家身上） | 衝刺有命中 +1；連斬全部用掉 |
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

落日是 TaCZ 的槍（Project Maintainer 2026-12-20 定，傷害與 40 格射程試玩後定案）：

- 變形先播在我們自己的物品 `egsf:triform_crossbow` 上，15 tick 後由 `sbArm()` 換成 `tacz:modern_kinetic_gun`（`GunId` 是 `egsf:setting_sun`），兩者長得一樣。NBT 整份帶著走，剩幾發箭、裝哪個箭匣，換去別的型態再回來都還在。
- 判斷「是不是落日」一律用 `vfId()`／`global.EG_FORM_ID`，不要直接比物品 ID：所有 TaCZ 的槍都是同一個物品。冷卻也是，所以換到落日不上 3 秒鎖。
- 模型由 `scripts/art/build_setting_sun_gun.py` 從 `FORMS['crossbow']` 轉出來，骨架、動畫、狀態機與音效用 Helldivers 槍包的 CB-9，缺了那個槍包就不能動。改了弩的外觀，兩支 script 都要重跑。
- 技能是擴充彈匣那一格的箭匣：沒裝是 5 發爆裂箭，釘箭匣 3 發、擴充箭匣 8 發，強化版是 5 發與 12 發（`eg_tacz_mags.js` 的 `CASE_UPGRADES`）。破甲箭匣 5 發，不爆炸、疊破甲（`SK_PIERCE`）。擴容等級 1–3 已經用完，新箭匣只能用 3、5、8、12 發。判斷用 `IGun#getAttachmentId`。箭匣在軍需處賣（`scripts/build_contracts.py`）。
- 爆炸自己算（`sbBlast`），不用 TaCZ 或原版的 explosion，才不會破壞方塊或傷到隊友與寵物。範圍量到怪的邊緣，不是中心。
- 瞄準鏡立在 `sight_folded` 的墊高座上，才不會被箭匣擋住；沒裝鏡時顯示 `sight` 的準星。這兩根骨骼由 TaCZ 自動切換。
- 換彈不吃子彈：槍的 data 寫 `"reload": {"infinite": true}`。
- 變形時弩是平放的，拿法寫在 `FLAT`，由 `flat_display()` 從直立慢慢轉過去。第一人稱轉向時要往下沉，否則會掃過準心。
- R 同時是換彈與輪盤：拿著落日時點一下只換彈，按住 5 tick 以上才開輪盤。

盾牌與暮影：

- 盾要註冊成真正的 `ShieldItem`（`createCustom`），KubeJS 的一般物品不能格擋。
- 盾只存在於拿著永晝時的副手，離開副手就消失，耐久算在武器上。副手有東西時不動它，只提示。暮影用同一套（`vfBindOffhand`、`vfIsBound`）。
- 副手揮擊時，Better Combat 用**副手那件物品**的屬性與附魔算傷害，所以暮影要帶一份（`skCopyToDusk`）。詞綴與寶石先算成數字再寫進去，本體與星紋不帶，免得效果算兩次。它的磨損每 4 tick 轉到主手。
- Better Combat 會讓 `getOffhandItem()` 在拿雙手武器時回傳空的，要讀真正的副手格用 `player.getInventory().getItem(40)`。

## 9. 輪盤

- 按住 R 開啟，放開切換，中央放開不動作。蹲下＋F 換到下一個。
- 格數與順序跟著武器 NBT 的 `EgForms`（例如 `"0,1,2,3"`）走，3 格與 4 格各有一張圖。新增型態不用重畫輪盤，配置台下排會自動多一個。
- 說明放在圓環上方，名稱與剩餘秒數放在圖示下方，充能放在準心下方。下方留給快捷欄提示。
- client 只送型態編號，能不能切由 server 決定，沒帶的型態不能切。
- 寫字只能用 Forge 加的那個 `drawString`，原因見 [`VERIFIED_FORMATS.md`](../../../docs/collaboration/VERIFIED_FORMATS.md) 的「KubeJS 呼叫原版方法的陷阱」。

## 10. 配置台

- 只能在配置台換，戰鬥中不能臨時改。選擇存在武器上，切換型態會一起搬。
- 把手上的型態換掉時，武器會立刻變成新放進去的那個。
- **不要用 `player.openChestGUI`**：它會先清空玩家整個背包，關掉才還原。照 `vlBuild()` 自己建立 `CustomChestMenu`，把真正的背包放進 `capturedInventory`。
- 取消點方塊不會擋住武器的右鍵技能，技能入口要經過 `skUse()`。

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
```

再照 [`/kubejs`](../kubejs/SKILL.md) 第 4 步啟動本機 server，用假玩家的探針確認：

- 每個型態互相切換，耐久、附魔、`EgTier` 都還在，盾有出現也有收走。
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

還沒做的：多人測試。
