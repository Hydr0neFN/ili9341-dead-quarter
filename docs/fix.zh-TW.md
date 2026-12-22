# 修法，完整版

這一篇是 [README.zh-TW.md](../README.zh-TW.md) 裡「修法」的長版。

## 這一個 flag

```ini
-D ILI9341_2_DRIVER=1     ; instead of  -D ILI9341_DRIVER=1
```

TFT_eSPI 把 clone 的暫存器組收錄成一個獨立的 driver。就這樣而已。

## 其他函式庫

| 函式庫 | Clone 變體 |
|---|---|
| **TFT_eSPI**（bodmer） | `ILI9341_2_DRIVER` —— 本專案實測可行的路徑 |
| **LovyanGFX** | `Panel_ILI9341_2` 類別（但請看下方的 MADCTL 警告） |
| **Adafruit_ILI9341** | **沒有，也沒有任何 flag。** 改用 TFT_eSPI 或 LovyanGFX 本身就是修法的一部分。 |

## 什麼**不能**修好它

**用不同的 rotation 初始化。** 因為 `setRotation()` 會重寫 `MADCTL`，這是很自然會想試的
一招，而且看起來*像*有進展：在一塊 CYD 上，這讓原本根本不會亮的面板能初始化成功。但就
到此為止 —— **面板 init 得了，畫出來還是壞的**。把換 rotation 當成「讓一塊板子先有反應」
的手段，不要當成修復：暫存器組還是錯的，那只能靠換 driver 變體解決。

## 接下來可能出現的兩個副作用

兩者都不代表 flag 下錯了。它們是同一個硬體不相容衍生出來的問題。

**1. 顏色可能會反相。** 綠色變紫色，白色背景變黑色或深藍。Clone 的預設反相狀態和標準的
不同。**只有在你真的看到這個症狀時**才加上：

```ini
-D TFT_INVERSION_ON=1
```

如果你的顏色本來就正常，就別加 —— 在用標準偏光片的面板上，這個 flag 會把正確的
顏色弄反。

**2. `setRotation()` 之後文字可能變成鏡像。** 這是在 LovyanGFX 上遇到的。TFT_eSPI 的兩個 driver
共用同一張 rotation 表（[`ILI9341_Rotation.h`](https://github.com/Bodmer/TFT_eSPI/blob/master/TFT_Drivers/ILI9341_Rotation.h)）：`_2` 的初始化雖然把
`MADCTL` 寫成 `0x08`，但 `init()` 接著就呼叫 `setRotation()` 蓋掉它，所以單換 flag 不會改變某個旋轉索引
的閱讀方向。如果你的函式庫或面板真的出現鏡像，把 `setRotation(0)` 到 `setRotation(3)` 四個都試一遍，
用文字能從左讀到右的那一個。

> **置中對稱的測試圖案無法偵測鏡像。**
> 鏡像之下，置中方塊的每一個點仍然落在方塊上。測試通過，面板是錯的。

這就是為什麼這個 demo 印的是一組不對稱的字（`FR7`）並標記左下（`BL`）、右下（`BR`）角，
而不是畫一個漂亮的置中色塊。這個陷阱是真的踩過的：在一塊 CYD 上，LovyanGFX 的
`Panel_ILI9341_2` 修好了壞區，卻產生一個鏡像的 `setRotation(1)`，正確的旋轉索引始終沒
找到，那個專案最後改用 TFT_eSPI。

## 兩個 flag 是獨立的

在裸模組上，只加 `ILI9341_2_DRIVER` 就把幾何完全修好了 —— 填色蓋滿整片面板，ruler 在
rotation 0 到 `239`、rotation 3 到 `319` —— 但顏色還是反的：sketch 用 `TFT_BLACK` 清
畫面、`FR7` 畫綠色，面板顯示的卻是白底、紫色的 `FR7`。幾何修好了、顏色沒有，這是
「兩者是不同問題」最清楚的示範。`platformio.ini` 裡那個反相 flag 是故意留成註解的：
你的模組出現這個症狀就打開，顏色本來就正常就別動它。
