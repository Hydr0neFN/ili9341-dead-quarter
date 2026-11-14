# 照片：故障與通過的 build

這裡每一張照片都拍自實際硬體上的實際故障，沒有示意圖。背景說明在
[README.zh-TW.md](../README.zh-TW.md) 和 [root-cause.zh-TW.md](root-cause.zh-TW.md)。

## 錯誤 driver 下的各種 rotation

| | |
|---|---|
| ![白色填滿，左側留著一條暗紅色，wipe test 的說明文字印了兩次、其中一次倒著](img/wipe-fail-stale-strip.jpg) | ![白色填滿，左側留著上一次的填色，底部有一份鏡像的說明文字](img/wipe-fail-wrapped-text.jpg) |
| 同一個 build、不同 rotation：殘留那條跳到了**左邊**，裡面是*上一次*的填色。說明文字出現兩次 —— 繞回把它又印了一次。 | 另一個角度看繞回：底部那一行是倒著的第二份說明文字。 |
| ![色帶到不了右側，那裡還讀得到上一頁的文字](img/wipe-fail-bands-blocked.jpg) | ![報告頁重疊畫了兩次，其中一份上下顛倒](img/wrong-wrapped-doubled.jpg) |
| 四色帶同樣到不了右側那條 —— 上一頁的文字還讀得出來。 | 診斷頁的繞回：整頁疊在自己身上，其中一份是倒的。 |

## 全部 marker 都通過，面板卻是壞的

![錯誤 driver 上的診斷頁：RIGHT-EDGE OK、LAST-ROW OK 和 ruler 的 239 標籤全部正常顯示，而面板有一條還顯示著上一頁](img/wrong-rot0-residual.jpg)

*每一個 marker 都通過。`tft.width()` 回傳 `240`，ruler 的 `239` 標籤在，`RIGHT-EDGE OK`
和 `LAST-ROW OK` 都讀得清楚 —— 而面板有一條還顯示著上一頁。這張照片就是 wipe test
存在的理由。（`LAST-ROW OK` 是畫在畫布底部的，這裡出現在標題區 —— 那就是繞回。）*

## 正常的時候長什麼樣

| | |
|---|---|
| ![深藍色填滿整片面板、均勻無殘留](img/right-wipe-pass.jpg) | ![rotation 0 的診斷頁完整顯示：ruler 到 239、RIGHT-EDGE OK、LAST-ROW OK 在底部、BL 與 BR 在角落](img/right-rot0-full.jpg) |
| `ILI9341_2_DRIVER`，同一塊板、同樣接線。填色蓋滿整片面板 —— 這才叫通過。 | `rotation=0`，`240x320`。整頁裝得下，ruler 到 `239`，`FR7` 從左讀到右，`BL` / `BR` 在該在的下方兩角。 |

![rotation 3 的診斷頁，320x240，ruler 一路到 319，沒有任何東西繞出去](img/right-rot3-full.jpg)

*`rotation=3`，`320x240`。橫式也正常，ruler 到 `319`，沒有繞回。*

**注意後兩張的顏色。** Sketch 是用 `TFT_BLACK` 清畫面、`FR7` 畫綠色的；面板顯示的卻是
白底、紫色的 `FR7`。那就是 [fix.zh-TW.md](fix.zh-TW.md) 裡的副作用 1 —— **這片模組另外
還需要 `TFT_INVERSION_ON`**。幾何修好了、顏色沒有，這是「兩者是不同問題」最清楚的示範。
`platformio.ini` 裡那個 flag 是故意留成註解的：你的模組出現這個症狀就打開，顏色本來就
正常就別動它。
