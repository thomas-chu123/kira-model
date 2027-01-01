# KIRA v1.38 — 驅動參數版
使用 v1.37 的 35 個獨立元件，保留 v1.36 已試裝修正的尺寸。Fusion 原生主檔：[KIRA_v1.38_Parametric.f3d](KIRA_v1.38_Parametric.f3d)。舊版不覆蓋。**先開 F3D，再修改參數**；STEP、STL、3MF 是目前基準尺寸的中性輸出，並不保存 Fusion 驅動公式。

## 在 Fusion 裡修改
修改（Modify）→ 變更參數（Change Parameters）→ 使用者參數／最愛。278 個具名參數，40 個最愛；直接修改表格中的 Expression。公式表示目前共用標準的依賴關係，例如 `PCB_Pilot1_Diameter = Screw_Pilot_Diameter`；改用數值可獨立變更該孔。修改 `Print_Clearance` 改變按鍵運動間隙預設值，不是切片器全機孔徑補償。
`KIRA_v1.38_parameters.csv` 為 278 個原生使用者參數的實際值、公式、最愛與用途的查閱表；不是 Fusion 直接匯入格式。F3D 已內建，不需要手工匯入。

### 常用參數與關係
| 參數 | 基準毫米 | 說明 |
|---|---:|---|
| LCD_X, LCD_Y | 6.705, 0 | LCD 貫穿孔中心，前面板 XY |
| LCD_Width, LCD_Height | 33.1, 19.0 | 開孔總寬／高 |
| LCD_Radius | 0.2 | 圓角 |
| LCD_Depth | 5.5（公式） | 切除深度，隨 Front_Panel_Thickness |
| LCD_Actual_Width, LCD_Actual_Height | 32.17, 17.62 | LCD 實測參考包絡（與孔獨立） |
| Case_Length, Case_Width, Body_Depth | 60, 41.1, 38 | 機身；不含掛圈 |
| Wall_Thickness, End_Wall_Thickness | 2.4, 3.9 | 長壁及 USB/Grove 端壁 |
| Front_Panel_Thickness, Lid_Thickness | 2.4, 2.5 | 前面板／背蓋厚度 |
| Screw_Diameter | 2.3 | 名義螺絲；共用導孔與背蓋孔隨之變化 |
| Screw_Pilot_Diameter | 2.04（公式） | 自攻導孔；每孔亦可透過獨立參數覆寫 |
| Print_Clearance | 0.3 | 按鍵徑向間隙預設 |
| USB_C_X, USB_C_Y, USB_C_Width, USB_C_Height | 0, 8.375, 13.5, 8.2 | 端面局部水平／垂直座標、尺寸 |
| Grove_X, Grove_Y, Grove_Width, Grove_Height | 0, 8.68, 14.2, 8 | 同上 |
| PH2_X, PH2_Y, PH2_Width, PH2_Height | -9.3, 11.55, 11.8, 9.5 | 電池隔板面位置 X／Z，高寬 |
| PH2_Depth | 2.95 | 通道沿 Y 深度；隔板與支架凸緣同步處理 |

孔位坐標依各面局部 2D 座標：前／後面為全域 X/Y、USB-C／Grove 端為全域 Y/Z、USR3／電源側與 PH2 隔板通道為全域 X/Z。所有單位 mm。中心位置與孔大小分開；若只想將 Type-C 端 LCD 開孔內縮 0.2 mm，又保留另三邊，將 `LCD_Width=32.9 mm`、`LCD_X=6.605 mm`。修改總寬單獨一項會對稱縮放左右兩邊。

137/142 草圖完全約束，5 張不規則支架斜面仍可手動修改；孔位、矩形和圓形輪廓均真正由驅動尺寸拘束，圓角為原生 Fillet 特徵。所有尺寸變化並不保證任意大幅變更都可製造或與周圍零件相容；每次修改後要確認干涉、零件強度及實印配合。先小量調整，再做小樣。

## 驗證
Fusion 實際改值、重算、檢查、恢復的 12 項測試：LCD 單側（另外三邊及 USB 不變）、USB 寬及水平位置、Grove 寬、共用螺絲直徑、按鍵公差、USR1 位置、PH2 高度、前面板厚度、長壁、背蓋厚度、USR3 內側凹槽直徑。全部通過。恢復後 35 個實體體積與包圍盒吻合 v1.37；589 項時間軸健康；7 件列印件互相無干涉。
電子零件仍是機構參考包絡，天線線材／AMP 等實物待校正，螺紋僅用簡化包絡，不能以此保證實印裝配。

## 檔案
- [中性格式與來源完整 ZIP](KIRA_v1.38_all_formats.zip)（F3D 單獨下載）。
- [F3D](KIRA_v1.38_Parametric.f3d)，唯一保有完整驅動參數與建模歷史的主檔。
- step/individual/、stl/、3mf/ 保留 35 個元件的基準幾何輸出；與 v1.37 同尺寸，版名更新。
- 3mf/KIRA_v1.38_P2S_PRINT_all_parts.3mf 為單板 7 個列印件，非切片 G-code；請自行設定 Bambu Studio 噴頭、線材、層高、支撐。組合參考 3MF/STL 含電子/五金，不可直接印。
- src/ 原生重建與參數化生成程式（啟動時建立新文件），qa/ 驗證紀錄，reference/ 保存前版設計說明與基準。若日後改值，請從 F3D 重新匯出最新 STEP/STL/3MF。
