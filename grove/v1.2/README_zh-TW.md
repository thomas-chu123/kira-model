# KIRA Grove Dock v1.2
Seeeduino v3.0（下層）＋ Grove Base Shield V2.1（上層）一體式開放底座。用途：作為 Kira 的外接 Grove 感測器開發平台。沒有上蓋，不需要額外印零件；主板鎖於底座後再插上擴充板。

## v1.2 變更
- 以原 24 mm 側壁為基準，左右兩側各加高 10 mm 至 34 mm，整條水平、同高；後壁同步調為 34 mm。取消左側取板缺口與右側斜坡。
- 前板高 20.9 mm，仍低於 A0–A3 的名義接線包絡下緣 21.0 mm。
- DC 插頭從開頂槽改為封閉孔，保留 1.8 mm 高連續上梁；兩側 45° 斜肩將平頂橋接縮短至 6.3 mm。以 Ø10 mm 圓形插頭外殼、名義中心高度 13.9 mm 為驗證包絡；實際較大的插頭需先量測，不能直接沿用舊版 13 mm 寬插頭包絡。
- 其他操作孔、底板、固定柱、雙層 PCB 位置均保持不變。

## 外殼規格（mm）

| 項目 | 尺寸 / 方式 |
|---|---|
| 本體外廓（長 × 寬 × 高） | 76.98 × 60.54 × 34.0 |
| 原廠 PCB 平面包絡 | 68.58 × 53.34 |
| 底板 / 側壁厚 | 2.4 / 2.4 |
| 前板 | 20.9 高；DC 封閉斜肩孔、USB 與兩個獨立開關孔 |
| PCB 安裝面 | 距底部 6.8，底板上方留 4.4 mm |
| 主板固定 | 3 個 Ø5.7 支柱、Ø2.5 盲孔（原廠板孔 Ø3.2） |
| DC 圓孔插頭開口 | 最大寬 16.3，底部 5.3，頂部 19.1，45° 斜肩，1.8 上梁。以 Ø10 插頭外殼驗證 |
| Mini USB 插頭開口 | 17.0 寬 × 11.9 高，底部距外殼底 5.1，封閉式圓角孔 |
| 前方類比 Grove | A0–A3 全開放，不被加高前板遮擋 |
| 側面操作孔 | 下層 Reset 獨立孔 10.9 × 8.1；上層電壓選擇與 Reset 共用封閉孔 21.2 × 8.7；右側水平同高 34 mm |
| 全部頂插 Grove | 12 個（UART、7 個數位、4 個 I²C）開放 |
| 取板缺口 | 無；左右側壁全長水平 |
| 列印件 | 1 個 STL，沒有上蓋 |

**前面**定義為下層 Mini USB／DC jack 與上層四個向前的 Analog Grove 端口所在方向（原廠 Eagle 的 -X）。官方 Seeeduino v3.0 的 USB 接頭為 Mini USB，而非 Micro USB；設計採寬裕開口，不依賴插頭精細形狀。

## 裝配
1. 在 Bambu Studio 匯入 `stl/Grove_Dock_v1.2.stl`，底部已平貼列印床。建議 PLA 或 PETG，0.4 mm 噴嘴、0.2 mm 層高、3 圈牆、15–20% 填充。DC 斜肩孔平頂橋接僅 6.3 mm，其他封閉式孔上方仍有最長約 21 mm 的橋接梁；支柱盲孔垂直列印。請先在 Bambu Studio 預覽橋接，必要時針對 USB 與上層側孔上梁添加普通支撐，其他位置不需整體填滿支撐。
2. 拆下 Shield 及全部線材。Seeeduino 由上方放入，依 3 個原板固定孔對準支柱。選 M3×4–5 mm 塑膠用自攻螺絲（依 PCB 實際厚度核對，螺絲穿板後最多約 3.8 mm），先輕轉確認孔徑；切勿將螺絲鎖到底板。沒有螺絲可先試放，不要插拔線材時讓 PCB 移動。
3. 插回 Grove Base Shield，確認排針完全對正；上層 PCB 的元件及接頭不得受外殼擠壓。前板延伸至上層 PCB 名義底面附近，保留四個前插 Grove；右側的封閉式開孔用於 Reset／電壓切換，左右側壁不再留取板缺口，拔 Shield 時可從開放上方握持排針附近的板邊或由前方協助取板。前面兩個小孔可用不導電細工具操作下層滑動開關。
4. 確認實物插頭外殼可穿過開孔（Mini USB 17 mm、DC 封閉孔以 Ø10 mm 插頭外殼作名義驗證）。不同線材外殼、堆疊排針高度可有差異。若不合請量出偏差，調整源碼後重印。
5. 各端口全部插線前，先做無電試裝。上蓋刻意沒有設計，不能防水／防導電異物。

## Kira 電氣連接提醒
此模型只負責機構，不等於已驗證電路。Seeeduino v3.0、Shield V2 有獨立 3.3V/5V 選擇，且 [原廠 Base Shield Wiki](https://wiki.seeedstudio.com/Base_Shield_V2/) 特別指出與 Seeeduino v3 搭配時須核對 P1、P2 接橋，I²C 的 A4/A5 路徑需確認。若與 Kira 3.3V I²C 連接，需確認電壓／供電時序並採適當電平轉換或具斷電隔離能力的介面，不能僅靠剪掉 Grove VCC 避免回灌；不要直接接 5V I²C 訊號到 ESP32。此交付不涉及焊接或韌體修改。

## 資料來源與精度
- [Seeeduino v3.0 官方 Wiki](https://wiki.seeedstudio.com/Seeeduino_v3.0/) 以及 [原廠 PCB PDF](https://files.seeedstudio.com/wiki/Seeeduino-v3.0/res/Seeeduino%20v3.0%20PCB.pdf)。底部固定孔依 PDF 以 2.54 mm pin pitch 校準，座標 (15.24,50.8)、(66.04,35.56)、(66.04,7.62)。
- [Base Shield V2 官方 PCB/Eagle](https://wiki.seeedstudio.com/Base_Shield_V2/#resources)：68.58×53.34 mm 版圖來源，以及 Analog A0–A3、UART、D2–D8、I²C 與側面 Reset／切換開關座標。官方網頁以 V2 系列提供下載檔，沒有另標 V2.1 的獨立機械 3D 模型。
- 實際板子未量測。下層 PCB 安裝面 6.8 mm，上層板底面 20.2 mm、PCB 厚設為 1.6 mm，僅作首輪名義裝配；元件高度、插頭外形、Shield 排針插入程度依實物而定。示意裝配 STEP 和預覽不含原廠精細電路板 CAD。
- QA：實際 CAD 與名義電子元件、接線通道、固定柱、逐步插入 PCB、STL 流形與零面積檢查；121 項皆通過（含名義元件逐步插入）。這是數位模型驗證，不是實物安裝、電氣安全或長期耐用驗收。

## 檔案
`stl/` 單個可列印外殼；`step/` 可編輯單件 STEP、名義裝配 STEP；`src/` CadQuery 參數化原始碼和 Blender 渲染程式；`qa/` 測試報告與日誌；`preview/` 外觀圖。

重建：Python 3.12，安裝 `cadquery==2.7.0 numpy`，執行 `python src/build_grove_dock.py`，通過 QA 即輸出 STL/STEP。此腳本會重建渲染用 mesh（qa/preview_mesh.npz）；若安裝 Blender，可執行 `blender -b -P src/render_preview.py`。
