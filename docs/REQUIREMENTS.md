# 課程要求與目前範圍

老師負責分派任務。D、E、F 組各自完成 Pretty State Machine Diagrams，第二輪才會評估與整合。組內三位成員及各自的 AI 必須使用課程的 Client-side Collaboration Program 共同釐清需求、分工、執行和查核。

## 課程來源

1. 老師的作業分派與 Pretty State Machine Diagrams 對話。最新提醒要求顯示名稱必須來自明確命名、Composite State 名稱在容器上方，Region 名稱落在虛線分隔處，未命名時留空，各層巢狀皆適用。
2. 對話提供的修訂版 Process Algebra Grammar。它補入狀態相關行為、區域屬性和 UML Pseudostate 等結構。語法與語意優先級高於論文的舊版 Grammar。
3. Haga、Ma、Chao 的 *SBC Process Algebra for SysML Model Inconsistency Checking*，12 頁課程草稿。第 III.B–C 節與 Fig. 3 說明舊 Grammar、guarded interaction 與 ITG。第 IV.A–B 節與 Figs. 4–7 說明弱順序的不同事件次序以及 GIT 與轉移的關係。第 V 節與 Fig. 11 的 XML 是論文工具示例。Group F 對外格式須另行確認。

見 [修訂 Grammar 與 UML 對應](GRAMMAR.md)。外部 Converter 由 R、S 組負責，交付介面、支援的修訂版本和可取得的測試輸入待確認。

## 驗收

目前實作追溯如下。正式 PA 與跨組確認不因本地測試通過而視為完成。

| 要求 | 實作／證據 | 驗收 |
| --- | --- | --- |
| 原始命名、匿名、每層 Region 與轉移 | Model Schema、`tests/integration/test_contracts.py` | Golden Fixtures 與 Schema 回歸 |
| Composite 上方名稱、Region 虛線留白 | `src/renderer`、`tests/renderer`、Browser visual | SVG／編輯器／Teacher 回歸 |
| Submachine 與 Internal Transition | `examples/submachine-internal.smd.json`、`tests/integration/test_uml_extensions.py` | Model → Layout → Renderer → Editor／匯出 |
| Converter 交接及未決診斷 | `ResolvedModelAdapter`、`UnavailableConverterAdapter` | 本地接縫完成；正式 PA External Blocker |
| 共同、可重跑案例 | `tests/fixtures/shared/manifest.json`、`python -m tests.integration.golden` | 7 PASS、4 Pending；跨組確認保留 |
| 原文與圖形雙向定位 | `static/source-map.js`、`tests/source_map.test.cjs`、Browser visual | Mock UTF-16 sidecar；正式來源契約未定 |
| 局部更新、鎖定與既有功能相容 | `pretty_smd/incremental.py`、`tests/test_incremental_model.py` | 3 固定模型比較、完整回歸 |
| 客觀比較及可重現性 | [Competitive Benchmark](../benchmarks/competitive/REPORT.md) | 14 固定案例、D/E 原始測試、共同範圍瀏覽器 |

本階段驗收兩份 Schema、兩組成對 Mock、跨檔關聯與協作流程。正式開發前由三位成員確認共同決策。正式整合時要追加老師提供的實際 Process Algebra 案例，驗證轉移語意、巢狀區域與匿名元素在成圖中一致，並確認分隔線、文字、節點和轉移路徑的可讀性。
