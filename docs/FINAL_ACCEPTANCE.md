# Group F 整合驗收

## 三組原始碼比較

| 組別及查核版本 | Renderer 與輸入 | UML 與整合範圍 |
| --- | --- | --- |
| [D `08c5c43`](https://github.com/antonyisfine1116-svg/smd-renderer1/tree/08c5c43de93e107c8ac62381b527b637e3540752) | 靜態瀏覽器 SVG，使用外部座標及轉移路徑 | 有正交區域、行為、Submachine 與多種偽狀態。Choice 和 Junction 共用菱形。原始碼未提供獨立的 Internal Transition 欄位。 |
| [E `4a4e5ad`](https://github.com/KyleLee0921/pretty-state-machine-diagrams/tree/4a4e5ad09670e1d1d577273c15ac5e9fec49cb35) | 靜態瀏覽器 SVG，接受外部 Model + Layout，另有暫定 PA 預覽 | 有獨立 Submachine、Internal Transition、邊界點 owner 與路徑診斷。PA 推導需呼叫端明確選擇暫定語意。 |
| [F 基線 `d694e5d`](https://github.com/yyyunx/pretty-state-machine-diagrams/tree/d694e5d0bbb0a721ffe303c3bc5ffb8e2aad3e92) 與本分支 | Python 自動排版與外部 Model + Layout，提供 CLI／SDK、Visual Editor 及靜態 SVG | 本分支新增 Submachine、內部轉移 compartment 與課堂黑白 SVG。正式 PA 接入沿用 Adapter 接縫。 |

以上為前次整合時的原始碼比較。本次重新查核結果、共同範圍瀏覽器量測與限制如下，前次基線歷史保留。

## 展示與重跑

- [展示模型](../examples/submachine-internal.smd.json) 有具名及匿名頂點與區域、正交區域、Composite 邊界上的入口及出口、跨層轉移，以及同一 Submachine State 的內部轉移和外部 self-transition。
- `python -m unittest discover -s tests -v` 驗證既有回歸與新擴充。 `python -m tests.model.run_end_to_end --output-dir integration-output/suite` 驗證五組既有 Mock。
- `python -m pretty_smd generate examples/submachine-internal.smd.json --teacher --output demo.svg --layout-output demo.layout.json` 產生靜態展示圖。 `python -m src.renderer examples/submachine-internal.smd.json demo.layout.json demo-external.svg --teacher` 以同一份座標生成同一圖形。
- [原始基線正式 Pages](https://yyyunx.github.io/pretty-state-machine-diagrams/) 於查核時回 HTTP 200。[基線部署與跨瀏覽器驗收](https://github.com/yyyunx/pretty-state-machine-diagrams/actions/runs/47239081186)

## Known Limitations

- R 協作分支可執行暫定 Grammar 的測試，正式 UML 階層交接仍待確認。S 的指定網址目前不可取得。[Converter 交接](../src/model/CONVERTER_HANDOFF.md)
- Submachine ID 由呼叫端提供。跨機器展開與 Submachine 的 UML ConnectionPointReference 尚未支援。Composite 自己的 entry／exit points 仍按所屬 Region 及容器定位。
- 展示案例的預設自動排版有 2 處邊線交會，無節點重疊、標籤碰撞、斷開錨點或邊線穿越無關節點。外部 Layout 可供個別圖件定稿。
- 功能分支需走 PR 審查。groupctl 正式發布須由成員檢視合併後的候選及測試證據，並完成候選綁定的人類確認。 [協作流程](COLLABORATION.md)

## Competitive Base 評估

2026-12-04 重新 fetch D `08c5c43de93e107c8ac62381b527b637e3540752`、E `4a4e5ad09670e1d1d577273c15ac5e9fec49cb35`。F 最佳化前快照為包含 #22～#27 的 `d8ed2422c36f50382bb476e377fb7b01d720917c`，保留 122 項回歸與 7 組可執行 Golden。正式整合及最佳化的 Merge Commit 保留在 Git 歷史。[機器可讀來源紀錄](../benchmarks/competitive/provenance.json)

比較已讀實際 renderer、syntax／hierarchical、preview-layout、geometry、validator、F engine／routing／transactions、測試與部署流程。D 的驗證測試及 E 的 44 項核心測試本輪重新通過；只執行已審查的測試及純 Renderer 模組，未執行 R/S 程式或外部安裝腳本。

| 項目 | D／E 實作證據 | F 判斷與處置 | 分類 |
| --- | --- | --- | --- |
| UML 規則與診斷 | D 主要檢查座標／路徑；E geometry／audit 檢查 ownership、Initial 等規則 | F 保留 Schema、UML warnings、全域引用驗證與選配邊界檢查，未知 Renderer 符號明確報錯；未決 PA 不轉成硬錯誤 | 各有優勢 |
| Semantic Model 與階層 | D 內嵌 regions；E 扁平頂點以 region／parent 還原樹 | F 保留每層 Region、ID、原文與獨立 Layout；已有 Resolved Adapter，無需再維護 E Model | 保留 F |
| Parser／AST／轉換 | E syntax AST 保留 span／lexeme，hierarchical 以 metadata.preview 明確選擇暫定語意；D 不解析 PA | E 的語法與語意分離值得保留為參考；F 不複製 Parser，正式 Converter 及來源契約仍 External Blocker | E 有可參考優勢；正式語意證據不足 |
| Layout | D 完全接受外部幾何；E preview-layout 為確定 DAG 預覽，環、自迴圈等需外部 Layout | F 既有 SCC、正交、避障、局部路由、Hybrid 保留，增量改名減少無用繞線；不將外部座標模式與完整自動排版排名 | 保留 F；不可比部分 N/A |
| SVG 與 UML 細節 | D 單檔 DOM Renderer、開放箭頭；E string Renderer、開放箭頭及 marker 隔離 | F 獨立實作開放箭頭、可指定 marker ID；保留 Junction 圓點、Composite 上方名稱、Region 留白及 Teacher 黑白輸出 | 吸收 D/E 設計 |
| Submachine／Internal／Region | D Submachine 圖示但無獨立 internal 欄位，Junction 與 Choice 同菱形；E 有 internal、外部 submachine 字串及 boundaryOwner | F 已合併完整本地 UML 支援；跨機器展開及 ConnectionPointReference 未完成，不宣稱全面 UML 合規 | 各有優勢／共同缺口 |
| Visual Editor | D/E 以文字／外部幾何預覽為主，未找到對等的 F 原子編輯交易 | F 保留拖曳、Resize、連線、Undo/Redo、Workspace、來源雙向定位；ownership 查詢改為按模型版本索引 | 保留 F |
| 模組化及執行成本 | D 無依賴單檔，E 純 ESM 模組，啟動較輕；F 瀏覽器需 Python/WASM 資源 | 保留 F 輕量直接 Renderer 與原生入口，不再引入另一套 Renderer；12.7 MB runtime 成本如實保留 | D/E 輕量架構有優勢 |
| 效能／資源 | 共同平面 SVG 使用相同供給座標；DOM／字串／Python API 成本不同 | 公開逐案原始資料，F 完整排版未變更，部分計時退步；來源索引及特定增量改名改善，不宣稱全面領先；未量測峰值記憶體排名 | 證據不足處不排名 |
| 測試與部署 | D 輕量驗證、E 44 核心測試；F 多 Python／OS、真瀏覽器與 Pages 工作流 | F 126 項完整回歸及 7 Golden；保留所有既有 Browser CI，Pending 不算成功 | 保留 F；數量不是正確性證明 |

D/E inspected trees 均未找到 LICENSE／COPYING 或明確重用授權。本次沒有複製其原始碼、沒有修改 D/E repository。上述設計參考歸功於 [Group D](https://github.com/antonyisfine1116-svg/smd-renderer1) 及 [Group E](https://github.com/KyleLee0921/pretty-state-machine-diagrams) 原作者。授權未確認前不直接移植實作。

本輪可交付改善集中在既有接縫：Renderer 正確性及 marker 隔離、改名時保留路由、來源 ownership 索引。完整自動排版沒有新增演算法，既有硬性幾何測試與原有座標保持一致。共同平面案例未見文字包圍盒相交；不代表不存在曲線、錨點或語意問題。完整結果與重跑方式見 [Benchmark Report](../benchmarks/competitive/REPORT.md)。

Issue #15、#16 仍需正式契約／Converter；#17 的本地測試框架已具備，但跨組確認保持未決；#18 僅完成 Mock 來源契約及 UI。groupctl 僅發布實際測試及候選，不代替任何組員 Review 或正式確認。
