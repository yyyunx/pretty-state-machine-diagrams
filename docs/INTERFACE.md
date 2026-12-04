# 共用 JSON 介面草案

跨組平行開發請先閱讀 [交接契約提案與共同測試](SHARED_CONTRACT.md)，其中列出固定基線、可重跑案例及待本人確認的項目（#15、#17）。

Schema 採 JSON Schema Draft 2020-12。資料使用 UTF-8，版本欄位為 `0.1.0-draft`。這份契約可用來開發 Mock 和測試，仍需三位成員確認。

## SMD Model

- 頂層 `regions` 及 Composite State 的 `regions` 皆保留直接隸屬與順序。每個 Region 儲存其 `vertices` 與其擁有的 `transitions`。同一 Composite 的多個直接 Region 可表達正交區域。
- `vertex.kind` 為 `state`、`composite`、`submachine`、`pseudostate` 或 `final`。初始頂點使用 `kind: "pseudostate"` 與 `pseudostateKind: "initial"`。
- `id` 對每份 Model 全域唯一，涵蓋機器、區域、節點及轉移。它是內部識別值。明確命名才帶 `displayName`，未命名時省略欄位，渲染時保持空白。
- State、Composite 與 Submachine 的選填 `behaviors` 可保留 `entry`、`exit`、`do`、`defer` 的原文陣列及 `invariant` 原文。
- Submachine State 必填 `submachine: {"id": "..."}`，可提供外部機器的明確 `displayName`。外部參照 ID 屬於 Converter 或呼叫端的命名空間，可由多個頂點重用。Submachine State 沒有本地 `regions`。
- State、Composite 與 Submachine 可提供有序的 `internalTransitions` 陣列。每筆使用模型內全域唯一的 `id`，選填 `triggers`、`guard`、`effect`、`sourceText`、`sourceInteractionId`。擁有它的 State 決定執行範圍。外部 self-transition 仍使用區域的 `transitions`，兩個端點皆指向同一頂點。
- 轉移的 `sourceId` 與 `targetId` 引用同一份 Model 的 vertex。選填 `triggers`、`guard`、`effect` 保存原文。若來源提供整段標記或 interaction 參照，可填 `sourceText` 或 `sourceInteractionId`。無 trigger 的完成轉移可省略 `triggers`。跨層轉移的所有權和 UML 限制要以 Converter 和老師案例確認。

## Layout Data

- `modelId` 等於 Model 的 `id`。`nodes`、`regions`、`edges` 以 SMD 的內部 ID 為索引，分別對應各層 vertex、region 和區域的外部 transition。內部轉移文字由所屬狀態的方框容納。
- `viewport`、`bounds`、`labelBounds` 使用同一個絕對座標系，原點在左上，X 向右、Y 向下。尺寸為正數。Region 的框是幾何範圍，可作為裁切和排版依據。
- 轉移的 `points` 從 source 到 target 排列，至少有起終點。`labelBounds` 為選填文字範圍。所有顯示文字由 Model 取得。
- Region 的 `separatorSegments` 是用於虛線的起終點對。已命名的 Composite State 標籤在容器上方，Region 標籤保留在分隔線處，分段留空給文字，無名稱時保持空白。雙層 Mock 以後一列 Region 持有上方分隔線為例。首區有名稱、相鄰區域同時有名稱或直排時的歸屬與位置仍待確認。

## 交接與驗證

| 模組 | 輸入 | 輸出 |
| --- | --- | --- |
| Semantic Model | 待確認的 Converter 輸出 | [SMD Model JSON](../schemas/smd-model.schema.json) |
| Layout Engine | SMD Model JSON | [Layout Data JSON](../schemas/layout.schema.json) |
| Renderer | 同一份 SMD Model JSON 與 Layout Data JSON | SVG；`render(..., teacher=False, strict_boundary=False, marker_id="arrow")` |

先做 Schema 驗證，再做跨檔驗證。 `tests/integration/test_contracts.py` 檢查全域唯一 ID、轉移端點和 Layout 索引覆蓋。現有 API、Mock 及 SMD Golden Fixtures 可直接重跑，正式 PA 映射與來源契約仍待跨組確認。同頁嵌入多個 SVG 時由呼叫端給每個圖件不同的 `marker_id`；預設值保持可重現輸出。可接受 ASCII 字母／底線開頭，後續字母、數字、底線、點及連字號。
