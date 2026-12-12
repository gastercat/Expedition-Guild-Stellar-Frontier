# EG:SF 建築與物品建模喜好準則

> Status: design source — 設計階段的外部意見，尚未核准實作。要確認目前做了什麼，以 `docs/design/INDEX.md` 列出的實作來源為準。

2026-12-11 · 依 Yoi 對 8 題對照題的回答（1C 2B 3B 4B 5A 6B 7B 8A），加上 repo 裡的 `BUILD_STYLE.md` 第 12、13 節、`scripts/art/` 各腳本記錄的選擇，以及白晶城邦的規劃紀錄整理。標 `stated` 的是 Yoi 說過或選過的；標 `inferred` 的是我從作品推出來的，等 Yoi 確認。

這份只講品味規則。聚落藍圖系統本身（主城區與道路的 Create 藍圖、占位地塊、可選的建築藍圖）由另一個任務設計，這份準則寫成可以直接給那個系統套用。

```yaml
taste_guide:
  version: 0.1
  date: 2026-12-11
  scope: [building, settlement_blueprints, kubejs_item_models, item_textures, item_naming]
  precedence:
    - Yoi 在遊戲內看過之後的指示（例如 BUILD_STYLE.md 第 13 節）
    - 這份準則的 stated 規則
    - 這份準則的 inferred 規則
    - BUILD_STYLE.md 第 1 到 12 節的通用規則

  identity:
    one_line: "沉穩、有人住過的聚落，配上會發光的元素裝備"
    building_feel: "方正穩重、腳踏實地的聚落；高度靠地形與台地，不靠尖塔"   # stated: 2B, 聚落感
    item_feel: "深色本體、元素能量在發光，零件豐富但有一個視覺核心"         # stated: 5A, 6B

  building:
    palette:
      rule: "依區域決定主色，沒有全城統一的主色"                          # stated: 1C
      per_role_limit: "同一個角色（基座、骨架、牆、屋頂、點綴）最多 2 到 3 種方塊"  # stated: BUILD_STYLE §1
      zone_families:                                                       # inferred: 需要 Yoi 確認對應
        guild_and_public:   {main: [stone_bricks, andesite], roof: [deepslate_tiles], wood: spruce, accent: lantern}
        main_hall_white:    {main: [quartz_bricks, calcite, smooth_quartz], trim: [polished_diorite], wood: birch}
        old_settlement:     {main: [cobblestone, mossy_cobblestone], wood: [spruce, oak], roof: [spruce_planks]}
        farmstead_windmill: {main: [oak_planks, stripped_oak_log], base: cobblestone, accent: [hay_block, barrel]}
        mining:             {main: [deepslate_bricks, andesite], accent: [chain, iron_bars, lantern]}
        waterfront:         {main: [stone_bricks, mossy_stone_bricks], wood: spruce, accent: [lantern, barrel]}
        create_industry:    {main: [andesite_casing, brass_casing], base: stone_bricks}   # 對應 7B
      transitions: "區域交界用共同的基座材質（石磚或圓石）銜接，不讓兩種主色直接相撞"  # inferred

    skyline:
      rule: "平頂加城垛、方正穩重；不做細長尖塔"                           # stated: 2B
      height_source: "高度層次來自台地與地形抬升，地標建築比周圍高一層即可"    # inferred, 呼應白晶城邦整體抬高 5 到 10 格的方向
      landmarks: "每個區域最多一個地標（鐘樓、風車、主堂、礦井架），讓天際線有節奏但不擁擠"  # inferred

    symmetry:
      rule: "主軸對稱；舊聚落、農莊、水岸這類區域可以不對稱"                # stated: 3B
      symmetric_required: [公會建築, 主堂, 城門, 中央廣場]
      asymmetric_allowed: [舊聚落, 農莊, 礦業, 水岸, 住宅]
      note: "公會建築的對稱包含材質隨機紋理（BUILD_STYLE §13.8）"           # stated

    detail_density:
      rule: "細節集中在入口和視線焦點，其他牆面保持乾淨"                    # stated: 4B
      focal_points: [正門, 路口轉角, 從主路看過去的立面, 主堂視線軸的終點]
      plain_surfaces: "一般牆面只用柱子與橫樑切段，不加重複線腳"            # stated: BUILD_STYLE §13.6

    hard_rules:                                                            # stated: BUILD_STYLE §13
      - "任何地方都不用倒放的樓梯（half=top）"
      - "屋頂不出現樓梯疊樓梯；坡度用整塊方塊一層、樓梯一層交替的 2:1"
      - "城門與大門是 3×3 開口，不放門"
      - "塔樓出入口不能被胸牆、欄杆擋住；一樓能從主要空地直接走進去"
      - "藍圖把建築內部寫成空氣，但不要整個範圍都寫空氣（Create 藍圖預設上限 256 KB）"

    settlement:                                                            # stated: 聚落感；系統細節由另一個任務設計
      feel: "像一群人逐步住下來的地方，而不是一次蓋好的要塞"
      blueprint_style_rules:
        - "主城區與道路藍圖本身就要好看：路面、路燈、路口小廣場先做到位，空地塊也不該像荒地"   # inferred
        - "占位地塊用低矮的標記（地基輪廓、圍籬、告示牌）表示建議用途，不放半成品建築"      # inferred
        - "每個可選建築藍圖都要符合所在區域的 zone_families，讓玩家用或不用都不會破壞整體"  # inferred
        - "建築正面朝向道路，入口前有台階或小平台"                                        # stated: BUILD_STYLE §4
        - "玩家自己蓋的建築不受限制；準則只約束我們提供的藍圖"                             # stated: 玩家用不用由他們決定

  items:
    palette:
      rule: "深色本體配發光的元素色"                                         # stated: 5A
      bases: [dark_steel, storm_navy]
      elements:                                                            # stated: 各腳本記錄的選擇
        fire:      "熔岩裂紋加金色接縫"
        ice:       "淺冰藍螺旋、冰晶"
        lightning: "紫到青的雷光，龍鱗邊緣帶青色"
      brightness: "高對比、有光澤；在遊戲內看起來太霧就提亮"                  # stated: 淬火版 v2
      exception: "淬火版這類彩蛋可以整件亮色，但正規裝備不這樣做"             # inferred from 5A

    silhouette:
      rule: "零件多、輪廓豐富"                                               # stated: 6B
      but: "仍要有一個視覺核心（寶石、龍心、水晶），其他零件圍繞它"           # inferred: 霜淵聖諭、日冕聖裁的共同結構
      motifs: [龍鱗, 龍爪, 尖冠, 螺旋纏繞, 階梯狀的角, 環, 碎晶]             # stated: 各腳本
      proportion: "杖身細（1×1），核心放在上方約三分之二處以上"              # stated: 日冕聖裁 variant C
      model_limits: "元素旋轉只用 22.5 度的倍數；手持姿勢沿用同類物品的 display"  # stated: 腳本規則

    tech_items:
      rule: "星際與科技物品走工業風：黃銅、管線、螺絲，接近 Create"            # stated: 7B
      bridge: "元素色只用在能量部位（核心、導管裡的光），外殼是金屬"           # inferred: 讓 5A 和 7B 能共存

    identity_marks:
      emblem: "不放公會徽章"                                                 # stated: 8A, 日冕軍令
      recognized_by: [名稱, 配色, 稀有度顏色]
      rarity_color: "外框或邊緣顏色與名稱的稀有度顏色一致（星輝幣的做法）"    # stated

    animation:
      rule: "只讓核心（寶石、火焰、冰晶）動，4 格動畫；本體靜止"              # stated: 兩支法杖

    naming:
      pattern: "<系列名四字> · <兩字稱號>"                                   # stated: 現有命名
      examples: ["日冕聖裁 · 焚天", "霜淵聖諭 · 凜冬", "蒼雷天威 · 雷弦", "日冕軍令 · 貫日"]
      series_words: [聖裁, 聖諭, 軍令, 天威]

  dont:
    building:
      - 倒放樓梯、樓梯疊樓梯
      - 細長尖塔當天際線主角
      - 每扇窗都加窗簷、百葉，整面牆滿是線腳
      - 在同一區域混入另一區域的主色
      - 公會建築做成不對稱
      - 占位地塊放半成品建築
    items:
      - 整件亮色的正規裝備
      - 霧面、低對比的貼圖
      - 沒有視覺核心、零件平均分散的輪廓
      - 公會徽章
      - 科技物品用寶石、聖物外殼包起來
      - 整件都在動的動畫

  checklist:
    building:
      - 這棟建築屬於哪個區域？主色用的是那個區域的材質嗎？
      - 每個角色的方塊有沒有超過 3 種？
      - 有沒有任何倒放樓梯或樓梯疊樓梯？屋頂是 2:1 嗎？
      - 天際線是平頂或城垛嗎？地標是不是這區唯一的一個？
      - 公會建築有對稱嗎？住宅或農莊是否刻意保留一點不對稱？
      - 細節是不是集中在入口和從主路看得到的那一面？
      - 入口前有台階或平台，3×3 大門沒有被擋住嗎？
      - 藍圖內部是空氣、檔案在 256 KB 以下嗎？
    item:
      - 本體是深色（暗鋼或風暴海軍藍）嗎？
      - 元素色只出現在發光部位嗎？
      - 有沒有一個一眼看得到的核心？其他零件有沒有圍繞它？
      - 在遊戲內看起來夠亮、有光澤嗎？
      - 如果是科技物品，外殼是金屬工業風嗎？
      - 沒有徽章，靠名稱、配色、稀有度顏色就認得出來嗎？
      - 只有核心在動嗎？
      - 名稱符合「系列名 · 兩字稱號」嗎？

  open_questions:
    - "zone_families 對應白晶城邦 A 到 I 區是否正確（例如 E 中央廣場算公會灰石，還是主堂白色）"
    - "神聖或星界元素（例如神聖打擊、星界星輝幣的紫色）要不要在 elements 裡定義自己的發光色"
    - "科技物品要不要也有元素版本，還是只有單一工業色"
```
