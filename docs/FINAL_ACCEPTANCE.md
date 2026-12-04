# Group F 整合驗收

## 三組原始碼比較

| 組別及查核版本 | Renderer 與輸入 | UML 與整合範圍 |
| --- | --- | --- |
| [D `08c5c43`](https://github.com/antonyisfine1116-svg/smd-renderer1/tree/08c5c43de93e107c8ac62381b527b637e3540752) | 靜態瀏覽器 SVG，使用外部座標及轉移路徑 | 有正交區域、行為、Submachine 與多種偽狀態。Choice 和 Junction 共用菱形。原始碼未提供獨立的 Internal Transition 欄位。 |
| [E `4a4e5ad`](https://github.com/KyleLee0921/pretty-state-machine-diagrams/tree/4a4e5ad09670e1d1d577273c15ac5e9fec49cb35) | 靜態瀏覽器 SVG，接受外部 Model + Layout，另有暫定 PA 預覽 | 有獨立 Submachine、Internal Transition、邊界點 owner 與路徑診斷。PA 推導需呼叫端明確選擇暫定語意。 |
| [F 基線 `d694e5d`](https://github.com/yyyunx/pretty-state-machine-diagrams/tree/d694e5d0bbb0a721ffe303c3bc5ffb8e2aad3e92) 與本分支 | Python 自動排版與外部 Model + Layout，提供 CLI／SDK、Visual Editor 及靜態 SVG | 本分支新增 Submachine、內部轉移 compartment 與課堂黑白 SVG。正式 PA 接入沿用 Adapter 接縫。 |

比較採固定版本的原始碼與公開介面。本次 D 的自帶驗證腳本通過，E 的自帶單元測試 44 項通過。兩組的 SVG 幾何品質和效能未作統一量測。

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
