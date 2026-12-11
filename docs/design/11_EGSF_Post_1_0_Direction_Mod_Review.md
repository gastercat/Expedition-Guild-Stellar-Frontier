# EG:SF 1.0 之後的方向與候選 mod 評估

> Status: design source — 設計階段的外部意見，尚未核准實作。要確認目前做了什麼，以 `docs/design/INDEX.md` 列出的實作來源為準。

Dec 11, 2026 · Yoi

設計階段的外部意見，不是 repo 的決定。依據是 `main` 在 2026-12-10 的狀態（#224 星輝幣回收合併之後）：`PROGRESS.md`、`CHANGELOG.md`、`docs/design/`、`mods/*.pw.toml`、`scripts/art/`。排序照 Yoi 定的優先順序：風險 → 玩家體驗 → 版本線分離 → Not Doing。

## 0. 先更正一件事

```yaml
stale_assumption:
  what: "v0.8.x 的 Not Doing 清單（TaCZ、Iron's Spells、Better Combat、完整職業技能…）"
  status: 已經過期
  evidence:
    - pack 已發 v1.0.0（2026-12-09），TaCZ、Iron's Spells、Better Combat 都是三職業的基礎
    - 05 §7.1「已取代的決定」也寫明 v0.9.0 起兩者已成為 Gunner、Arcanist 的基礎
  suggestion: "Not Doing 改成按版本線各寫一份（見 §3 的 not_now），舊的 v0.8.x 清單只留在歷史"
```

## 1. 現況與缺口

```yaml
current_state:
  release: v1.0.0（Ch0–5，結局是火龍），測試狀態 PARTIAL
  baseline: { minecraft: 1.20.1, forge: 47.4.10, create: 6.0.8, ad_astra: 1.15.20 }
  mod_count: 102
  in_progress_after_1_0:
    - Ch6「龍族的回應」：龍鋼灌注、三職業 Ch6 武器、Cataclysm 兩張討伐令；內容完成但仍隱藏
    - 公會本身：星輝幣 PR1–2 已合併；PR3 軍需處商店、PR4 玩家商店／拍賣所（Lightman's Currency）未做

gaps:
  - id: G1
    name: 測試債
    severity: high
    detail: "PROGRESS 的「已合併、尚未在遊戲內測試」有 20 多項，多數只能多人測（非 OP、小隊討伐令、Gunner 低仇恨、隊友護盾、Guild Tier 隊伍進度）。Ch6 的 Create 前處理、冰龍雷龍實際難度也還沒測。"
    why_it_matters: "Invasion 的教訓（05 §7.1）就是在沒多人測過的系統上往上蓋。現在 Ch6 和經濟也開始往上疊。"
  - id: G2
    name: 前鋒承受魔法／無視護甲傷害
    severity: medium
    detail: "rc1 回饋的未定案項目。防具數值對 Boss 不夠，可能是傷害類型問題；等多人打過死者之王再決定。"
  - id: G3
    name: 主線打完之後的循環
    severity: medium
    detail: "目前只有合約板；討伐課、部門聲望、公會核心、商店都還沒有。星輝幣有入口（冷卻控制），出口只有補發與討伐令。"
  - id: G4
    name: 星界（Ad Astra）沒有內容
    severity: low_now
    detail: "Ad Astra 只是維度鎖住；Ch7–8 的火箭工程、前哨站評級都是預告。"
  - id: G5
    name: 美術方向沒有集中的地方
    severity: medium（對 Yoi 的負擔）
    detail: "每件裝備的色票、形狀取捨寫在各自 scripts/art/*.py 的 docstring 和 PR 裡；建築規則在 BUILD_STYLE §12–13，兩節互相矛盾（白色石英 vs 只用石磚）。見 §5。"
  - id: G6
    name: client 端渲染風險持續累積
    severity: medium
    detail: "Item Borders、Legendary Tooltips、FancyMenu、Aggro Indicator、ImmediatelyFast 都標「需要在 Windows 內顯確認」，而 Windows 內顯也還沒測。每加一個渲染 mixin 都在加這筆債。"
```

## 2. 候選方向（照優先順序排）

```yaml
directions:
  - rank: 1
    name: v1.0.x 多人測試與修正
    version_line: v1.0.x
    risk: 降低風險（這一項本身就是在還 G1）
    player_experience: 朋友第一次真正一起玩的體驗決定 pack 的口碑
    new_mods: none
    scope:
      - 用 /server-pack 從 v1.0.0 開服，至少兩人、一人非 OP
      - 順便帶 Windows 內顯跑一次（G6）
      - 依結果定 G2 的處理方式
    exit_criteria: "PROGRESS 的多人清單每項有 PASS／FAIL，FAIL 的開 issue"

  - rank: 2
    name: Ch6 發佈（解除隱藏）
    version_line: v1.1
    risk: medium（龍的難度、Create 前處理實跑都還沒測）
    player_experience: "打完火龍之後馬上有下一個目標；Ch6 已經做完，放著不發很可惜"
    new_mods: none
    prerequisite: rank 1 完成；Ch6 的冰龍、雷龍至少多人打一次
    note: "Ch6 討伐令已經收星輝幣，所以要跟 rank 3 的軍需處商店一起發，玩家才有地方花錢"

  - rank: 3
    name: 公會本身（PR3 軍需處商店 → PR4 玩家商店／拍賣所 → 討伐課 → 部門聲望）
    version_line: v1.1
    risk: medium（經濟漏洞；PR4 是唯一要加 mod 的一步）
    player_experience: 補上 G3，主線之間有事做，公會「像一個組織」
    new_mods: [Lightman's Currency]
    keep_small:
      - 公會核心先只做 Lv.1–2（任務核心、守城警報），失敗後果等 rank 1 的多人回饋
      - 部門聲望先只開已經存在的四個部門（炊事、工程、奧術院、軍械）

  - rank: 4
    name: Ch7 星界遠征第一段（月球前哨站）
    version_line: v1.2
    risk: medium-high（Ad Astra 第一次正式開放，太空材料要重新盤點戰利品）
    player_experience: pack 名字裡的「Stellar Frontier」第一次兌現
    new_mods: 盡量不加，見下面
    reuse_first:
      - "Cataclysm 已經裝了，PROGRESS 也寫明先驅者、咒翼靈骸、利維坦、斯庫拉、終界守衛者、遠古遺骸留給 Ch7"
      - "暮色森林還有 6 隻 Boss 沒用（PROGRESS「依設計屬於 v1.0.0 之後」）"
      - "Celestisynth 已裝，Rainfall Serenity 已經在 Ch6 文案埋伏筆"
    scope_mvp:
      - 月球 C 級前哨站：FTB Quests 打勾 + 交物品，不做自動評級
      - 火箭材料用 Create 半加工鎖（04 §13.10 的「必做」）
      - 交通分級只開第一段（見 §3 Paragliders）
    loot_audit: "Ad Astra 火星神殿等結構的箱子（PROGRESS 的附魔金蘋果盤點寫「太空開放再看」）"

  - rank: 5
    name: 守城與前哨站防禦（工程部砲台）
    version_line: v1.2（跟 Ch7 前哨站一起）
    risk: high（會拆方塊、打得到隊友、可能秒 Boss）
    player_experience: 銃士與工程部有新的定位
    new_mods: [Create Big Cannons]
    gate: "04 §13.9 的原則：砲台吃彈藥與維修、對 Boss 不強；先決定放在哪一章的哪一張討伐令"

  - rank: 6
    name: 武器記憶／星界灌注（08）、七詛咒（09）、融合職業（03 §6、§11.7）
    version_line: v1.3 以後
    risk: high（都是新系統，牽動三職業平衡）
    note: "等 Ch7 有了再說；它們依賴 Celestisynth 路線和 Ad Astra 進度"
```

## 3. 候選 mod

查詢方式：2026-12-11 讀 Modrinth 的版本頁。Modrinth API 從這裡連不到，所以「版本」欄是我打得開的那一頁，不一定是最新版；安裝前照 `/add-mod` 用 jar 再確認一次，特別是 Create 版本範圍。

```yaml
mods:
  - name: Lightman's Currency
    forge_1_20_1: "有。Modrinth 版本頁 1.20.1-2.2.3.2（Forge、1.20.1，2024-09-20）；專案頁 1.20.1 仍在支援清單，最新 1.20.1 build 安裝前再查"
    adds: 實體貨幣、錢包、銀行、玩家交易機與商店
    fit: "PR4 已經規劃好要用它；星輝幣 1:10 面額刻意跟它的預設一樣"
    risk:
      compat_create6_adastra: 低（不碰 Create／Ad Astra）
      gameplay: "中：要關怪物掉幣、箱子出幣、鑄幣機、村民改價（PROGRESS 已列）；錢包裡的幣任務吃不吃得到要先驗證"
      performance: 低
    version_line: v1.1
    verdict: 加（已經是既定方向）

  - name: Create Big Cannons
    forge_1_20_1: "有。5.11.0（2026-02-18），changelog 寫 Forge 1.20.1 支援 Create 6.0.8"
    adds: 大型火砲、砲彈、裝填與彈藥加工
    fit: "工程部、前哨站防禦、銃士的「火力校準者」定位（04 §13.9）；05 §7.1 原本就排在 rc1 之後"
    risk:
      compat_create6_adastra: "低到中：官方支援 6.0.8；需要 Ritchie's Projectile Library"
      gameplay: "高：砲彈會炸方塊，PvP 開著時打得到隊友，對 Boss 可能太強"
      performance: 中（爆炸與投射物）
    version_line: v1.2
    verdict: 候選，等 Ch7 前哨站的設計定了再加

  - name: "Create: Steam 'n' Rails"
    forge_1_20_1: "有。1.7.0+forge-mc1.20.1（2026-03-01）；版本頁沒寫 Create 版本範圍，05 記錄過 1.7.3"
    adds: 火車擴充（寬軌、窄軌、單軌、更多車廂與信號）
    fit: 交通分級的中期（04 §13.9）、公會據點之間的後勤
    risk:
      compat_create6_adastra: "未確認：1.6.5 對應 Create 0.5.1-h；1.7.x 是否要求 6.0.8 要讀 jar 的 mods.toml"
      gameplay: 低（火車不會跳關）
      performance: 中（大型列車網路）
    version_line: v1.2
    verdict: 候選，安裝前先用 scripts/find_in_jars.py 確認 Create 範圍

  - name: Paragliders
    forge_1_20_1: "專案頁列出 1.20.1 與 Forge、最近有更新，但頁面沒把 Forge 對到 1.20.1；05 記錄過 20.1.3"
    adds: 滑翔傘、耐力條、火焰上升氣流
    fit: 交通分級的第一段；只能往下滑，不算「太早無限制飛行」
    risk:
      compat_create6_adastra: 低
      gameplay: "低：耐力可以設成跑步、游泳也消耗；要看會不會跟 Better Combat 的翻滾或衝刺搶按鍵"
      performance: 低（上升氣流高度設太高才會有負擔）
    version_line: v1.2
    verdict: 推薦，最便宜的探索體驗升級

  - name: "Create: Copycats+"
    forge_1_20_1: "專案頁列出 1.20.1 與 Forge，約一個月前更新；頁面沒寫支援 Create 6"
    adds: 大量 copycat 方塊（可以套任何材質的樓梯、牆、柵欄等形狀）
    fit: "幫玩家自己蓋據點（正好對應 BUILD_STYLE §12 的「塑形方塊佔比 ≥25%」）"
    risk:
      compat_create6_adastra: "未確認：要讀 jar 的 Create 範圍"
      gameplay: 無（純裝飾）
      performance: 中（copycat 方塊的渲染，內顯要看）
    version_line: v1.1（可選）
    verdict: 可選；如果 v1.1 有「蓋自己的公會廳」任務再加

  - name: Mowzie's Mobs
    forge_1_20_1: "有。1.7.1 版本頁（Forge、1.20.1，2025-02-23）；05 記錄過 1.8.2，兩者不一致，安裝前再查"
    adds: 中期 Boss 與菁英怪
    fit: 中期 Boss Gate
    risk:
      compat_create6_adastra: 低
      gameplay: "中：自然生成要關，跟 Cataclysm 一樣只走討伐令"
      performance: 中
    version_line: v1.3 以後
    verdict: "先不加。Cataclysm 剩下的 6 隻和暮色森林剩下的 6 隻已經比 Ch7–8 需要的多"

  - name: "Ad Astra: Giselle Addon"
    forge_1_20_1: "不確定。打得開的 6.5 是 Fabric beta（2024-02），changelog 說它是 Ad Astra 1.15.8 之後的 alpha；沒找到對 1.15.20 的 Forge 版"
    adds: Ad Astra 跟其他科技 mod 的整合、太空服升級
    fit: 低，它主要接 Mekanism 等 EG:SF 拒絕過的科技 mod
    risk:
      compat_create6_adastra: 高
    version_line: none
    verdict: 不加；火箭與太空服的進度用 KubeJS + Create 半加工做

not_now:
  - { mod: "Apotheosis（Modern Ragnarok）", reason: "改整包掉落與附魔，05 已建議 1.0 之後；跟 Ch7 同時加會分不出問題來源", line: v1.3+ }
  - { mod: "Born in Chaos、Mutant Monsters", reason: 自然生成會讓前期難度失控, line: 只在需要時當討伐令素材 }
  - { mod: "Ars Nouveau、Botania、Occultism", reason: 第二套魔法會讓 Arcanist 變全能, line: v2.x 或不做 }
  - { mod: "Immersive Aircraft、Tempad、Valkyrien Skies", reason: 交通分級的後段，太早會讓 Ad Astra 失去意義, line: Ch8+ }

budget_note: "現在 102 個 mod、建議 6 GB。每加一個 client 端渲染 mod 都要在 Windows 內顯確認，而那一輪還沒測。v1.1 建議最多加 1–2 個 mod。"
```

## 4. 我的建議順序

```yaml
recommendation:
  next: "v1.0.x 多人測試（rank 1）。不加 mod。"
  then: "v1.1 = Ch6 發佈 + 軍需處商店 + Lightman's Currency（rank 2、3）"
  then_after: "v1.2 = Ch7 月球前哨站，用已裝的 Cataclysm Boss；加 Paragliders，Big Cannons 和 Steam 'n' Rails 視前哨站設計再定"
  mods_to_add_soon: [Lightman's Currency]
  mods_to_add_with_ch7: [Paragliders, "Create Big Cannons（條件式）", "Create: Steam 'n' Rails（條件式）"]
  open_questions_for_yoi:
    - Ch6 要等多人測過才發，還是先發再修？
    - 公會核心要不要在 v1.1 就做 Lv.1–2，還是整個留給 Ch7？
```

## 5. 建築與自訂物品：把品味整理出來

Yoi 已經做過一次：BUILD\_STYLE §12 用 White Castle 量出四個數字，這就是品味整理的正確做法。缺的是把它延伸到物品、把散在各處的選擇收在一起。

```yaml
taste_signals_already_in_repo:
  note: "下面是我從 Yoi 已經挑過的版本推出來的，是推測，要 Yoi 確認"
  buildings:
    source: BUILD_STYLE §12（White Castle 分析）
    traits: [高寬比接近 1、天際線起伏大、細長尖塔、中央最高往外遞減、白色系分層、塑形方塊多]
  items:
    sources: [build_corona_staff.py, build_frost_staff.py, build_thunder_bow.py, build_star_coin.py, build_thunder_guns.py]
    traits:
      - "偏細長：日冕聖裁從 2x2 杖身改成 1x1（選了 C 版）、雷弦改薄"
      - "頂端有亮點：杖頭寶石加高、火焰抬到角上面；拉滿弓時整把亮"
      - "每種材質一條 4 階色階，外框用帶色的深色，不用純黑"
      - "Ch6 都是夜藍／暴風藍底 + 一個元素色（冰青、紫到青的雷）+ 星形點綴"
  shared_theme_guess: "建築和物品是同一種品味：細長、往上長、輪廓分層、焦點在頂端發光"
  contradiction:
    what: "§12 要白色石英、§13 只准石磚安山岩深板岩"
    reading: "不是品味改了，是用途不同：§13 是給所有玩家 Ch1 就能蓋的軍事工事，§12 和白晶城邦是 Yoi 自己的童話風"
    suggestion: "分成兩套風格檔：military_fort（§13）和 white_fairytale（§12、白晶城邦），每個新建築先選一套"

method:
  - step: 1
    name: 選擇紀錄
    how: "每次 A／B／C 挑完，寫一行：選了什麼、放棄什麼、為什麼。現在這些話已經寫在 docstring 裡，只是沒有集中"
    output: docs/design/ART_DIRECTION.md 的一張表
  - step: 2
    name: 參考板
    how: "收 10–15 張喜歡的建築或物品、3–5 張不喜歡的，每張配一個詞（太胖、太亂、剛好、想要這個光）"
    why: "說不出品味的時候，指給別人看比描述容易；理由詞重複出現的就是規則"
  - step: 3
    name: 對立詞評分
    how: "每個新設計在幾組對立詞上打 1–5：細長↔厚重、簡潔↔華麗、發光少↔發光多、對稱↔不對稱、寫實↔奇幻"
    why: "把「感覺不對」變成「這次太厚重 4，平常是 2」"
  - step: 4
    name: 量化（延伸 §12 的做法）
    buildings: [高寬比, 天際線標準差, 塑形方塊佔比, 前三材質佔比]
    items_proposed: [杖身粗細／總高, 方塊數, 色階數, 發光面積佔比, 頂端焦點高度]
    how: "對已經通過的 4 件神裝量一次，得到「Yoi 標準值」，新設計偏離太多就先問"
  - step: 5
    name: 工具
    note: "目前是 Python 產生模型，好處是可重現，壞處是 Yoi 沒辦法直接拖拉調形狀。可以考慮先在 Blockbench 拉形狀、定案後再寫進 script，或讓 script 每次都產生 3 版並排的預覽（現在已經部分這樣做）"

what_claude_can_do_next:
  - "Yoi 給 White Castle、白晶城邦規劃和 4 件神裝的截圖，我幫你跑一次 step 1–4，寫成 ART_DIRECTION 的草稿"
```
