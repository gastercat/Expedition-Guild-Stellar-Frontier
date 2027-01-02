# Progress

最後更新：2026-12-30

## 目前版本

- `v1.3.0`（GitHub 正式 release，commit `4f440d7`，2026-12-29 發佈，asset `EGSF-v1.3.0.mrpack`，runtime 測試 `PARTIAL`：功能單人試玩過、非 OP 與舊存檔升級由 Agent 單人測過；多人、光影、整包的 Windows 內顯、不用指令玩到 Naga 沒有測）。
- 上一版：`v1.2.0`（GitHub 正式 release，commit `9ddec07`，2026-12-13）。
- 技術基線：Minecraft `1.20.1`、Forge `47.4.10`、Java `17`、Create `1.20.1-6.0.8`、Ad Astra `1.20.1-1.15.20`。
- Pack CI 在 `main` 上通過。CI 通過只代表 dedicated server 能啟動。

## 目前目標

- `v1.0.0` 已於 2026-12-09 發佈：Ch0–5 小而完整，以 Ice and Fire CE 的火龍作為結局。
- `v1.1.0` 已於 2026-12-12 發佈：Ch6「龍族的回應」開放、公會經濟（星輝幣、合約板、軍需處、Lightman's Currency）、Ch0／Ch1 改成實際動作與職業試煉、Farmer's Delight 食物線、Celestial Artifacts 星界池。Ch7–11 仍在任務書中隱藏。兩版的 runtime 測試都是 `PARTIAL`。
- `v1.2.0` 已於 2026-12-13 發佈：補完 Ch6 的防具、星紋、法術與詞綴教學。
- `v1.3.0` 已於 2026-12-29 發佈：公會櫃台、三職業的公會武器、失竊軍械、維修台與升級儀式台、建築兌換、倉庫與產線。
- 2026-12-17 試玩回饋（Project Maintainer 定了實作順序）：Ch2 公會配給（[`12`](docs/design/12_EGSF_Chapter_Content.md) §1，已做）→ 子彈與擴容彈匣（已做，[`11`](docs/design/11_EGSF_Guild_Arsenal.md) §11）→ 公會維修台與槍耐久（`11` §10，維修台已做；槍耐久 mod 跟 TaCZ 不相容已撤掉，待重選；鐵砧修理與經驗修補已關）→ 法術進修（`11` §1，已做）→ 槍的時代外觀與配件課（`11` §11，配件課已做；時代外觀等 Project Maintainer 自己建模，12/22 考完試再說）→ 前鋒單線三型態（`11` §2，改成「變形神兵」：八個型態、配置台、星紋、維修、Ch1–6 任務與補發都做好；晨昏已單人試玩，任務還沒在遊戲內走過，下一步是多人測試）→ Create 擴充（[`04`](docs/design/04_EGSF_System_Integration.md) §2）→ 其餘熟練度與 Transmog（`11` §1）。倉儲（Tom's Simple Storage，`04` §3）與食物產線（Central Kitchen，`04` §9）方向已定，還沒排進順序。
- 2026-12-21 Ch7 設計大致定案（只有文件，還沒實作）：
  - Ch7 探針（server 端）、前哨站、守備戰、領地、發射場：[`12`](docs/design/12_EGSF_Chapter_Content.md) §3。
  - 跨章節的故事：[`13`](docs/design/13_EGSF_Story.md)。**有全部劇情。**
  - 奧術師的守靈燈、徘徊者砲台（已做）與 Ch7 星界法典：[`11`](docs/design/11_EGSF_Guild_Arsenal.md) §6。
  - Ch7 起，主線要求玩家自己用 Create 做一部分零件（[`04`](docs/design/04_EGSF_System_Integration.md) §2，取代 2026-12-17 的「主線只要求組裝」）。
- 下一步（2026-12-21 重新排序：發射場要用 Ch4 的打包機與火車，所以這兩項先做）：
  1. **多人測試**：約得到人時再做。2026-12-20 從 `8d297e1` 匯出的測試包已經過期（之後又有 94 次 merge，NPC 櫃台與交易所都不在裡面），要從最新的 `main` 重新打包 server 與 client。測試清單見「多人測試要做」。`v1.3.0` 沒有等這一項就發佈了（Project Maintainer 2026-12-29），剩下沒測的見「`v1.3.0` 發佈時還沒測的」。
  2. **Ch4 公會倉管**：已做成支線（2026-12-23），server 探針通過，待遊戲內測試（[`04`](docs/design/04_EGSF_System_Integration.md) §3）。各部門的蛙郵港路線與工廠控制片自動補貨 2026-12-25 補上。
  3. **Ch7 動工前的探針**：client 端的開火取消、真人在場時守備戰的怪會不會只追人、FTB Chunks 兩個隊伍的權限。燃料已解決（2026-12-29，Create: Diesel Generators 的柴油再精煉成 RP-1，加上液氧瓶，`12` §3「燃料」）。
  4. **大數字顯示**：已做（2026-12-29），登月後 125 顯示成 `125,000 ✦`；Ch0 起打怪會跳自己打出的傷害。單人在本機 server 與 client 看過，多人未測。
  5. **Ch7「月球上有人在回話」**：照 `12` §3 的實作順序。星球門檻、星界執照、Ch6–7 難度分段與月球戰利品盤點、火箭燃料、火箭零件與組裝台已做（2026-12-29），從訊號到踏上月球的任務線也已寫好（2026-12-29，整章還隱藏），星界局櫃台與前哨站的廢墟也做好了（2026-12-30），星際列印機（月球版的藍圖加農炮）與星光板也做好了，前哨站 E 級（恢復供氧）、第一場守備戰、D 級（警報塔）與星音的通訊畫面也已完成（2026-12-30，單人測過，真人對打的難度與多人未測），傳聲徽章（前六章的 NPC 隨時說話與群聊，[`13`](docs/design/13_EGSF_Story.md) §9）2026-12-30 做好，單人測過，多人未測。三職業的斷線與臨時手段 2026-12-30 做好（單人測過，多人未測），星界秘儀（親手連星的祭壇、秘儀之杖與會翻開的書，#446）與 D 級的恢復（星火、星弦弓、星光電池，#447）2026-12-30 也做好，單人測過，多人與光影未測。**下一步從 C 級開始，Project Maintainer 決定 2027 年再做**，見下面「2027 年從這裡接」。火車的教學可能要提前到 Ch5–6，Ch7 才不會一次教太多。
  6. **故事回填 Ch0–6**：文字已寫進任務書（2026-12-23，清單在 `13` 開頭），待遊戲內看過。發條核心的 Ch1、Ch3、Ch5 三階段，以及「有人敲門」「菜園」兩條隱藏故事 2026-12-24 做完，單人連本機 server 走完全部，待 Project Maintainer 試玩，多人未測；「第六個名字」和核心的結局等 Ch7。Create 與農夫樂事（`04` §9）2026-12-25 做完：Central Kitchen、料理增益與六題廚房支線，單人測過，待 Project Maintainer 試玩與定數值，多人未測。儲存系統的教學任務（`04` §3）也在 2026-12-25 做完，單人測過，待 Project Maintainer 試玩，多人同時存取未測。
  7. **奧術師的長夜守燈與獸鳴哨衛**（`11` §6）：2026-12-24 做完，含打造任務，單人連本機 server 測過。待 Project Maintainer 試玩定數值；多人（替隊友擋傷害、一起裝彈）還沒測。
  8. **公會本身的後續**：討伐課的擊殺懸賞已做完；部門聲望與討伐課擴充只有設計（[`04`](docs/design/04_EGSF_System_Integration.md)，#393，預計 `v1.3.0` 之後）；公會核心還沒做。
  9. **任務書管目標、櫃台管動手**（Project Maintainer 2026-12-25 同意）：Rei 辦職業登記、轉職與職業配給 2026-12-25 做完（修掉「隊友領得到別職業的裝備」），待 Project Maintainer 試玩，多人未測。老師傅的打造也在 2026-12-25 做完（書上 16 題收成 7 個里程碑），失竊軍械同日做完（討伐令與特許券給討伐課長，頭目武器給老師傅），三塊都待試玩。組隊維持 FTB Teams。
  10. **部門櫃台**（NPC 的個人委託 2026-12-24 做完：十位各一條加 Rei 的茶，單人跑完全部，待 Project Maintainer 看台詞，多人未測）：工程部長、公會總部的 Rei、炊事長深雪與老師傅（2026-12-23），奧術院院長、討伐課長、遺物鑑定師、倉庫管理員、槍匠、軍需官與嚮導（2026-12-24）都有專屬 3D 造型，名單上的十一位全部到齊；合約、商店、鑑定與補發 2026-12-24 起只在櫃台辦，任務書裡藏起來（舊存檔、真的擊殺都測過，多人還沒）；深雪改成女僕裝。軍需官的窗口可以直接買東西。12/24 這批單人連本機 server 測過，待 Project Maintainer 試玩；多人、用真的擊殺湊滿懸賞還沒測。深雪的角色設計是 CC BY-NC-SA 4.0；院長、討伐課長、鑑定師、管理員參考 ZipZipPipe 的角色，2026-12-26 問過作者：非商業使用不會追究，刻意不掛授權，見 README「素材來源」。
  11. **公會交易所與軍需處**（2026-12-25 做完，#399–#401）：Lightman's Currency 只留六種方塊，換成公會的外觀與懸浮介面；NPC 委託走完送軍需處折扣券，一人總共十張；軍需官會從錢包扣錢。單人測過；光影、多人、面對面交易與拍賣還沒測。
  12. **S 級武器**（[`11`](docs/design/11_EGSF_Guild_Arsenal.md) §9、§13）：銃士的墜星（#377 起）與奧術師的「蒼穹聖扉 · 緘默之翼」（#402，新增 mod God Wand）都已放進 pack，只能用指令拿，取得任務等 Ch10。斷杖在 Windows 內顯回報不會卡（60 fps 掉到約 57）；兩把的光影與多人都還沒測。
- **2027 年從這裡接**（2026-12-30 整理）：
  - 前哨站 C 級分三個 PR（順序 2027-01-02 定，[`12`](docs/design/12_EGSF_Chapter_Content.md) §3「從 D 到 C 的順序」）：① 接回電力與斷訊，已做，單人測過，多人未測；② 望舒、太刀傷害與星界修補包已做（#453）；第二場守備戰、雷射砲台、屋頂發電也已做，單人測過，真人對打的難度與多人未測；③ 星象儀、開放傳送、`G7`／`E3`／`F3` 的通訊、發條核心的選擇與星音上月球已做，單人測過，多人未測。先驅者的戰場與戰鬥 2027-01-02 已做，單人測過，多人未測；它的任務與終章也已做。三職業的獎勵分四個 PR（順序 2027-01-02 定）：前鋒的「望舒・先驅」與每人一份的材料已做，單人測過，多人未測；銃士的雙型態雷射槍「弧矢」與「謐靜星落」也已做，單人測過，多人與光影未測（`12` §3）；接著是奧術師的星界法典、星界版龍魂鎧甲。全部做完才開放第 7 章。
  - 發條核心已定：星象儀用備用核心點亮，每個人各自選擇把核心裝回底座或繼續帶著走。C 級的台詞 2027-01-02 已同意（`12` §3）。
  - 前鋒後期的方向已定（2027-01-01，[`11`](docs/design/11_EGSF_Guild_Arsenal.md) §2「後期：星界太刀與 Epic Fight」）：變形神兵停在 Ch6 並留給玩家，Ch7 C 級第二場守備戰換太刀「望舒」，Ch8 是「熒惑」、Ch9 是「星漢」。四把刀、招式與格擋都做進 pack，單人試玩過；多人、光影與 Boss 未測。望舒用星界秘儀連出來、傷害與星界修補包 2027-01-02 做好，單人測過；先驅也是（同日），熒惑與星漢的取得還沒做。
  - 星界秘儀等 Project Maintainer 玩過再調：滑鼠瞄星星的手感、翻書的速度、材料與數值。第二階段（書甦醒）奧術師的那一份已做：玉衡、星界法典與璇璣（[`12`](docs/design/12_EGSF_Chapter_Content.md) §3「奧術師：璇璣與玉衡」），單人測過；多人與光影未測，前鋒與銃士的書還沒做。
  - 星弦弓的結構重畫：需求在 [`grade_d_powers/BRIEF.md`](.claude/art-briefs/grade_d_powers/BRIEF.md)「第二輪」，不急。
- 2026-12-26 repo 有授權了（#404）：程式碼 MIT，自製內容 CC BY-NC-SA 4.0，別人的作品照原本的條件，分類寫在 [`NOTICE.md`](NOTICE.md)。加入別人的素材時要一起更新。
- 銃士 Ch1–5 改發公會自己的五把槍（2026-12-27，[`11`](docs/design/11_EGSF_Guild_Arsenal.md) §11）：外觀由 Project Maintainer 看過定案，單人連本機 server 測過手持、開火、換彈、擴容彈匣與天衡的開鏡；光影、多人，以及真人從任務領槍都還沒測。
- 奧術師 Ch1–6 改發公會自己的十二把法杖，加上星痕、引星與元素刃（2026-12-28，[`11`](docs/design/11_EGSF_Guild_Arsenal.md) §14）：外觀與手感 Project Maintainer 在遊戲內確認；Boss、多人與光影還沒測。星殞的「星墜」與月祈的「接力星」已做，待試玩。
- 前鋒戰吼改成按鍵、銃士弱點標記改成瞄準觸發（2026-12-28，[`03`](docs/design/03_EGSF_Class_Progression_Calamity_Layer.md) §11.5）。Agent 在雲端 client 單人測過觸發、冷卻與數值；多人、對 Boss 與實際手感還沒測，標記的數值是起始值。
- 元素刃改成按住職業技能鍵 X，手臂跟著光刃揮（2026-12-28，[`11`](docs/design/11_EGSF_Guild_Arsenal.md) §14）。Agent 在雲端 client 單人測過；別的玩家看到的樣子、慣用左手與光影還沒測。
- 封印鬥場藍圖（2026-12-28，[`BUILD_STYLE.md`](docs/design/BUILD_STYLE.md) §5）：放進「建築兌換」，第 4 章起可換。Agent 在雲端 client 走過一遍，開死者之王的門約 30 秒沒有怪離開場地；完整打一場、會飛的龍、多人與光影還沒測。
- 公會維修台換新外觀，並加入升級儀式台（2026-12-28，[`11`](docs/design/11_EGSF_Guild_Arsenal.md) §10）：第 3 章起交舊換新都在儀式台做，有升級演出。Agent 在雲端 client 單人測過三個職業、材料不足、跳過、舊存檔；任務書領台子、Windows、光影與多人（兩人同時用同一台、隊友看不看得到演出）還沒測。
- 2026-12-23 Project Maintainer 單人試玩確認沒問題：建築兌換（#352）、Tom's Simple Storage（#353）、測路樁（#354）、晨昏連斬改成原地的 X 斬（#360）。
- 2026-12-23 Project Maintainer 單人試玩確認沒問題：公會總部改由建築兌換發（#361）、晨昏絕響的四段節奏與刀光（#362，[`11`](docs/design/11_EGSF_Guild_Arsenal.md) §2）。多人還沒測：隊友看不看得到刀光、總部的兌換券是不是整隊只發一次。
- 已做完、待多人測試：失竊軍械（[`11`](docs/design/11_EGSF_Guild_Arsenal.md) §5）、變形神兵與 Ch1–6 任務（`11` §2）、前期章節改善（`12` §1：Ch0 日誌、Ch3 討伐便當、五個舊任務），都由 Project Maintainer 單人試玩過。
- 之後再說：S 級武器的取得任務（等 Ch10）、槍耐久 mod 重選、晨昏的彩蛋技能與延伸光劍型態（只有構想）。
- 還沒定案：紫討伐獎章除了 Ch6 終章之外由哪些 Boss 發；先驅者死後要不要留下可以重打的重生方塊（`12` §3，Claude 建議關掉）。

## `v1.3.0` 發佈時還沒測的

2026-12-26 整理，是 Claude 的建議。Project Maintainer 2026-12-29 決定多人測試不擋發佈；沒打勾的項目發佈時還沒測，Release 說明已標註 `PARTIAL`。

- [x] Client 包用 `main` 的 CI artifact（`4f440d7`）。Server zip 還沒重新打包，要開服時再用 `/server-pack`。
- [ ] 多人測試（清單見「多人測試要做」）。不擋發佈。
- [x] 非 OP 帳號（2026-12-29，`87bb0df`，Agent 在本機 server 用真的 client 單人測過）：任務書獎勵、職業登記、轉職、配給、軍需官購買與補發、折扣券、軍需官的委託、合約、獎章鑑定、討伐令、老師傅打造、升級儀式台。其他職員的委託沒測。
- [x] 用 `v1.2.0` 的舊存檔升級一次（2026-12-29，`87bb0df`）：三人同隊、Ch0–6 用指令完成的存檔，任務、領取紀錄、階段與背包都留著，舊法杖與舊槍接得上。已知問題：領過 `v1.2.0` 第一把武器的前鋒，在 Rei 那裡領不到變形神兵（獎勵沿用同一個 ID），要找軍需官補發。Project Maintainer 決定不修，目前沒有 `v1.2.0` 的存檔在玩。
- [ ] 不用指令，從 Ch0 玩到 Naga。
- [ ] 看過 NPC 台詞與任務文字，定守燈、哨衛與料理增益的數值。
- [ ] 開光影看一次懸浮介面與 S 級武器。
- [x] 整理 CHANGELOG 的 Unreleased（2026-12-29）。
- [x] 四位 NPC 的素材授權（2026-12-26，#403）與 repo 授權（#404）。

## 已合併、尚未在遊戲內測試

下面這些 PR 都在 `v1.0.0` 裡，但只確認過 dedicated server 能啟動。多人測試時要在遊戲內測一輪（`v1.1.0` 新增的內容見各 PR 的測試步驟），測試步驟在各 PR 的說明裡。

- 測試前先從最新的 `main` 匯出 `.mrpack`，網路慢時用 `/offline` skill 同時做一份離線版。
- 至少有一輪要用**非 OP 帳號**測：#89 之後所有 command reward 都靠 `elevate_perms` 執行，單人開作弊或 OP 帳號測不出問題。
- #309、#312、#314–#317（2026-12-19 `/smoke` 單人 `PARTIAL`，commit `5fef009a4525ace3bc16e12032152fa4bda9cfd1`，全新世界、有 OP、章節用指令跳）。
  - Project Maintainer 在 client 確認：手工裝 9mm 與 .45、維修台不放技能且挑對修補包、修補包與維修台材質、公會裝備的鐵砧規則（七組）、經驗修補移除與提示、奧術鐵砧的章節上限、配件課選單與倍鏡的 Ch5 門檻、霰彈槍彈匣 1→2 級、獨頭彈。
  - 沒測：多人、非 OP、Windows 內顯、12 鉛徑手工裝、其他彈匣與彈種、照正常流程的材料供應。
  - 測出來的問題：捲軸升級吃的是墨水，不是第二張捲軸；稀有以上的墨水幾乎拿不到。已修，改後的墨水配方、墨水櫃與捲軸撰寫台上限還沒在遊戲內測試。

- #74 Ch0–3 獎勵重整與通往 Naga 的引導任務。
- #75 FTB Ultimine。
- #77 GameStage 實際用途：暮色森林與 Ad Astra 的維度鎖、職業限定任務。
- #78 Ch5 三職業第四階任務（戰吼讓龍降落已在 2026-12-03 遊戲內確認）。
- #79 Gunner 子彈教學與 Ch1–5 槍械階梯。
- #80、#81、#82 三職業防具線（LesRaisins Armor、Immersive Armors、各章防具任務）。Ch4 奧術師的元素法袍是第一個用 command reward 的選擇獎勵。
- #83 Gunner 低仇恨（需要 Gunner 與 Vanguard 兩人測試）。
- 藍圖加農炮 5 倍速（#84，要用新世界測）。Ch1 的總部藍圖與建材訂單 2026-12-23 換成「工程部：總部兌換券」。
- #85 隱藏 Ch6–11 預告章節。
- #87 Ch4 入侵第五波由死者之王領軍；#92 死者之王再帶 3 隻 Creeper Artillery 砲兵。這兩個 PR 的守城後來被 #147 取代。
- #88 結局「終章：遠征公會」的標題與全伺服器公告。
- #89 所有 command reward 加上 `elevate_perms`（非 OP 玩家才拿得到 stage、法術捲軸）。
- #90 起始裝備每人一份、Ch1 付費轉職（試用期免費一次，之後 8 個裂隙通量）。
- #91 GraveStone 墓碑（含 Curios 飾品欄）與 Ch0「公會死亡保險」`keepInventory` 切換。
- #129 RC 回饋：火龍生成在 Nexus 外 64 格再飛過來、死者之王 3000 血、Terramity 鑑定改成 16 個靈魂換基本池，新增 Spectral Soul 與 Warden Soul 鑑定。
- #131 Ch1–3 要先完成前一章才能開始。
- #132 Guild Tier：名字前面的階級、Tab 名單排序、全服晉升公告與附近 16 格的音效（換字母 `terramity:ascendedtop`、加星 `invmod:block.nexus.chime`）。
- #133 Ch0–5 指令獎勵的名稱與圖示、銃士附魔書的附魔名稱。要確認三選一畫面顯示的是任務檔寫的名稱，而不是「附魔書」。
- #134 拿錯職業或還沒解到那一章的武器，傷害只剩 25%（槍、前鋒進化武器、法術）。法術用 `getPlayer()` 找施法者是第一次用，最需要確認。
- #146、#147 Ch4 守城改成 Gateways to Eternity 的「公會討伐令」（死者之王與 3 隻砲兵在第五波）。單人跑過一次；依人數分門（`egsf_warrant`，2026-12-08）還要多人確認。
- #149 Ch5 改成兩張討伐令（焦土先遣隊、火龍）。2026-12-07 `/smoke` 單人 `PARTIAL`：火龍會飛來、打倒後門會完成。Project Maintainer 回饋：火龍吐息的擊退太強，龍飛遠時戰吼拉不到，要多人再看。
- #150、#151 Invasion 改成 Ch4 之後的支線「裂隙防衛戰」：Nexus 核心與催化劑只由任務發，撐完第 8 波就結束，所有 Invasion 怪都會發光，加上「工程部提醒：守住地底」。#150 單人 `PARTIAL`；#151 的發光規則和新任務還沒在遊戲內看過。
- #177–#183（2026-12-08 一批）：`/smoke` 單人 `PARTIAL`，commit `8f63d0798cf5062d51f0c05c53ed3092aab35892`。Project Maintainer 在 client 確認：預設按鍵（M 只開 Xaero、K 切換視角、無衝突紅字）、Ch0 圈地教學與 Claim Manager、耐久警告（中文名稱、30 秒重複、非公會裝備不跳）、單人討伐令與聊天室說明、Ch4 挖牆公告、日冕聖裁變細、Create: Connected 方塊。還沒確認：`'`／`.` 兩個新鍵、頭盔的耐久警告、小隊／滿隊討伐令、非 OP 領討伐令、挖牆實際秒數。
- #152 元素湧現改用 Iron's 的熱浪、冰霜波、連鎖閃電，聖光改成神聖打擊（不死族 ×2）加巫妖護盾。單人測過四個元素；隊友拿到護盾、穿法袍的強度、新的法術說明文字都還沒測。
- Ch0「公會切磋規則」（2026-12-09）：全服 PvP 開關。本機 server 用探針確認切換與重開後保留；實際打不打得痛（近戰、TaCZ 子彈、Iron's 法術）還沒在遊戲內看過，要兩個人測。
- #185 弱點觀測鏡第二次右鍵起沒反應（Rhino `const` 陷阱，Project Maintainer 2026-12-09 從 client log 發現）。要連續掃三次以上確認。

## 多人測試要做

- **多人測試**：上面的清單有很多項只能多人測。用 `/server-pack` 從最新的 `main` 開服（2026-12-20 的 `EGSF-server-8d297e1.zip` 已經過期，要重新打包），至少兩人、其中一個用非 OP 帳號，再加上 Windows 內顯與不用指令打到 Naga（`TESTING_GUIDE.md`），優先確認：
  - 小隊／滿隊討伐令與非 OP 領討伐令（#182）
  - 隊伍自動領章節 stage、加入隊伍拿到進度（Guild Tier）
  - Gunner 低仇恨（#83）、隊友拿到巫妖護盾（#152）
  - 「公會切磋規則」關掉後互打不會痛
  - 死者之王討伐令前鋒扛不扛得住（見下面「rc1 回饋的決定」）
  - 非 OP 帳號：任務獎勵、職業配給、NPC 委託、折扣券、老師傅的打造領不領得到
  - 兩人同時用同一個櫃台、交易所方塊或倉庫終端，會不會重複扣錢或複製物品
  - 交易所：面對面交易、拍賣上架與出價
  - 隊友看到的樣子：變形神兵與刀光、墜星、斷杖的門（鏡頭不能被接管，兩人同時施法）
  - 長夜守燈替隊友擋傷害、獸鳴哨衛一起裝彈
- **主選單**：FancyMenu 版面在不同解析度的排版。
- **FTB Ultimine 連鎖鍵**：`config/defaultoptions/keybindings.txt` 裡只有 Ultimine 用 `` ` ``，沒有衝突；進遊戲確認一次就好。

## Ch6 龍鋼灌注（2026-12-09，1.0 後）

設計見 `12` §2「龍鋼灌注」，PR #204。2026-12-12 開放給玩家（Project Maintainer 決定）。2026-12-09 `/smoke` 單人 `PARTIAL`，commit `ce267891447edcb6572475d5f1be280d4b3686b5`，本機 server、OP 帳號：

- Project Maintainer 在 client 確認：7 個新物品的材質、名稱與說明；JEI 的 Create 前處理與龍爐配方，IaF 龍鋼工具與盔甲查不到配方；蓋火龍爐、超熱燃燒室供能、灌注出火龍鋼；冰龍、雷龍、火龍討伐令打倒龍後各掉 2 瓶對應的龍血。
- Server log 確認：輸入口登記與燃燒室供能、冰龍與雷龍 15000 血、火龍仍是 10000 血、三種龍打倒後都清掉使者。
- 還沒測：Create 機器實際跑前處理（測試時直接給成品）、只有一般燃料時爐子不燒（log 時間差符合，client 沒特別看）、前鋒戰號角拉冰龍與雷龍、小隊／滿隊的龍血數量、Ch6 任務書、冰龍與雷龍的實際難度（測試用 `/damage` 扣血）。
- 2026-12-12 Ch6 終章改成每人發一枚紫討伐獎章（`egsf:boss_medal_astral`），在遺物鑑定所抽一次星界池（Celestial Artifacts，Project Maintainer 決定）。紫章之後要由哪些 Boss 發還沒決定。
  - 2026-12-13 四枚討伐獎章重畫成 32×32（Project Maintainer 決定），造型不變：上方緞帶、下方盾牌、交叉的劍和法杖。盾面小星 1–4 顆對應銅、銀、金、紫。2026-12-13 Project Maintainer 在遊戲內單人測過，PASS；多人還沒測。
- 2026-12-10 Ch6 終章「龍族的回應」（Project Maintainer 決定）：不加收尾 Boss，打倒焰魔和獄髓巨獸後發 `eg.chapter.6.mid_gear`（C★ · 曜星），只發 stage 和標題（2026-12-12 起另外每人發一枚紫討伐獎章，見上一條）。Ch6 內容到此完成，2026-12-12 開放，隨 `v1.1.0` 發佈。
- 2026-12-13 Ch6 全職業防具「曜星龍魂鎧甲」（Project Maintainer 定名，並同意門檻與數值）：四件各對應一隻 Ch6 Boss，不收 Ch5 防具。本機 server 用假玩家驗證過收料、數值與套裝效果；2026-12-13 Project Maintainer 在遊戲內單人測過，PASS；多人還沒測。
- 2026-12-10 銃士 Ch6 分三條線（Project Maintainer 決定）：突擊、精準、弓，各交前面的武器＋2 錠雷龍鋼；換線交另外兩條線的 Ch6 武器＋1 錠。日冕軍令不收，留著當紀念。
  - 突擊「紫電神諭 · 霆鳴」（`egsf:thunder_assault`）：交 Ch4 M16A4。Daffa's SCAR-H 重畫材質，18 傷害／600 射速／25 發，命中觸發 Iron's 連鎖閃電 5 級，冷卻 8 秒（`eg_thunder_guns.js`）。
  - 精準「紫電神諭 · 天罰」（`egsf:thunder_marksman`）：交 Ch5 SVD／SKS／SCAR Mk 20。Daffa's WA2000 重畫材質，32 傷害／175 射速／6 發，打空中目標 ×1.5（`eg_thunder_marksman.js`）。
  - 弓「紫電神諭 · 雷弦」（`iceandfire:dragonbone_bow` 帶 `EgGear:"thunder_bow"`）：交普通的弓或十字弓。力量 IV、無限、耐久 III、Glint & Glamour 雷光光澤；射中時劈一道只有特效的雷，加 8 點魔法傷害，冷卻 6 秒。弓線之後接 Celestisynth 的 Rainfall Serenity（Ch7，任務文案先埋伏筆）。
  - 概念圖：Gemini（GPT 被安全機制擋下），材質由 `scripts/art/build_thunder_guns.py` 產生。
  - 2026-12-27 三把照新設計圖重做，系列名從「蒼雷天威」改成「紫電神諭」，顏色改成雷龍鋼的紫（Project Maintainer 決定）。數值不變；天罰改用 `hk417` 的骨骼與動作，並自帶瞄準鏡。雷弦是會動的複合弓，拉弓十段，弓直立拿。三把都有光澤、自己的聲音與特效。本機單人進遊戲看過，光影與多人還沒測。
  - 2026-12-10 雷弦的立體模型（概念圖 GPT）：`CustomModelData:1` 換成 `scripts/art/build_thunder_bow.py` 產生的模型，拉弓分四段（Project Maintainer 要求，參考 Rainfall Serenity 的段落感）。模型改薄、手持放大 2 倍。改成重弓（Project Maintainer 決定）：箭的基礎傷害 ×6（拉滿約 80，原本約 13.5），主手移動速度 -15%，接 Ch7 的 Rainfall Serenity 時可以表現星界工藝的進步。2026-12-10 平拿拉弓：拉弓的三個模型把弓沿著箭的方向轉 90 度，client script 用 playerAnimator 播自己寫的手臂動作（`eg_thunder_bow_aim.js`）。
- 2026-12-10 Cataclysm 升階 Boss 討伐令（Project Maintainer 決定）：焰魔焚城（`egsf:ch6_ignis`）、獄髓巨獸（`egsf:ch6_netherite_monstrosity`），兩張都要先完成冰龍鋼與雷龍鋼任務，各三波（護衛兩波＋Boss），重新申請 24 綠寶石（2026-12-10 改成 15 枚星輝幣）。兩隻的傷害上限 ×2、血量 ×6（遊戲內試打後）、不拆方塊（`config/cataclysm-common.toml`、`eg_cataclysm_griefing.js`），掉落照常。會飛的（先驅者、咒翼靈骸）與水中的（利維坦、斯庫拉）不適合放進門，和終界守衛者、遠古遺骸一起留給 Ch7。
- 2026-12-10 奧術師的「霜淵聖諭 · 凜冬」（`egsf:ice_dragonsteel_staff`，Project Maintainer 同意的名稱）：交日冕聖裁 + 2 錠冰龍鋼。數值全面約 +20%（Project Maintainer 決定）：法術強度 +18%、冰系 +20%（火系 +15% 不保留）、詠唱與冷卻各 -12%、攻擊 9。用法術書施法時放 Iron's 冰霜波 8 級，冷卻 8 秒，捲軸不算；冰霜波原本只上寒冷，另外對同樣的目標補冰系法術傷害 8 × 法術強度（Project Maintainer 決定，只拿這把杖約 11）（Project Maintainer 決定，`eg_frost_staff.js` 用 `ISSEvents.spellOnCast`）。模型由 `scripts/art/build_frost_staff.py` 照 GPT 概念圖產生（A 版，Project Maintainer 挑選）。不是軍需處補發的標準武器，跟銃士的升級一樣弄丟了再換。
  - 2026-12-13 凜冬換新模型（概念圖 GPT，Project Maintainer 看過對照圖同意）：每單位 4 像素、115 個方塊，龍心與碎片用 Forge 的 `forge_data` 發光（第一次用）。由 `scripts/art/build_frost_staff.py` 從概念圖產生。2026-12-13 Project Maintainer 在遊戲內看過第一人稱、第三人稱與物品欄，同意合併。
  - 2026-12-13 焚天與凜冬改用 `irons_spells_js:staff` 註冊（Iron's 的 `StaffItem`）：直立拿，按右鍵施放選中的法術，數值不變。2026-12-13 Project Maintainer 單人測試沒有問題。
  - 2026-12-13 焚天換新模型（凜冬的方塊標準，現在在 `/guild-model` 的 `boxes.md`，`scripts/art/build_corona_staff.py`）。2026-12-13 Project Maintainer 在遊戲內測試沒有問題。
  - 2026-12-13 雷弦換新模型（四個拉弓階段，`scripts/art/build_thunder_bow.py`）。Project Maintainer 進遊戲測過第一版後，握的位置改得跟 Rainfall Serenity 一樣低，副手也減速 15%，加上 `Unbreakable`；2026-12-13 Project Maintainer 再測一次沒有問題。
- 2026-12-09 前鋒的「餘燼終誓 · 星焰」（「火龍鋼星鑄」改當工序名稱，Project Maintainer 定名）：沿用 Solaris（作者素材 ARR，不換材質），交日冕誓約 + 2 錠火龍鋼。攻擊 29（DPS 43.5，+21%）、耐久 III（只為附魔光澤）、新名稱漸層與 Legendary Tooltips 外框；砍中敵人時觸發 Iron's 熾焰斬擊 5 級，冷卻 8 秒（`eg_starforged_strike.js`）。Ch5、Ch6 同一個物品 id，用 NBT `EgGear` 區分（`eg_weapon_penalty.js` 的 `wpGearOf`）。Boss 傷害 % 改成法術附加技能（Project Maintainer 決定，熾焰斬擊而不是焰湧，避免跟奧術師的元素湧現重疊）。
- 2026-12-09 清掉 Ch6 舊的 8 個占位任務（中階裝備方向、武器記憶、神器規範、認證），章節標題改成「龍族的回應」，龍鋼任務整排上移。`eg.chapter.6.mid_gear` 影響公會階級 C★1 和 Ch7 武器的懲罰，2026-12-10 起由終章「龍族的回應」發放。`eg.gate.mid_gear_certified` 沒有東西檢查它。前鋒的 Ch6 裝備定名「火龍鋼星鑄」（原「龍鋼星鑄」）。

## 公會本身（2026-12-10 起）

Project Maintainer 決定先不往 Ch7 做，改補「公會本身」：合約板（`04` §5）→ 公會核心（`04` §4）→ 研究圖鑑與戰利品殿堂（backlog）。

- 2026-12-10 決定用公會自己的貨幣「星輝幣」（`egsf:star_coin`），不用綠寶石：村民交易所能無限產綠寶石，物價錨不住。實體物品、不帶 NBT，之後要接 Lightman's Currency 的 MasterCoinList 也不用換幣。
- PR 1（本 PR）：星輝幣＋合約板四個部門 13 張合約，冷卻 1200 秒控制發幣量（之後要開玩家商店與拍賣所）。材質照 GPT 概念圖的版本 1（Project Maintainer 挑選）用 `scripts/art/build_star_coin.py` 逐格重畫：金邊、夜藍幣面、一顆四芒星、1 個小星點。
- 2026-12-10 面額規則（Project Maintainer 決定，PR 2 再做大面額）：邊框顏色＋小星點數量代表面額，名稱顏色跟著稀有度。星輝幣＝金邊 1 點 uncommon（1）；×10＝冰藍白金邊 2 點 rare；×100＝星界紫邊 3 點 epic。換算 1:10，跟 Lightman's Currency 預設一樣。
  - 2026-12-13 重畫成 32×32（Project Maintainer 決定，畫法比照星紋）：三種面額各用 GPT 概念圖的一枚，改用圖案分辨，不再數小星點：四芒星、星軌、八芒星。邊框顏色不變。2026-12-13 Project Maintainer 在遊戲內單人測過，PASS；多人還沒測。
- PR 2（本 PR，2026-12-10 Project Maintainer 定價）：原本收綠寶石的 9 個地方改收星輝幣（軍需處補發 Ch1–3 3／5／6、討伐令 Ch4 5／Ch5 8／Ch6 龍 10／Cataclysm 15、催化劑 5），不提供綠寶石兌換；裂隙通量的花費不動（戰鬥的報酬，來源已受控）。加入白金星輝幣（×10）與星界星輝幣（×100），合約板上的兌換櫃檯 1:10 互換。
- PR 3（本 PR，2026-12-11）：「軍需處」章節，兌換櫃檯從合約板搬過來（Project Maintainer 2026-12-10 決定：合約板賺錢、軍需處花錢；任務 ID 不變）。商店 7 類 31 項，用現有 mod 的東西（Project Maintainer 2026-12-11 決定：名牌、治療藥水、抗火藥水不賣；附魔 mod 另外評估）：補給、背包升級、公會核發的槍械附魔書、法術 2 級捲軸、Iron's 藥劑。合約板收的東西不賣；金蘋果與遺物鑑定限購。細節在 `PROGRESSION_OVERVIEW.md`。
- 2026-12-13 Project Maintainer 要求：奧術師法術書補上 Ch3–6 的升級，並加「詞綴與寶石」教學章（`affix_guide.snbt`）。本機 server 確認讀得到，2026-12-13 Project Maintainer 在遊戲內單人測過，PASS；多人還沒測。
- Apotheosis（2026-12-11，Project Maintainer 決定）：只開附魔模組。附魔台的上限由書架決定，地獄書架以上的書架配方要公會書架印記，印記在軍需處照章節賣（熔潮、熾晶、深淵、終界），印記和書架都能交易，之後可以上玩家商店。Adventure 模組（詞綴、寶石、Modern Ragnarok 的前置）2026-12-11 開啟，分兩個 PR：PR1（本 PR）開模組、關掉所有世界來源、公會神裝依章節給寶石孔（Ch5–8 1、Ch9–10 2、Ch11 3）且不能重鑄或打孔；PR2（本 PR）主線討伐令依章節多給詞綴裝備與寶石（稀有度階梯：Ch4 uncommon、Ch5 rare、Ch6–7 rare 小機率 epic、Ch8–9 epic、Ch10–11 mythic），詞綴 Boss 放進 Ch5、Ch6 終章後的「詞綴懸賞」可重複討伐令（星輝幣申請），主線 Boss 不加詞綴。Modern Ragnarok（本 PR）：槍照同一張表給寶石孔並上鎖，關掉槍的箱子注入、兩個彈藥附魔與攻擊力加子彈傷害。神裝進化（例如 Ch5 → Ch6）時寶石怎麼搬，還沒處理。
  - 2026-12-13 四枚書架印記重畫成 32×32（Project Maintainer 再給一次原圖），剪影、星星和配色不變。2026-12-13 Project Maintainer 在遊戲內單人測過，PASS；多人還沒測。
- 接下來：軍需處補前鋒那一排（近戰、防具附魔書，例如狂戰士之怒、生命修補、神祕抵禦）。
- PR 4（本 PR，2026-12-11）：加 Lightman's Currency，玩家商店與拍賣所。星輝幣三種面額設成它的 `main` 貨幣鏈（原本的銅幣到獄髓幣與綠寶石鏈拿掉），所有會生錢的管道都關掉，拍賣所收刊登費 1 枚、成交抽 5%，手續費直接消失（Project Maintainer 決定）。合約板照發實體幣，兌換櫃檯先保留。pack 會公開給別人開服，經濟規則讓服主改 config：Lightman's 載入時會重寫自己的 config 檔（`ConfigFile.reload` 結尾一律 `writeToFile`），註解留不住，所以建議範圍寫在 server zip 的 `README-EGSF-SERVER.txt`（Project Maintainer 決定不做 OP 任務章節）。待遊戲內確認：錢包裡的幣算不算任務的物品、ATM 換不換得開星輝幣。
- PR 5（本 PR，2026-12-11）：軍需處加「前鋒營：第一課／第二課」8 本附魔書（Project Maintainer 照草案決定）。前鋒的附魔附魔台本來就打得出來，上限由書架印記控制，所以商店賣的是指定書、等級不超過該章附魔台的上限：Ch2 鋒利 IV／保護 III／耐久 III、Ch3 火焰附加 II、Ch4 鋒利 V／保護 IV／冰刺 II、Ch5 狂戰士之怒 I。不賣掃蕩之刃（Better Combat 改了橫掃）、反射與盾擊（只有長劍線拿盾）、生命修補（太強，也搶走金錢修補的回收用途）。
- 星紋（2026-12-12，Project Maintainer 決定，設計見 `11` §4）：可交易的稀有打法，刻在 Ch6 公會武器上，取代武器原本的特效。分三個 PR：六種星紋與刻印（指令：`/give @s egsf:engraving_<bloodburn｜gravity｜hunter｜frostfield｜echo｜triad>`）→ 詞綴懸賞掉落、碎片與保底 → 普通重鑄（2026-12-13 開放，見下）。2026-12-13 Project Maintainer 單人測試沒有問題。
  - 2026-12-13 星紋的取得方式：Ch6 詞綴懸賞固定給 1 枚星紋碎片、4% 掉一枚隨機星紋，Ch5 一半機率給 1 枚碎片；Ch6「鍛造部：拼星紋」用 25 枚碎片換自己職業的隨機一枚。2026-12-13 Project Maintainer 在遊戲內測試沒有問題。
  - 第二批是三枚稀有星紋（彼岸、齊射、月蝕，2026-12-13）：每職業一枚、沒有保底，用 Apprentice's Codex 的實體。探針版 Project Maintainer 單人測過沒有問題；正式版（傷害調高、掉落、公告）2026-12-13 Project Maintainer 在遊戲內單人測過，PASS；多人還沒測。指令：`/give @s egsf:engraving_<higan｜volley｜eclipse>`，掉落公告用 `/loot spawn ~ ~ ~ loot egsf:engravings/rare`。武器進化時要退還整枚。
  - 2026-12-13 公會裝備開放重鑄（Project Maintainer 決定）：上限照裝備章節，寶石切割照玩家章節；弓的詞綴調低、停用 Festive、法杖用自己的詞綴。細節見 `COMPATIBILITY.md`。2026-12-13 Project Maintainer 單人測試沒有問題（含 #280 補上的六把法杖外框）；多人還沒測。Cataclysm: Spellbooks 評估後拒絕（`05` §7.1），改成自製的焚城、震獄，Project Maintainer 2026-12-13 在遊戲內確認。
- 還沒做：部門聲望、公會核心。討伐課的擊殺懸賞已做完。
- 2026-12-12 輕量公會系統（原本 2026-11-29 延到 v1.0 之後）四個都做，Project Maintainer 決定方向：獨立的「公會圖鑑」章節、獨立的後勤設施章節、現在加 Touhou Little Maid 做支線、實體的戰利品展示廳。一個系統一個 PR，細節見 [`backlog`](docs/design/backlog/EGSF_Hypixel_Style_Life_RPG_Backlog.md) §2。

## 結構與戰利品盤點（2026-12-09）

加入 Cataclysm 時，掃過 server 上每個 jar 的結構（78 個）、箱子戰利品表與 loot modifier（352 個來源），找會讓玩家跳章的東西。Project Maintainer 決定一個 mod 一個 PR 處理，每個都先確認要不要保留：

- [x] **Cataclysm**：結構與自然生成全關（加入 mod 的同一個 PR）。
- [x] **Artifacts**：只從遺物鑑定所拿。箱子注入、考古、寶箱怪、怪物戴飾品、永恆牛排都用 `config/artifacts/common.json5` 關掉，地底營地保留。
- [x] **Iron's Spells**：地下墓穴（死者之王的老巢）、破冰船殘骸、城塞、古戰場不生成；其他結構的箱子和塞進原版箱子的戰利品（遠古都市、要塞圖書館等）只出普通、罕見墨水，捲軸品質上限 0.5。法師類怪物（祭司、火焰法師、冰霜法師、喚魔大師、藥劑師、邪教徒）的掉落表也用同一套規則；喚魔者、烈焰使者偶爾掉的法術書保留。
- [x] **暮色森林**：盤點後決定不動（2026-12-09）。所有箱子都在維度裡，傳送門 Ch2 之後才放行；暮色森林自己的 `tfEnforcedProgression`（預設開）讓越強的箱子藏在越後面的 Boss 之後；頭像出現在 Boss 箱子是因為 `boss_drop_chests = true`，打贏才有，正是鑑定所的抽獎券；拆解台已用 `disableUncraftingTable = true` 關掉（也不出現在戰利品）。2 個 loot modifier 是火焰鎬冶煉和巨人鎬，不注入原版箱子。
- [x] **Ice and Fire**：蛇髮女妖神殿、九頭蛇洞穴不生成（清空 biome tag）；陵墓保留，箱子拿掉冰龍之血、冰龍之心（Ch6 龍鋼要從討伐令拿）。獨眼巨人洞穴、塞壬島、墓地、精靈村不動。陵墓箱子還有龍骨（權重 12），Ch5 前鋒神裝要交 8 根，之後要不要拿掉再看。
- [x] **龍穴、龍巢的 `/locate`**：原本只用 config 生成機率 0 關掉，`/locate` 會讓 server 卡約 40 秒。改成覆寫 6 個結構檔 `biomes: []`，0.1 秒回「找不到」。tag 不能清空，百合花與龍骸骨也用它們。
- [x] **Terramity**：試煉尖塔不生成（Ch0 就能召喚試煉守護者，掉高階鍛造模板）；主世界 5 種箱子拿掉「+」飾品、淚石戒指、獵頭與抗投射物護符，遠古露頭拿掉遠古殘骸與獄髓碎片（`scripts/build_terramity_chest_loot.py`）。下界結構、樂譜注入不動。超級／究極嗅探獸（原版嗅探獸被雷打到變身，Ch0 就能觸發）用 `eg_sniffer_lightning.js` 擋住變身；甘道夫要在下界祭品台召喚，Ch3 之後，不動。
- [x] **附魔金蘋果**（2026-12-09）：Artifacts 地底營地的箱子拿掉附魔金蘋果（主世界洞穴到處都是，約 2.3%／箱，但營地數量很多），權重併給普通金蘋果（`kubejs/data/artifacts/`）。Ice and Fire 九頭蛇洞穴與龍穴、Iron's 地下墓穴、Cataclysm 已經關掉；Ad Astra 月球盤點後決定不動（2026-12-29，`12` §3），火星神殿等 Ch8 再看；Dungeon Crawl 寶藏室（地牢最底層）和原版結構（遠古都市、堡壘遺跡、沙漠神殿、地牢、府邸、廢棄門戶、礦坑）維持原樣。
- [x] **終界城的鞘翅**（2026-12-09）：不動。終界 Ch5 之後才開，鞘翅掛在終界船的物品展示框，不在箱子表裡。
- 已經處理過的：Simply Swords 傳說武器（`uniqueLootTableWeight: 0`）、Enigmatic（`CustomDungeonLootEnabled=false`）、Celestisynth 的箱子與結構、Ice and Fire 龍穴、Ad Astra 行星（維度鎖）。
- 盤點腳本漏抓了 loot modifier 寫在 `forge:loot_table_id` 條件裡的目標（Iron's 注入遠古都市就是這樣被漏掉的）。之後每個 mod 都直接讀 modifier 的 `conditions`。
- [x] **TaCZ 出生獎勵箱**（2026-12-11）：TaCZ 預設槍包的注入器在出生獎勵箱放一把 Taurus 943 與子彈，單人勾「獎勵箱」第 0 章就有槍。關掉整個 `tacz:loot_table_injector` modifier（`kubejs/data/tacz/`），之後的槍包注入器一起擋。
- [x] **原版結構**（2026-12-09）：盤點後決定全部不動。遠古都市的高級墨水是 Iron's 注入的，#197 已覆寫；原版表本身的附魔金蘋果、30–50 級附魔鑽石護腿、回響碎片有監守者守著。堡壘遺跡（Ch3）的獄髓錠、遠古殘骸、升級模板保留，獄髓是下界的事。終界城（Ch5）的附魔鑽石裝、要塞圖書館的附魔書照原版。塞進原版箱子的東西：Immersive Armors 已用 `lootChance: 0.0` 關掉；Sophisticated Backpacks（Ch0 最高金背包）、Farmer's Delight 不動；TaCZ 預設槍包只在開了「獎勵箱」時放一把 Taurus 943，不動。

## rc1 回饋的決定（2026-12-08）

Project Maintainer 依 RC 回饋逐項決定。

還沒做或還沒定案：

- **死者之王討伐令的難度**：整體剛好，但前鋒扛不住。實際遊玩不像測試時能一直吃附魔金蘋果，前鋒又只能近戰。之後前鋒的最大生命和盔甲韌性已改成隨公會階級成長（打 Ch5 時 41 點生命、韌性 +5），擊退抗性也一起成長；這樣夠不夠，要等多人打一次再決定要不要改第五波的傷害類型。
- **防具數值**：LesRaisins Defender 不調。對小怪偏強，但對死者之王、Terramity 獨眼巨人、火龍不夠用，可能是傷害類型的關係（魔法、無視護甲），之後看 Boss 的傷害類型再說。
- **守城投票暫停**：不做。只保留無人時自動撤退，後果交給玩家自己決定。

已經做完（細節見 `CHANGELOG.md`，遊戲內確認照上面的清單）：

- **真實機構名稱的裝飾套裝**（FBI／ATF／IRS／DEA／Joker）：2026-12-09 移除 34 條合成配方，生存模式拿不到；物品本身還在 JEI 和創造模式裡。
- **Steampunk 套裝**：四件放進遺物鑑定所的進階池，每件權重 0.5。
- **死者之王的掉落與奧術師法杖**：Ch2–5 法杖階梯（長者手杖 → 匠師之杖 → 元素法杖三選一 → 日冕聖裁 · 焚天），法杖配方移除，死者之王不再掉猩紅神杖。
- **火龍吐息的擊退**：前鋒的擊退抗性隨公會階級成長（30% 起，每段 +10%）。
- **戰吼拉不到龍**：對龍的範圍 64 格，並把龍拖到前鋒面前。
- **GameStage 跟隊伍同步**：章節與關卡 stage 改成自動領取（見下面的 Guild Tier）。

## 尚未實作

2026-12-02 對照設計文件與目前的任務、KubeJS 盤點，2026-12-06 整理設計文件時再對一次（`docs/design/INDEX.md`）。

### v1.0.0 前建議補上（Ch0–5 範圍內）

- 目前沒有。玩家指南與測試指南已在 2026-12-04 改寫成 v1.0 內容。

### 可以先做輕量版

- **Guild Tier**（`03` §3、§11.3）：2026-12-06 起名字前面顯示階級（`eg_guild_tier.js`，F 微塵 → S 奇點，每個字母兩章、第二章加一顆星）。各章驗收任務的文案已寫出升到哪一級。還沒做：組隊後改讀隊伍進度。2026-12-08 起發章節、關卡 stage 的 21 個指令獎勵改成自動領取，FTB Quests 會替在線的隊友領、離線的上線時補領（`TeamData.checkAutoCompletion`），stage 以隊伍的任務書為準。加入隊伍的人會拿到隊伍的進度；高階的人加入低階隊伍不會降級，也不會把自己的 stage 帶給隊友。還沒多人確認。
- **職業技能**（`03` §11.5）：Vanguard 有戰吼；Gunner 有弱點標記（2026-12-06，弱點觀測鏡＝望遠鏡右鍵，護甲 -50% 10 秒，`eg_gunner_weak_point.js`；2026-12-08 改成掃描標記，最多 3 + 公會階級隻，受到傷害 +15% + 5%／階，`eg_weak_point_vulnerability.js`）。Arcanist 有元素湧現（2026-12-06，KubeJS Iron's Spells 做的 Iron's 法術，隨機火冰雷聖並預告下一個，`eg_elemental_surge.js`，捲軸在 Ch1「奧術院：元素湧現」；2026-12-08 改成施放 Iron's 的熱浪、冰霜波、連鎖閃電，聖光是對不死族加倍的神聖打擊加巫妖護盾）。
- **稀有度外框與仇恨提示**（`11` §3、`05` §7.2–7.3）：2026-12-06 都已加入。Aggro Indicator 讓前鋒看得到戰吼有沒有拉到怪（server 和玩家端都要裝）；公會裝備的物品格外框 2026-12-24 起由 `eg_tier_slots.js` 畫，Item Borders 已移除。

### 依設計屬於 v1.0.0 之後

- 職業裝備限制三層、轉職規則、融合職業、連攜技與戰術指令（`03` §5–6、§11.1、§11.7–11.8）。
- 龍災的完整分段（元素盾、核心階段）、冰龍與雷龍、龍鋼研究（`12` §2）。
- 公會核心等級與守城失敗後果、合約板與部門聲望、Guild Threat、Forbidden Debt（`04` §4–5）。守城時玩家跑去別的維度、Nexus 被打爆要怎麼罰，也在這裡一起決定（draft PR #116 §5.3 C）。
- 暮色森林其他 Boss（Minoshroom、九頭蛇、Knight Phantom、烏爾惡魂、雪怪首領、冰雪女王）：v1.0 只做到 Naga 主線、巫妖支線與遺物鑑定所的頭像，其他留給 Ch6 之後當中期 Boss Gate 與裝備來源（draft PR #116 §3）。
- Apotheosis（Modern Ragnarok）：如果之後加入，只拿它的詞綴系統，難度仍由公會段數（`eg_difficulty_tiers.js`）決定；它的世界難度分級只有 1.21.1 版（draft PR #116 §1）。
- Ch8 以後的大數字量級（`11` §3）。
- Ad Astra 行星分階段、前哨站評級、據點部署與交通分級（`04` §6），Ch7 之後。
- 終局材料與神格化（Allthemodium、Avaritia，`04` §7），Ch10–11。
- Ch7–11（目前是【預告】，在任務書中隱藏；Ch6 已於 2026-12-12 開放）。延後到 Ch6 之後的 mod：Celestial Artifacts（Ch6）、Fallout Gunpack（Ch7–8）、Create Big Cannons（rc1 之後）。
- 設計提案 `08`（Astral Infusion）與 `09`（Seven Curses Backlash）。
- Create 後勤全面整合（彈藥、遠征食物與藥品、守城補給、火箭準備、星界前哨）：一次只做一個子系統，各自研究、MVP、測試與平衡。
- 魔法後端：Botania 延到 v1.0.x 之後；Forbidden & Arcanus 是禁忌材料與儀式的候選，整合時以 Create 半加工當前置。
- 後終局（神裝、戰利品大廳擴充、紀錄存檔）先只留任務層，Boss Rush、稱號收集、後終局難度縮放都要 Project Maintainer 明確同意才做。

## 已知問題

- `EGSF-v0.8.1-Render-Native-Crash`：已以 `CLOSED_UNRESOLVED` 關閉，根因未知。朋友推測 Twilight Forest 的 Naga Boss 可能讓部分 Windows 內顯筆電閃退，沒有 log 佐證。若再次發生，保存 crash report、`latest.log` 與重現步驟後另開 incident。
