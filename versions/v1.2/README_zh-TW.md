# KIRA Mini Slide v1.2 — XIAO Sense 視覺版
v1.1 三層堆疊版的獨立衍生版本：保留 1.14" Display ESP32-S3 Plus、MAX98357A、2030 8Ω 1W 喇叭與 523450 1000mAh 電池，新增 XIAO ESP32-S3 Sense。v1.0、v1.1 原始模型不變。

## 主要尺寸（mm）
| | v1.0 並排 | v1.1 堆疊 | v1.2 視覺 |
|---|---:|---:|---:|
| 本體長 | 57 | 57 | 62 |
| 本體寬 | 44.5 | 40.5 | 40.5 |
| 本體厚 | 39.5 | 39.5 | 39.5 |
| 含鑰匙掛耳長 | 67 | 67 | 72 |
| 鑰匙孔 | Ø5.6 | Ø5.6 | Ø5.6 |
| 外廓長方體體積（不含掛耳） | 100.2 cm³ | 91.2 cm³ | 99.2 cm³ |

僅增加 5 mm 長度，相對 v1.1 增加 8.8% 外廓體積，仍接近 v1.0 大小。主體與滑蓋維持兩個 STL。背面鏡頭朝向使用者所指的物體（與正面 LCD 相反），適合拿起 Kira 對外拍照。原 主板 USB-C/Grove/功能按鍵等操作孔保留；Sense USB-C 在 SW4/電源鍵同側、靠後側另設 17 × 11.5 mm 開孔，供獨立 USB-C 5V 電源和燒錄。背蓋鏡頭孔 Ø15.8 mm，Sense 鏡頭不突出蓋內面，開蓋時不刮鏡頭。

## 材料與實物版本
- **Kira 主板**：Seeed 1.14" IPS Display ESP32-S3 Plus，官方 STEP 校核。
- **Sense**：原廠標稱 21 × 17.8 × 15 mm（含擴充板及鏡頭）。本版使用 Seeed 提供的 2023 Sense STEP（舊鏡頭，實際 CAD 含突出 FPC 的包絡約 24.36 × 17.78 × 13.96 mm）驗證。現行固定焦 OV5640 與較早 OV2640/OV3660 的鏡頭位置、高度和 FPC 可能不同；Ø15.8 mm 提供寬裕窗口，15 mm 高度已留包絡，仍需依實物確認鏡頭中心和排線、不要壓鏡頭。零售自動對焦版不保證相容。
- 喇叭、放大器、薄型電池沿用 v1.1 尺寸假設，未對應特定供應商 CAD，2000mAh 10 mm 厚電池不適用。
- Sense 需使用低矮焊接線，不採高排針或直插杜邦母頭；連接線、USB-C 塑膠外殼、天線及電池保護板尺寸依實物驗收。
- 官方資料：[主板](https://wiki.seeedstudio.com/getting_started_1.14_inch_display_esp32s3/)｜[Sense 3D 資源](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/)｜[Sense 現行資料表](https://files.seeedstudio.com/wiki/XIAO/Seeed_Studio_XIAO_ESP32-S3_Series_Datasheet-26.11.3.pdf)

## 固定、裝配
1. 米色主體 + 黑色滑蓋；PETG 建議，0.4mm 噴嘴、0.2mm 層高、3–4 圈牆。兩 STL 均已置於列印底面。切片預覽側孔、懸臂、Sense 支撐台；按切片結果使用局部支撐，避免燕尾槽內殘留。
2. 先裝既有主板。原廠電池柔性線需拔除後重新布線。主板從背面略偏 Grove 端 1.4 mm、SW4 側 0.7 mm 下降，離座 2.2 mm 再回中，兩顆 M2.5×3–4 mm 自攻螺絲核對長度固定。Grove 接頭距外殼比 v1.1 深 5 mm，使用細長接頭。
3. 放大器和喇叭裝在 v1.1 的原支撐邊。先接線、用薄型電子用絕緣泡棉膠固定硬框，不黏元件、焊點或振膜。
4. Sense 從背面直接放入新增 Grove 側空間，鏡頭面朝滑蓋、USB-C 朝負 Y 側開孔。兩個從 Grove 端內壁延伸的 45° 支撐台承接主板窄邊並以約 0.4 mm 電子用絕緣泡棉膠固定（只貼無元件、無焊點的邊緣，實物若不合則另選合適固定方法；勿讓板子晃動）。Sense 不能黏在滑蓋；先確認 USB 插拔不會產生板件位移，避免以電路板承受插拔力，必要時以絕緣泡棉補側向空隙。蓋孔與鏡頭保持間距，勿用滑蓋接觸鏡頭。
5. 兩塊板天線分別固定在無金屬塑膠區，先驗證位置及 Wi-Fi 表現。保留導線彎折半徑及散熱空間。電池維持獨立隔間，避免軟包受壓、破損或高溫。
6. 空殼先測滑動和止退：輕抬 USB 端彈片約 0.5 mm 再滑出；不要硬撬。裝好後測兩組 USB、Grove、所有鍵、MIC、LED、鏡頭視角、天線、連續運作溫升及線材安全。掛耳非認證承重件。

## 電源與通訊
開發階段：Kira 原電池；Sense 用獨立 USB-C 5V 供電。建議先讓 Sense 單獨以 Wi-Fi 在私人區域網路提供 JPEG 拍攝測試，由 X600 取得影像；此階段兩塊板不接任何 GPIO，因此不必改動 Kira 主板韌體。

**I²C 電源隔離注意**：Kira 主板 D4/SDA、D5/SCL 各有 5.1 kΩ 電阻上拉至板上 3.3V（[Seeed 原廠電路圖第 4 頁](https://files.seeedstudio.com/wiki/Display_Gadgets/resources/schematic/XIAO%201.14%27%27%20IPS%20Display%20%28ESP32-S3%29%20Schematic.pdf#page=4)，R2、R1）。若兩板採獨立電源，任一板關機而另一板仍開機，即使不執行 I²C 通訊、也不連 VCC，訊號線仍可能回灌至未供電的板。不要直接接線使用於可獨立關機的配置。後續若採有線 I²C，需先完成具未供電高阻抗/斷電隔離能力的介面設計與供電時序確認；共用電池版也需另設計電源分配、充電與反向供電保護，不能將充電電路任意並聯。
Sense 需獨立韌體（Wi-Fi JPEG，或後續 I²C peripheral + capture JPEG），Kira 需依最終架構加入相應視覺後端整合。本交付是外殼，不包含已測試的攝影機韌體或模型部署。

## CAD 驗證（非物理測試）
- 兩件單一有效實體、流形 STL、無零面積面；閉合無重疊；2–55 mm 抽樣滑動無碰撞，1 mm 止退凸點接觸屬設計行為。
- 原廠 Kira STEP 所有剛性零件無外殼交疊；參考柔性電池導線需重排。
- Sense 舊版官方 STEP 與外殼、蓋、主板及其他主要包絡無表面交疊；93 點直線安裝抽樣均無碰撞。主板 106 點、放大器 68 點、喇叭 31 點安裝抽樣亦無碰撞。
- 主板 USB-C/Grove 各 99 條射線；各鍵及 MIC 各 9 條；Sense USB-C 81 條插頭通道射線及鏡頭 65° 示意光錐 72 條射線均無遮擋。光錐僅幾何測試，現行 OV5640 實際 FOV/鏡頭中心需實測。
- 實際供電、射頻、熱、線材、USB 握力、材料耐久及實物裝配皆未驗證。以首次試印為原型，不宜直接量產。

## 檔案及重建
- `stl/`：兩件可切片零件；`step/`：零件及閉合裝配 STEP。
- `src/`：CadQuery 原始碼。安裝 Python 3.12、cadquery==2.7.0、numpy 後執行 `python src/build_mini.py`，輸出於 src/models。
- `qa/`：原始測試日誌、QA 工具；`preview/`：渲染的實際殼與官方硬體 CAD（喇叭/放大器/電池/天線示意）。
- 完整重跑：由上列原廠頁取得同版 1.14 Display STEP，命名 `qa/xiao.step`；Sense 2023 [官方 ZIP](https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/seeed-studio-xiao-esp32s3-sense-3d_model.zip) 解壓 STEP 至 `qa/Seeed Studio XIAO-ESP32-S3-Sense.step`。在 qa 執行 `python prepare_board_mesh.py` 與 `python prepare_sense_mesh.py`，回根目錄執行 `blender -b -P qa/qa_mini.py`。不同硬體版本須重新檢視 STEP 座標、鏡頭及 GPIO 配置。
