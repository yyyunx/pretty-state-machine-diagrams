# Mock Source Mapping

Issue #18 先使用獨立 sidecar，保持既有 Model、Layout、Workspace 及匯出格式相容。正式 R/S source-span 契約仍待確認。

生成模型後，展開「Mock 原始文字定位」並上傳 JSON。點選原文會高亮全部對應圖元；點選 State／Transition 會選取原始範圍。內部轉移可對應到所屬 State。多個範圍以第一處定位；找不到來源或圖元時顯示狀態，診斷列表可定位文字。錯誤範圍拒絕載入。

```json
{
  "version": 1,
  "kind": "mock",
  "modelId": "submachine-internal-demo",
  "source": "sample(period)\nrestart",
  "mappings": [
    {"elementId": "controller", "start": 0, "end": 14},
    {"elementId": "sample", "start": 0, "end": 14},
    {"elementId": "restart", "start": 15, "end": 22}
  ],
  "diagnostics": []
}
```

offset 使用 JavaScript／textarea 相同的 UTF-16 code units，從零起算，範圍含 start、不含 end；不可切開 surrogate pair。sidecar 明確標示 Mock，正式 Converter 必須經確認後另做位置轉接。來源文字只讀，選取操作不修改 Model 或 Layout，既有 Undo／Redo 與 Workspace 流程沿用。

`node --test tests/source_map.test.cjs` 驗證位置契約。既有 browser_visual CI 驗證雙向定位、一對多、高亮、診斷及模型不變量。
