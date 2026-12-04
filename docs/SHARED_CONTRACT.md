# 跨組交接契約提案

追蹤 #15、#17。狀態為待受影響成員確認。Golden Fixtures 保存原始基線 `c0055fe9b66512c3e4d85f4d868633733a26afe8` 的明確 Mock 與預期模型，整合版本同時保留 PR #12 的 UML 擴充及 `0.1.0-draft` 相容性。Base Repository 加入流程見 [開發流程](BASE_REPOSITORY.md)。

本人確認請回覆 groupctl 問題 `Q-yyyunx-4ec9e632c0`，事件為 `E-20261204T074518Z-yyyunx-cf90b91d9c`。

## 立即可用的接縫

| 層 | 既有輸入與輸出 | 開發入口 |
| --- | --- | --- |
| Converter Adapter | `adapt(source) -> Model draft`，保留原始資料，未決構造回報 ModelError | `src/model/adapter.py` 的 ConverterAdapter |
| Semantic Model | draft → 全域唯一 ID、Schema／引用驗證、可重現序列化 | `build_model`、`validate_model`、`serialize_model` |
| Layout | 唯讀 Model → Layout，涵蓋全部 Region、vertex、外部 transition | `src.layout.engine.layout(model, options)` |
| Renderer | 配對 Model + Layout → SVG | `src.renderer.render(model, layout)` |
| 整合 | 注入 Converter Adapter → Model → Layout → SVG | `pretty_smd.generate(source, input_format="pa", adapter=adapter)` |

其他組可先用手寫、明確結構的 Mock 和固定模型獨立開發。契約以 [INTERFACE](INTERFACE.md)、[API](API.md) 及 [兩份 Schema](../schemas/) 為準。ID 用於引用，displayName 僅保存明確名稱，各層 Region、原始轉移文字與行為均須保留。

## 待確認與 External Blocker

| 項目 | 負責確認方 | 需要提交的證據 |
| --- | --- | --- |
| Grammar 版本、可執行 commit／API、AST 或 resolved IR | R/S 與老師 | 固定輸入、命令、依賴與實際輸出，包含線性、分支、巢狀正交 |
| 穩定 ID、階層、匿名元素、轉移 owner 與欄位映射 | R/S + F Semantic Model + Layout／Renderer | 三組範例逐欄對照及本人 groupctl／PR 回覆 |
| source location | R/S + F Semantic Model | 原始檔、位置單位、行列與範圍是否含尾端、節點／轉移 ID 對照；現行 Model Schema 尚無 source-span 欄位 |
| loop、ref、seq、完成符號與非法 PA 診斷 | 老師 + R/S | 核定 Grammar 與可觀察行為、錯誤 code／位置；目前為 pending |
| Submachine 與 Internal Transition | F + 上下游受影響成員 | PR #12 的本地模型與渲染已整合；跨組 Schema 與 Adapter 映射仍需本人確認，任意 PA ref 的映射仍待確認 |

正式 Converter 的固定發布版與足夠的階層輸出仍列 External Blocker。保留既有 Adapter 注入。來源位置可先隨 Converter 原始輸出交付並在 fixture 記錄，新增 Model 欄位前須取得共識。既有 ModelError 提供 code、path、severity、message 及選填 source_text，path 是模型／輸入 JSON pointer。

## 共用案例與測試

~~~powershell
python -m tests.integration.golden --output integration-output/shared
python -m unittest tests.integration.test_shared_golden -v
~~~

[manifest](../tests/fixtures/shared/manifest.json) 集中記錄來源 commit、原始檔位置、Schema、Grammar 狀態、審查追蹤與 JSON-value SHA-256。四組案例重用既有 Mock 和保存模型，涵蓋線性、守衛分支、巢狀、正交與匿名元素。它們標為 mock-regression，跨組確認狀態仍為 pending。待核定 PA 案例只列來源、負責方與原因。

執行器分別標示 fixture、converter、model、layout、renderer 的失敗。Model 逐欄比對明確結構與序列化；Layout 檢查 Schema、ID 覆蓋、幾何與唯讀不變量；SVG 檢查節點／轉移覆蓋、文字、匿名元素與箭頭。案例不比對 Layout 或 SVG 雜湊，允許符合契約的合法排版。輸出保存在指定目錄供審查。

`unresolved-mock` 另驗證既有 Mock Adapter 的未決診斷 code、JSON pointer、severity 與原文。此案例只固定既有診斷行為，正式 PA parser 的診斷契約仍待確認。

Python 呼叫端可使用 `run_case(case, adapter=adapter, layout_engine=layout, renderer=render)` 逐層接入。adapter 接受 fixture 的已解析輸入。正式 PA 另需經 R/S 確認的來源 fixture 與預期結果。測試由現有 unittest discovery CI 自動執行，原有 Renderer、Browser CI 繼續覆蓋既有功能。

新增或修改 fixture 的 PR 應附來源 commit、Grammar 狀態、預期模型或診斷及受影響成員確認。先審查資料內容再更新 manifest digest，受測程式不自動重寫預期模型。共用 Schema、Mock 與介面修訂仍走 groupctl 共識與 PR。
