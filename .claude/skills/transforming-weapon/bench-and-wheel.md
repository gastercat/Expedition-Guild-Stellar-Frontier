# 輪盤與變形配置台

[`/transforming-weapon`](SKILL.md) 的附檔，只在改輪盤或配置台時讀。共用的規則與驗證方法在 `SKILL.md`。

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
