# 共同架構草案

```text
Process Algebra + interaction definitions
    → R/S Converter export (input contract pending)
    → Semantic Model      → SMD Model JSON
    → Layout Engine       → Layout Data JSON
    → Renderer            ← SMD Model JSON + Layout Data JSON
```

Semantic Model 擁有階層、狀態、轉移和行為。Layout Engine 以唯讀 Model 計算幾何資料。Renderer 依同一份 Model 選擇圖形與標籤，再按 Layout 放置元素。既有 Python 3.10+ CLI／SDK、JSON Bridge、SVG 與瀏覽器入口使用同一管線；正式 PA 欄位映射仍待上游確認。

## 目前的應用入口

原生 CLI、SDK、本機 Web 和瀏覽器的 Pyodide Worker 使用 Python 管線。Web 入口以 JSON Bridge 封裝驗證、生成、增量路由、收合和工作區還原。SMD 與 Layout 仍用共同 Schema。收合畫面是可丟棄的投影。Hybrid 候選透過硬性幾何檢查後才比較品質。架構、平台界線及離線版本策略見 [Browser Runtime](BROWSER_RUNTIME.md)。

## Converter 確認項目

`ResolvedModelAdapter` 接受明確 SMD；`UnavailableConverterAdapter` 保留外部阻塞。Mock source map 為 UI sidecar，不寫入 Model／Layout。來源 ownership 索引在 Model 物件更換時重建。增量更新先驗證輸入，只在葉 State 改名且原框足夠時省去路由，仍執行場景驗證；其他變更沿用原子 transaction 及鎖定政策。Renderer 保持獨立輕量入口，未新增第二份 Model 或 Renderer。

Submachine State 在 Model 保留外部機器參照。Internal Transition 由 State 擁有，只影響該方框的文字與尺寸。Layout 的路由只使用 Region 的外部 transitions。課堂黑白 SVG 與編輯器使用同一 Renderer，前者可直接讀取外部 Layout。

老師將 Process Algebra Converter 分派給 R、S 組。接手可用的輸出之前，Semantic Model 負責與兩組確認下列資料及實際樣本。

1. 取得可用的 repository、版本、執行方式、輸入文件及輸出格式。
2. 查核 AST、語意圖或等價資料能否保留巢狀分組、屬性作用域、具名和匿名元素、區域、引用和偽狀態。
3. 驗證 interaction 定義、原始 token、弱順序的事件資訊、guard 和 effect、缺漏或不支援語法的診斷。若輸出是平坦 ITG，確認有可對回階層的資料。
4. 用一個最小範例和一個雙層正交範例確認可重用路徑，再決定最薄的 adapter。若資料缺失，先透過 `groupctl` 回報，以老師的說明釐清後再決定補法。

## 階段計畫

1. 三位成員確認 [介面](INTERFACE.md)、Mock、共用測試和區域分隔標籤規則，透過 `groupctl` 記錄決策。
2. 各模組在自有分支依約定格式實作，並從簡單及巢狀案例各跑一次自有測試。
3. 以 PR 合併；用實際 Converter 資料串接三個模組，檢查原始語意、圖元及視覺可讀性，發布整合測試證據。
