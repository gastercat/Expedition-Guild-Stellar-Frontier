# EG:SF 聚落藍圖規劃（設計階段）

> Status: design source — 設計階段的外部意見，尚未核准實作。要確認目前做了什麼，以 `docs/design/INDEX.md` 列出的實作來源為準。

Dec 11, 2026 · Yoi

主城改成「一群人逐步住下來的聚落」：我們發一套主城骨架藍圖（廣場與道路）、在地塊上放低矮的用途標記，再備一組可選的建築藍圖，玩家用不用自己決定。這是設計階段的外部意見，沒有改 repo；品味規則跟著〈EG:SF 建築與物品建模喜好準則〉走，其中的分區配色仍是提案。

## 1. Create 6.0.8 藍圖的實際限制

下面每一條都對過 Create 在 `mc1.20.1-6.0.8` tag 的原始碼（[CSchematics.java](https://github.com/Creators-of-Create/Create/blob/mc1.20.1-6.0.8/src/main/java/com/simibubi/create/infrastructure/config/CSchematics.java) 等，見每條的 `source`）。標 `inferred` 的是從程式碼推的，還要遊戲內確認。

```yaml
create_6_0_8_facts:
  file_format:
    what: "gzip 的原版 structure NBT（.nbt）；DataVersion 3465 = 1.20.1"
    note: "build_hq.py 已經這樣寫，eg_guild_hq.nbt 就是例子"
  where_files_live:
    client_list: "遊戲目錄/schematics/ 底下的 .nbt，只列第一層，不看子資料夾，依檔名排序"
    server_store: "上傳後存到 schematics/uploaded/<玩家名稱>/<檔名>"
    source: [client/ClientSchematicLoader.java refresh(), ServerSchematicLoader.java handleNewUpload(), foundation/utility/CreatePaths.java]
  schematic_item:
    nbt: { Owner: 玩家名稱, File: 檔名, Deployed, Anchor, Rotation, Mirror }
    server_reads: "schematics/uploaded/<Owner>/<File>"
    client_reads: "schematics/<File>（給全息投影用）"
    implication: "可以預先做好一張 Owner 固定的藍圖物品當任務獎勵，只要伺服器端有那個檔案，玩家就不用自己上傳（見第 2 節，要實測）"
    source: SchematicItem.java create() / loadSchematic()
  limits:
    maxTotalSchematicSize: "256 KB，比的是檔案大小（gzip 後），不是體積"
    maxSchematics: "每個玩家 10 個上傳檔；第 11 個上傳時，最舊的那個會被刪掉"
    maxSchematicPacketSize: 1024 B
    schematicIdleTimeout: 600 tick
    anchor_distance: "藍圖錨點要在加農炮 256 格內（MAX_ANCHOR_DISTANCE）"
    target_not_loaded: "目標方塊所在的 chunk 沒載入時，加農炮暫停，不會出錯"
    source: [CSchematics.java, cannon/SchematicannonBlockEntity.java]
  cannon:
    delay: "預設每 10 tick 一發；EG:SF 的 defaultconfigs 改成 2（只對新世界生效）"
    gunpowder: "每個火藥 400 發"
    materials: "從加農炮相鄰的容器拿；泥土小徑、耕地要消耗泥土"
    creative_crate: "旁邊放創造模式板條箱就不吃材料也不吃火藥"
    replace_modes: [不取代實心方塊, 實心換實心, 任何都取代, 取代並清成空氣]
    block_entities: "箱子、告示牌等只保留安全的 NBT（會濾掉點擊執行指令這類資料）"
    source: [SchematicannonBlockEntity.java, requirement/ItemRequirement.java, foundation/utility/BlockHelper.java]
  creative_print: "創造模式的 Print 工具可以直接放下整份藍圖；預設不會把空氣寫進世界（creativePrintIncludesAir=false）"
  placement_and_claims:
    code: "加農炮放方塊走 BlockHelper.placeSchematicBlock，直接 setBlock，沒看到玩家放置事件"
    inferred: "FTB Chunks 的圈地大概擋不住別人的加農炮；要在多人測試時確認"
```

## 2. 藍圖怎麼發、怎麼放

建議沿用 Ch1 總部藍圖已經跑通的流程（藍圖桌 → 藍圖加農炮），再加一條「公會直接發藍圖」的捷徑，避開每人 10 個上傳檔的上限。

```yaml
distribution:
  ship_location:
    pack: "schematics/ 根目錄（跟 eg_guild_hq.nbt 一樣，進 .mrpack，index.toml 會列出來）"
    naming: "全部用 eg_town_ 前綴、平放在第一層：藍圖桌只看第一層，而且依檔名排序，前綴能讓它們排在一起"
    examples: [eg_town_core.nbt, eg_town_road_main_16.nbt, eg_town_plot_markers_a.nbt, eg_town_b_forge.nbt]

  route_a_table_upload:
    status: 現行做法（總部藍圖）
    flow: "空白藍圖放進藍圖桌 → 選檔名上傳 → 拿到藍圖 → 對地面右鍵定位 → 放進加農炮"
    pro: 不用改任何東西
    con: "每個玩家最多 10 個上傳檔，超過會刪掉最舊的；之前寫好的藍圖物品指向被刪的檔就會壞掉"

  route_b_guild_issued:
    status: 建議，要先實測
    flow: "任務獎勵直接給一張寫好 Owner 與 File 的藍圖物品，玩家拿到就能定位、放進加農炮"
    needs:
      - "伺服器端放一份 schematics/uploaded/EGSF/<檔名>（server-pack 與單人世界都要有，單人的遊戲目錄就是 instance 目錄）"
      - "client 端照舊有 schematics/<檔名>，全息投影才看得到"
      - "Owner 用一個不會跟真人撞名的固定字串（例如 EGSF）"
    pro: "不佔玩家的 10 個上傳額度、少一個步驟、任務可以控制誰拿到哪張"
    verify_first:
      - "FTB Quests 的物品獎勵能不能帶這組 NBT（總部任務目前只發空白藍圖）"
      - "單人與 dedicated server 都讀得到 uploaded/EGSF/"
      - "server-pack skill 要多複製這個資料夾"

  config_change_if_route_a_only:
    key: "defaultconfigs/create-server.toml 的 maxSchematics"
    suggestion: "10 → 30，只對新世界生效（跟 schematicannonDelay 一樣）"

  size_budget:
    hard_limit: 256 KB
    target: "每個檔 ≤ 200 KB，留 20% 給之後改版"
    reference: "總部 63×48×64、約 15,800 塊、55 KB，約 3.5 B／方塊（inferred，空氣寫得少時）"
    rule: "只在建築內部與路面上方寫空氣，不要整片寫空氣（BUILD_STYLE §13 的教訓：整片空氣曾到 529 KB）"
    check: "產生器像 build_hq.py 一樣自己檢查檔案大小"

  material_cost:
    survival: 照付材料與火藥，跟總部一樣
    reasons: ["聚落是「逐步住下來」，蓋路本身就是進度感", "不需要新的系統"]
    help:
      - "沿用 Ch1「建材訂單」（圓石換石磚），再加一張「路面訂單」（圓石換石磚半磚或磨製安山岩）"
      - "骨架盡量用圓石、石磚、安山岩、雲杉、燈籠，這些前期就拿得到"
      - "泥土小徑要吃泥土，路肩用泥土小徑很便宜"
    creative_crate: 不發給玩家；只給測試與管理員用
    time_estimate: "delay 2 = 每秒 10 塊；2 萬塊的骨架約 33 分鐘、50 個火藥"
```

## 3. 主城骨架：網格、道路、廣場

骨架拆成一張「核心」藍圖加一組可以接出去的道路零件。核心只放廣場與街道，所有格線對齊 chunk，讓 FTB Chunks 的圈地剛好等於地塊。外圍區域（農莊、礦業、水岸）看地形決定，所以用零件自己接，不寫死在核心裡。

```yaml
skeleton:
  grid:
    unit: "1 chunk = 16×16"
    why: "地塊就是整數個 chunk，圈地、強制載入、跟朋友分地都直接對得上"
    street_rule: "街道中心線落在 chunk 邊界上，路的兩半分屬兩邊的 chunk"
    orientation: "主軸南北向；入口在南、公會廳在北（跟總部藍圖一樣城門朝 +z）"

  core_schematic:
    file: eg_town_core.nbt
    footprint: "6×6 chunks = 96×96"
    height: "地基 3 格 + 路面 1 格 + 上方清空 4 格（只清在路面正上方）"
    estimate: "約 3 萬筆方塊（含路面上方的空氣），約 100 KB（inferred，用總部的比例推）"
    site_requirement: "一塊高低差 ≤ 3 格的平地；高低差更大就先用台地零件"
    layout_sketch: |
      chunk 欄 →   0    1    2    3    4    5
      列 0       [邊][住][公會廳 ][公][邊]
      列 1       [住][住][公會廳 ][部][部]
      列 2       [部][住][ 廣  場 ][部][部]
      列 3       [部][部][ 廣  場 ][住][住]
      列 4       [倉][部][  主街  ][住][住]
      列 5       [邊][邊][  入口  ][邊][邊]
      （公＝公共設施、部＝部門地塊、住＝住宅、倉＝倉儲、邊＝邊緣景觀或接外圍道路）
    note: "上面是示意，比例與位置等 Yoi 看過再調"

  streets:
    main:
      width: 7
      section: "路肩 1（石磚半磚收邊）＋ 路面 5（石磚 90%、安山岩 10%，跟總部中庭一樣）＋ 路肩 1"
      runs: "入口 → 廣場 → 公會廳，正中軸、左右對稱"
    side:
      width: 5
      section: "路面 3（磨製安山岩或圓石）＋ 兩側各 1 格泥土小徑"
      runs: "繞核心一圈，在四個角接出去"
    lane:
      width: 3
      section: "泥土小徑或礫石"
      runs: "住宅與舊聚落區內部；可以彎、可以不對稱（3B）"
    lighting: "雲杉柱＋燈籠，主街每 8 格一盞；路口與廣場四角做成比較講究的燈柱（4B：細節集中在路口）"

  plaza:
    size: "31×31（奇數，正中央有一格）"
    floor: "石磚 90%、安山岩 10%"
    center: "公會布告亭：實體的合約板位置，放 Waystone 與任務說明"
    edges: "四角燈柱、矮牆座椅；北側台階上到公會廳"
    symmetric: true   # 3B：廣場、公會廳、主街要對稱

  road_kit:          # 接出核心用的零件，全部 16 格長、對齊 chunk
    - { file: eg_town_road_main_16.nbt,  what: 主街直線一段 }
    - { file: eg_town_road_side_16.nbt,  what: 支路直線一段 }
    - { file: eg_town_road_side_turn.nbt, what: 支路轉角 }
    - { file: eg_town_road_side_t.nbt,   what: 支路 T 字路口（附講究的燈柱） }
    - { file: eg_town_road_side_x.nbt,   what: 支路十字路口 }
    - { file: eg_town_lane_16.nbt,       what: 小徑一段（泥土小徑，便宜） }
    - { file: eg_town_terrace_step.nbt,  what: "台地擋土牆＋上坡階梯，一段升 4 格" }
    - { file: eg_town_bridge_16.nbt,     what: "跨水一段（給 G 橋頭水岸）" }
    rotation: "轉角與 T 字靠 Create 的旋轉、鏡像工具，不另做方向版"

  terrain_strategy:
    flat_site: "核心藍圖直接放，加農炮用「實心換實心」"
    sloped_site: "先放台地零件做出幾層平台，再把核心或零件放在平台上（呼應白晶城邦的台地規劃）"
    water: "水岸用橋與碼頭零件，不把整片水填掉"
```

## 4. 占位地塊與遊戲內標記

地塊用「看得懂的方塊」標示用途，不靠告示牌文字：告示牌經過藍圖加農炮後文字會不會留下來還沒確認，而且不識字也看得懂比較符合聚落感。區域配色沿用品味準則的 zone\_families，那一段 Yoi 還沒確認，所以下表的 zone 欄是提案。

```yaml
plot_markers:
  principle: "低矮、可以直接拆掉；不放半成品建築（品味準則 settlement 規則）"
  parts:
    outline: "地塊外框一圈，地面同高，用該區的基座材質（例如公會區石磚、舊聚落圓石）"
    corner_posts: "四角各一根 2 格高雲杉柵欄＋燈籠，晚上看得出地塊範圍"
    icon_block: "正面中央放一個代表用途的功能方塊（下表 icon），玩家走過去就知道這裡建議蓋什麼"
    sign: "可選；文字能不能經過加農炮保留要先測，測不過就只留 icon"
  removal: "玩家蓋自己的建築前把標記敲掉即可；藍圖不會再補回來，除非重跑核心藍圖"
  where_listed: "任務書「公會聚落」章節第一則列出所有地塊與 icon 對照"
  id_check: "icon 的方塊 ID 實作前用 scripts/find_in_jars.py 對一次 jar（Iron's Spells 的抄寫台 ID 這裡是憑記憶寫的）"

plots:
  # ── 核心內（eg_town_core 會一起放出標記）──
  - { id: P01, name: 公會廳, size: 2x2, zone: guild_and_public, icon: lectern, symmetric: true,
      use: "公會本部大廳；合約板、遺物鑑定所櫃檯可以放這裡", ref: "白晶 E 北端的主堂視線終點" }
  - { id: P02, name: 中央廣場, size: 2x2, zone: guild_and_public, icon: "（廣場本身）", symmetric: true,
      use: "布告亭、Waystone、集合點", ref: "白晶 E" }
  - { id: P03, name: 工程部工坊, size: 1x2, zone: create_industry, icon: create:mechanical_press,
      use: "Create 機器、藍圖桌與加農炮的常駐位置；Ch2 後勤部補給線的家" }
  - { id: P04, name: 鍛造部, size: 1x1, zone: guild_and_public, icon: anvil,
      use: "武器進化、Ch6 龍爐（龍爐那一段可以換成 create_industry 外觀）" }
  - { id: P05, name: 奧術院, size: 1x1, zone: main_hall_white, icon: irons_spellbooks:inscription_table,
      use: "法術抄寫台、墨水補給", note: "白色主堂系只放這一棟，當廣場旁的亮點（1C 依區域配色）" }
  - { id: P06, name: 軍械部與靶場, size: 1x2, zone: guild_and_public, icon: target,
      use: "彈藥組裝台、槍匠台、長條靶道" }
  - { id: P07, name: 炊事部（食堂）, size: 1x1, zone: old_settlement, icon: farmersdelight:cooking_pot,
      use: "烹飪鍋、補給官箱子" }
  - { id: P08, name: 公共倉庫, size: 1x1, zone: guild_and_public, icon: barrel,
      use: "Ch1 公共箱子的升級版", ref: "白晶 A 倉儲" }
  - { id: P09, name: 軍需處, size: 1x1, zone: guild_and_public, icon: "（v1.1 商店方塊）",
      use: "v1.1 星輝幣商店；先空著當預留" }
  - { id: P10-P17, name: 住宅地, size: 1x1, zone: "自由（建議 old_settlement 或 guild_and_public）", icon: red_bed,
      use: "每人一塊；可以合併兩塊", symmetric: false, ref: "白晶 B" }
  # ── 核心外（用道路零件接過去，位置看地形）──
  - { id: D1, name: 舊聚落, size: "3x3 起", zone: old_settlement, icon: campfire, symmetric: false,
      use: "第一晚的小屋、還沒搬進核心的人先住這；彎曲小徑", ref: "白晶 C" }
  - { id: D2, name: 麥田與風車農莊, size: "4x4 起", zone: farmstead_windmill, icon: composter, symmetric: false,
      use: "炊事部的原料；Create 風車軸承的風車當地標", ref: "白晶 D、I" }
  - { id: D3, name: 礦場入口, size: 2x2, zone: mining, icon: create:crushing_wheel, symmetric: false,
      use: "礦井架當地標；Create 粉碎、洗礦", ref: "白晶 H" }
  - { id: D4, name: 橋頭水岸, size: 2x3, zone: waterfront, icon: "create:water_wheel", symmetric: false,
      use: "碼頭、水車、漁業", ref: "白晶 G" }
  - { id: D5, name: 討伐令演習場, size: "3x3，空地", zone: "無建築", icon: "（場地中央一塊石磚圓台）",
      use: "開公會討伐令的固定地點，離住宅至少 2 chunk，怪物生出來不會踩進城裡", note: "討伐令改成 Gateways 之後，守城不在家裡打，這塊地才能讓城本身放鬆成聚落" }
  - { id: D6, name: 星界發射場（預留）, size: "3x3", zone: create_industry, icon: "（Ch7 前只有外框）",
      use: "Ch7 火箭與前哨站；Ch1「座標歸檔」已經提醒玩家先想位置", ref: "白晶 F 保留區" }
```

## 5. 可選建築藍圖

建議 v1.1 先做 5 張（標 mvp），其餘跟著章節或玩家回饋補。每張都剛好塞進第 4 節的一個地塊，用或不用都不會讓聚落看起來缺一角，因為空地塊本身有標記。

```yaml
building_schematics:
  shared_rules:
    - "BUILD_STYLE §13 全部照守：不用倒放樓梯、屋頂 2:1、不疊樓梯"
    - "天際線平頂或城垛（2B）；每區最多一個地標（鐘樓、風車、礦井架）"
    - "細節只做在正門與面向主路的那一面（4B）；其他牆用柱子與橫樑切段"
    - "公會建築以中軸對稱，含材質隨機紋理；住宅、農莊、礦業、水岸可以不對稱（3B）"
    - "正面朝路、入口前有台階或平台（BUILD_STYLE §4）；公會建築大門 3×3 開口"
    - "內部寫成空氣、外面不寫；檔案 ≤ 200 KB；產生器自己檢查"
    - "箱子、桶子是空的，不在藍圖裡放任何物資"
    - "方塊只用原版與 Create；其他 mod 的方塊只當地塊 icon，不進建築藍圖（見第 7 節版本風險）"

  list:
    - { file: eg_town_b_guildhall.nbt, plot: P01, size: "約 30×30", zone: guild_and_public, priority: mvp,
        what: "聚落版公會廳：保留總部主堡的比例與平頂塔，拿掉城牆，正面朝廣場" }
    - { file: eg_guild_hq.nbt, plot: "另選 4x4 地", zone: guild_and_public, priority: 已存在,
        what: "原本的城堡總部留著當「要塞版」選項，不刪" }
    - { file: eg_town_b_workshop.nbt, plot: P03, size: "14×30", zone: create_industry, priority: mvp,
        what: "工程部工坊：挑高一樓、外露的傳動軸與齒輪，屋頂留天窗給風車或水車軸" }
    - { file: eg_town_b_forge.nbt, plot: P04, size: "14×14", zone: guild_and_public, priority: mvp,
        what: "鍛造部：開放式爐間，正面兩座鐵砧位" }
    - { file: eg_town_b_house_small.nbt, plot: P10-P17, size: "9×11", zone: old_settlement, priority: mvp,
        what: "一層半小屋，不對稱煙囪" }
    - { file: eg_town_b_house_tall.nbt, plot: P10-P17, size: "11×13", zone: guild_and_public, priority: mvp,
        what: "兩層石造住宅，面向主路那面有窗台與燈籠" }
    - { file: eg_town_b_arcanum.nbt, plot: P05, size: "13×13", zone: main_hall_white, priority: later,
        what: "奧術院：全城唯一的白色建築，平頂加城垛，不做尖塔" }
    - { file: eg_town_b_armory.nbt, plot: P06, size: "14×30", zone: guild_and_public, priority: later,
        what: "軍械部：前段工作間、後段 25 格靶道" }
    - { file: eg_town_b_kitchen.nbt, plot: P07, size: "13×13", zone: old_settlement, priority: later,
        what: "炊事部食堂：長桌、外面一個露天灶" }
    - { file: eg_town_b_storehouse.nbt, plot: P08, size: "13×13", zone: guild_and_public, priority: later,
        what: "公共倉庫：兩層，預留 Create 輸送帶入口" }
    - { file: eg_town_b_quartermaster.nbt, plot: P09, size: "13×13", zone: guild_and_public, priority: v1.1_with_shop,
        what: "軍需處：櫃檯朝廣場，跟星輝幣商店一起出" }
    - { file: eg_town_b_windmill.nbt, plot: D2, size: "約 15×15，風車葉另計", zone: farmstead_windmill, priority: later,
        what: "磨坊＋Create 風車軸承；葉片放好後玩家自己右鍵組裝" }
    - { file: eg_town_b_headframe.nbt, plot: D3, size: "11×11", zone: mining, priority: later,
        what: "礦井架與井口，接玩家自己挖的礦道" }
    - { file: eg_town_b_dock.nbt, plot: D4, size: "16×24", zone: waterfront, priority: later,
        what: "木棧碼頭與水車房" }
    - { file: eg_town_b_warrant_ground.nbt, plot: D5, size: "31×31 平台", zone: guild_and_public, priority: later,
        what: "討伐令演習場：低矮石台與四角燈柱，沒有牆" }
    - { file: eg_town_b_launchpad.nbt, plot: D6, size: "約 40×40", zone: create_industry, priority: ch7,
        what: "發射台，等 Ch7 的火箭設計定了再做" }
```

## 6. 跟任務與進度的連結

聚落放在「公會設施」群組的一個支線章節，不擋主線：Yoi 說玩家用不用藍圖由他們決定，所以任務只看「有沒有蓋」，不看「是不是用我們的藍圖蓋」。

```yaml
progression:
  placement_in_book:
    group: 公會設施（跟遺物鑑定所、合約板同一群）
    chapter: 公會聚落
    unlock: "Ch1「本部驗收：E 級」之後"
    gates_mainline: false

  ch1_change:
    current: "「工程部：總部藍圖」只指向 eg_guild_hq（要塞）"
    proposed: "同一則任務改成兩條路：聚落（eg_town_core + 公會廳）或要塞（eg_guild_hq）；藍圖桌、加農炮、建材訂單照舊共用"
    existing_worlds: "已經蓋了要塞的 v1.0 世界，可以在要塞外面接聚落核心或道路零件，不用拆"

  quests:
    - id: S1
      title: 聚落規劃圖
      type: checkmark
      text: "列出所有地塊、icon 對照、建議用途；說明藍圖可用可不用"
      reward: "route_b 的話發 eg_town_core 藍圖物品；route_a 的話發 2 張空白藍圖"
    - id: S2
      title: 鋪好聚落骨架
      type: checkmark
      reward: "道路零件藍圖一組（route_b）"
    - id: S3
      title: 建材訂單：路面
      type: item, repeatable
      text: "圓石換石磚半磚或磨製安山岩，跟現有建材訂單同一個模式"
    - id: S4..Sn
      title: "<部門>落成（工程部、鍛造部、奧術院、軍械部、炊事部、倉庫）"
      type: checkmark
      rule: "在對應地塊上蓋好任何一棟建築就能打勾；不檢查是不是藍圖"
      reward: "小額經驗，或該部門合約板多一張訂單；不發星輝幣或其他貨幣，避免蓋房子變成刷錢點"

  department_tie_in:
    rule: "部門的建築藍圖在那個部門第一次出場的章節發，當作附贈"
    examples:
      - "Ch1 工程部報到 → 工坊藍圖"
      - "Ch2 四個部門 → 鍛造部、奧術院、炊事部、軍械部藍圖"
      - "v1.1 軍需處商店 → 軍需處藍圖"
      - "Ch4 討伐令 → 演習場藍圖"
      - "Ch7 → 發射場藍圖"

  version_line:
    v1.1_mvp: [eg_town_core, "道路零件 4 個（主街、支路、轉角、T 字）", 地塊標記, "5 張 mvp 建築", S1–S3]
    v1.2: [舊聚落與農莊、礦場、水岸、演習場, 其餘部門建築, 台地與橋樑零件]
    ch7: [發射場]
    reason: "方向評估把 v1.0.x 留給多人測試；聚落是內容，排在 v1.1 跟軍需處商店一起發最自然"
```

## 7. 風險

最大的兩個風險都在多人：藍圖加農炮大概擋不住圈地，而且每人 10 個上傳檔的上限會讓舊藍圖失效。兩個都要在 v1.0.x 的多人測試順便確認。

```yaml
risks:
  performance:
    - id: R1
      what: "5 倍速加農炮同時開好幾門：飛行中的方塊實體、方塊更新與光照重算疊在一起"
      level: medium
      mitigation: "任務文字建議一次開一門；核心藍圖控制在約 2 萬個實心方塊"
    - id: R2
      what: "大藍圖的全息投影是 client 端繪製，96×96 的投影在內顯上可能掉幀"
      level: medium
      mitigation: "核心不超過 6×6 chunks；Windows 內顯那一輪一起看"
    - id: R3
      what: "加農炮在目標 chunk 沒載入時會暫停；朋友離線後施工停住"
      level: low
      mitigation: "任務說明寫清楚；需要時用 FTB Chunks 的強制載入（每人 25 格）"
  multiplayer:
    - id: R4
      what: "加農炮放方塊直接 setBlock，沒看到放置事件，大概擋不住別人圈的地（inferred）"
      level: high
      mitigation: "多人測試時實測；如果真的擋不住，任務文字提醒放錨點前先看投影、replace 模式預設用「不取代實心方塊」"
    - id: R5
      what: "每人 10 個上傳檔，超過會刪最舊的，舊藍圖物品會失效"
      level: high
      mitigation: "route_b（公會直接發藍圖物品），或把 maxSchematics 調到 30"
    - id: R6
      what: "上傳檔用玩家名稱分資料夾；改名後舊藍圖物品讀不到檔"
      level: low
      mitigation: "route_b 用固定的 EGSF Owner 就沒有這個問題"
    - id: R7
      what: "誰可以用哪塊地沒有系統管"
      level: low
      mitigation: "地塊對齊 chunk，FTB Chunks 圈地就是登記；不另做地契系統"
  version_upgrade:
    - id: R8
      what: "藍圖裡的 mod 方塊 ID 改名或移除，舊藍圖會變成空氣"
      level: medium
      mitigation: "建築藍圖只用原版與 Create；icon 方塊是唯一例外，而且只放在核心"
    - id: R9
      what: "Create 升級時藍圖設定（上限、延遲）預設值改變"
      level: low
      mitigation: "defaultconfigs 只寫 pack 改過的鍵，升級時重看 CSchematics"
    - id: R10
      what: "defaultconfigs 只對新世界生效，舊世界的加農炮速度與上傳上限不會跟著變"
      level: low
      mitigation: "server-pack skill 已經記了這件事；更新說明再寫一次"
  design:
    - id: R11
      what: "核心藍圖在山坡上放會懸空或切進山裡"
      level: medium
      mitigation: "任務要求先整平高低差 ≤ 3 格的地，或先放台地零件"
    - id: R12
      what: "zone_families 還沒確認，先做的建築可能要改色"
      level: medium
      mitigation: "產生器把調色盤寫成參數，改色只換表"
```

## 8. 待 Yoi 決定的事

每題有我的建議，但決定是你的。前三題會改變後面的設計，可以先回答這三題。

```yaml
open_decisions:
  - id: Q1
    question: "Ch1 要塞跟聚落怎麼共存？"
    options: { A: "兩條路並列，玩家選", B: "聚落取代要塞，要塞藍圖留在資料夾但不再提" }
    suggest: A
    why: "要塞已經做好、有人蓋過；並列不會讓 v1.0 的世界變成「舊版」"
  - id: Q2
    question: "藍圖怎麼發？"
    options: { A: "照舊藍圖桌上傳，maxSchematics 調到 30", B: "公會直接發藍圖物品（Owner 固定 EGSF）" }
    suggest: B
    why: "不吃上傳額度、不怕改名；但要先實測 FTB Quests 能不能發帶 NBT 的藍圖，測不過就退回 A"
  - id: Q3
    question: "核心藍圖要多大？"
    options: { A: "6×6 chunks（96×96）", B: "4×4 chunks（64×64），其餘全靠零件" }
    suggest: A
    why: "6×6 剛好放得下公會廳、廣場與一圈部門；4×4 比較好放在不平的地上，但一開始就看不出聚落的樣子"
  - id: Q4
    question: "藍圖要不要收材料？"
    options: { A: "照付材料與火藥，加一張路面訂單", B: "骨架免費、建築收材料" }
    suggest: A
    why: "跟總部一致；蓋路的過程就是「住下來」的進度感"
  - id: Q5
    question: "區域配色（品味準則的 zone_families）可以照提案用嗎？"
    detail: "特別是奧術院當全城唯一的白色建築、工坊走 Create 工業風這兩個選擇"
    suggest: "先照提案，產生器把調色盤寫成參數，之後可以換"
  - id: Q6
    question: "地塊標記要不要告示牌文字？"
    options: { A: "只用 icon 方塊與外框", B: "icon 加告示牌（文字要先測過加農炮會不會留下）" }
    suggest: A
  - id: Q7
    question: "發在哪個版本線？"
    options: { A: "v1.1 跟軍需處商店一起", B: "v1.0.x 就先放核心" }
    suggest: A
    why: "v1.0.x 是多人測試與修正；不過 R4、R5 可以在那輪順便測"

next_if_approved:
  - "在多人測試清單加兩項：加農炮擋不擋得住圈地、FTB Quests 發帶 NBT 的藍圖物品"
  - "用 build_hq.py 的做法寫 eg_town 產生器（調色盤當參數、自動檢查 §13 規則與檔案大小）"
  - "先產出核心的預覽圖給 Yoi 看，再做建築"
```

## 來源

- Create 6.0.8 原始碼：[CSchematics.java](https://github.com/Creators-of-Create/Create/blob/mc1.20.1-6.0.8/src/main/java/com/simibubi/create/infrastructure/config/CSchematics.java)、[SchematicItem.java](https://github.com/Creators-of-Create/Create/blob/mc1.20.1-6.0.8/src/main/java/com/simibubi/create/content/schematics/SchematicItem.java)、[ServerSchematicLoader.java](https://github.com/Creators-of-Create/Create/blob/mc1.20.1-6.0.8/src/main/java/com/simibubi/create/content/schematics/ServerSchematicLoader.java)、[SchematicannonBlockEntity.java](https://github.com/Creators-of-Create/Create/blob/mc1.20.1-6.0.8/src/main/java/com/simibubi/create/content/schematics/cannon/SchematicannonBlockEntity.java)、[BlockHelper.java](https://github.com/Creators-of-Create/Create/blob/mc1.20.1-6.0.8/src/main/java/com/simibubi/create/foundation/utility/BlockHelper.java)
- EG:SF repo `main` `fa752f9`：`defaultconfigs/create-server.toml`、`config/ftbquests/quests/chapters/1.snbt`、`docs/design/BUILD_STYLE.md`、`docs/design/04_EGSF_System_Integration.md` §13.9、`CHANGELOG.md`、`PROGRESS.md`
- [EG:SF 建築與物品建模喜好準則](12_EGSF_Build_And_Item_Model_Taste_Guide.md)、[EG:SF 1.0 之後的方向與候選 mod 評估](11_EGSF_Post_1_0_Direction_Mod_Review.md)
