Expedition Guild: Stellar Frontier — 開服說明
=============================================

第一次開服前
------------
1. 讀過 https://aka.ms/MinecraftEULA ，把 eula.txt 改成 eula=true。
2. 依需要調整 server.properties（預設 8 人、正版驗證、允許飛行）。
3. 用 run.sh（macOS／Linux）或 run.bat（Windows）啟動。需要 Java 17。

EGSF-COMMIT.txt 記錄這個 server 是從哪一個 commit 打包的，回報問題時請附上。


沿用舊世界時
------------
defaultconfigs/ 裡的設定只在新建世界時複製進 world/serverconfig/。舊世界要手動改
world/serverconfig/ 裡的同名檔案（server 關著時改，改完再開）：

world/serverconfig/create-server.toml
  [schematics.schematicannon]
    schematicannonDelay = 2           藍圖加農炮 5 倍速（Create 預設 10）。
  [fluids]
    hosePulleyBlockThreshold = 511    軟管滑輪找到 511 格液體就當作無限（Create 預設 10000）。


經濟設定（星輝幣）
------------------
EGSF 的貨幣是星輝幣（egsf:star_coin），1 星輝幣 : 10 = 1 白金 : 10 = 1 星界。
預設的設計是「錢只從公會合約板發出來」，玩家之間的商店與拍賣只是把錢換手，
拍賣的手續費會把錢燒掉。所有會憑空生錢的管道都關掉了，避免通貨膨脹。

想要不同的規則，可以改下面的設定。改完重開 server，或在遊戲裡用 /lcconfig reload。
Lightman's Currency 載入時會重寫自己的 config 檔，所以建議範圍寫在這裡，不寫在 config 裡。

config/lightmanscurrency-server.txt
  [auction_house]
    auctionFeeRate=5                  成交抽成（%）。建議 3–10：太低回收不了錢，太高沒人想上架。
    auctionSubmitFee="coin;1-egsf:star_coin"
                                      刊登費。建議 0–3 枚星輝幣，用來擋洗版式的大量上架。
                                      不收的話改成 "null;empty"。
    storeFeeInServerTax=false         false＝手續費直接消失（回收）；true＝存進全服稅收。
  [enchantments]
    moneyMendingRepairCost="coin;1-egsf:star_coin"
                                      金錢修補（Lightman's 的寶藏附魔）每修 1 點耐久扣多少錢，
                                      從錢包扣。星輝幣最小就是 1 枚，修一把劍可能要上百枚，
                                      等於是有錢人的回收管道。不想讓它這麼貴，只能停用這個附魔。
  [compat.claim_purchasing]
    claimPrice / forceloadPrice       用錢買領地、常駐區塊，預設關閉（allowClaimPurchase=false）。
                                      打開的話是另一個回收管道，價格預設 1 白金／1 星界。
  [bank_accounts]
    interest=0.0                      銀行利息。強烈建議維持 0：利息會憑空生錢。

config/lightmanscurrency-common.txt
  [loot.entities] enabled=false       怪物、箱子掉 Lightman's 幣。預設掉的是銅幣到獄髓幣（[loot] 的
  [loot.chests]   enabled=false       lootItemT1–T6），不是星輝幣。如果把 lootItemT* 改成星輝幣再打開，
                                      錢就多了一個來源，合約板的定價要跟著調低。
  [crafting.coin_mint] canMint=false  鑄幣機。星輝幣沒有鑄造配方，打開也鑄不出星輝幣。
  [villagers] addBanker / addCashier  銀行員、收銀員村民，預設關閉。
  [structures]                        Lightman's 的村莊商店與遠古城市結構，預設關閉。

config/lightmanscurrency/MasterCoinList.json
  貨幣鏈。main 鏈是三種星輝幣。不建議修改：任務、合約板、軍需處都用星輝幣。

合約板的報酬、冷卻時間與軍需處的價格
  寫在 FTB Quests 的任務裡（config/ftbquests/quests/chapters/contracts.snbt、quartermaster.snbt）。
  OP 可以在遊戲裡用 FTB Quests 的編輯模式直接改數字。
  建議：合約的冷卻時間不要低於 600 秒，否則每小時發出的錢會多到商店和拍賣回收不完。


有營利的伺服器請注意
--------------------
EpicFight Nightfall 的作者只允許免費的模組包與非營利伺服器。伺服器有賣東西、收會費或其他營利，
要先拿掉它和前鋒的星界太刀，或自己取得作者同意。
