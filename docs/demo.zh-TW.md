# Demo 畫了什麼

一個 PlatformIO 專案，**`src/main.cpp` 完全相同**，兩個 environment。只有 driver 變體
不同，所以螢幕上任何差異都只可能來自初始化序列。

| Environment | Driver flag | 預期結果 |
|---|---|---|
| `nodemcu_wrong` | `ILI9341_DRIVER` | 約 25% 的面板永遠不更新 |
| `nodemcu_right` | `ILI9341_2_DRIVER` | 整片面板正確定址 |

Sketch 會在 serial 和螢幕上都印出自己編譯進去的 driver 名稱，讓 build 和實體面板可以
直接對照。

## 畫面順序

1. **Wipe test**，四個 rotation 各一遍 ——
   [README.zh-TW.md](../README.zh-TW.md#唯一算數的檢查) 說的那個 pass/fail 檢查。這條線
   以下全部只是診斷。
2. **四色橫帶填滿**（紅／綠／藍／洋紅，滿寬）—— 碰不到的區域不用讀字就看得出來，
   而且從上一頁活下來的東西，正好證明 wipe 清不掉它。
3. **邊框 + 角落刻度。**
4. **Column ruler**，每 40 px 標一次，最後一個可定址欄位標紅 ——
   抓的是「driver 對自己畫布大小的認知前後不一致」這種**另一種**故障。
5. **`RIGHT-EDGE OK` 和 `LAST-ROW OK`** —— 同上。把它們讀成「畫布內部自洽」，
   絕不要讀成「面板沒問題」。
6. **`FR7` + `BL` / `BR` 角標** —— 鏡像偵測。

## Wipe test

用純色把整個畫布填滿，白色和深藍交替數次，四個 rotation 各跑一遍。

> 如果 driver 和面板對幾何的認知一致，整片實體面板會一起換色，每一次都是。
> 任何一塊還顯示著上一頁的區域，就是在可定址範圍之外 —— 你畫什麼都到不了那裡。

畫面出這個問題的時候，driver 自己那塊 240×320 畫布**內部還是完全對得起來**。任何畫在 driver 座標系
裡的 marker 都會回報通過。畫布本身沒錯，錯的是它落在玻璃上的位置。只有整片填色測得
出來。

兩種狀態的照片：[evidence.zh-TW.md](evidence.zh-TW.md)。

## Build 設定

整份 TFT_eSPI 設定都放在 `build_flags` 裡搭配 `USER_SETUP_LOADED`，所以函式庫自己的
`User_Setup.h` 完全不用改，`pio pkg update` 也不會把設定悄悄還原掉。
