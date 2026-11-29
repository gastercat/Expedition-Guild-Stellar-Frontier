這些檔案覆寫 Invasion-Mod (Fork) 4.6.0 內 5 個無法解析的掉落表。原檔的 `minecraft:loot_table` entry 使用 1.21 的 `value` 欄位，1.20.1 要用 `name`，所以這 5 種怪原本什麼都不掉。內容只把 `value` 改成 `name`，引用的掉落表不變。mod 修好後可以刪掉這個資料夾。
