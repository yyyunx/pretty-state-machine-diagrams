# UML Phase 2 差異與採納

Issue #19。以 F main b2c5432、D 08c5c43、E 4a4e5ad 的固定版本原始碼比較。D 的靜態 Renderer 與 E 的 geometryDiagnostics 提供參考，本次修正由 F 依既有程式獨立實作，原作者 commit 歷史保留。

| 差異 | 處置與驗收 |
| --- | --- |
| E 明確檢查 boundaryOwner 與圖元是否在容器邊界，F 外部 Layout 缺少對應防線 | F 使用既有 Region containment 判定 Composite owner，選用 render(..., strict_boundary=True) 時，入口／出口圓心偏離邊界會回報 RenderError；Teacher SVG 共用驗證 |
| Initial incoming 的 UML 2.5.1 規範有未解疑義 | 採非阻斷 warning，保持合法投影的相容性 |
| 頂層入口／出口點缺少 machine context | 採 warning，呼叫端需確認 StateMachine owner |
| 多個 Submachine State 共用相同外部 ID 卻有不同明確名稱 | 採 warning，保留所有原始文字，不推測引用內容 |
| Region transition owner | 沿用已有 innermost Region recommendation warning；不改寫跨層所有權 |
| D 的 Junction 與 Choice 共用菱形；E/F 已區分圓點與菱形 | 沿用 F 符號，不移植 D 程式 |
| 具名 Region、匿名元素、Submachine 與 Internal Transition | 沿用既有 Schema、Renderer 及回歸案例 |

新修正具有最小正反例，`python -m unittest tests.integration.test_uml_context -v` 可重跑。Schema 錯誤、UML 錯誤、context warning 及未決 PA 診斷維持不同層級。ConnectionPointReference 與跨機器展開仍待課程需求及跨組契約確認。

嚴格邊界驗證採明確選用，讓既有 Legacy geometry／比較產物仍可讀取。Topology 生成案例與外部定稿圖件可啟用此檢查。

Initial 的規範疑義依 OMG UMLR-848 保持 warning。[OMG Issue Tracker](https://issues.omg.org/issues/spec/UML/2.5.1)
