# Group F Base Repository Candidate

凍結版本為 `7f0b3cae9774cb4ff94d58eaca096a8959042279`。PR #22–#28 的合併紀錄及原作者提交均保留。正式 Pages 的 wheel SHA-256 為 `7db981722c9cc29ddebb66c85721d6cd58fd1d63c81916ded1f4dd74dec5a074`，其中 Renderer、增量更新、編輯器與 Source Map 的四個檔案與此 commit 一致。[Repository](https://github.com/yyyunx/pretty-state-machine-diagrams) · [凍結版本](https://github.com/yyyunx/pretty-state-machine-diagrams/tree/7f0b3cae9774cb4ff94d58eaca096a8959042279) · [正式網站](https://yyyunx.github.io/pretty-state-machine-diagrams/)

## 功能與架構

Semantic Model 保存穩定 ID、原始名稱、匿名元素、巢狀 Region、跨層轉移、Submachine 參照及 Internal Transition。Layout 與 Model 採獨立資料格式，Renderer 可讀取配對的外部 Layout 或自動排版結果。CLI、SDK 與瀏覽器 Worker 使用同一套 Python 管線。Visual Editor 提供拖曳、改尺寸、連線編輯、Undo／Redo、工作區與 SVG／PNG 匯出，Teacher Mode 提供黑白 SVG。Mock Source Map 可雙向定位原文及圖形。[README](../../README.md) · [架構](../../docs/ARCHITECTURE.md) · [需求追溯](../../docs/REQUIREMENTS.md)

## D/E 採納及量測

F 參考 D/E 的開放式轉移箭頭、E 的 marker 隔離與邊界診斷，於既有 Renderer 及驗證器獨立實作。E 的語法與語意分離保留作為上游交接設計參考。比較鎖定 D、E 的 commit 與 F 前後基線。兩組原始碼缺少明確重用授權，採用的是設計概念。[比較矩陣](../../docs/FINAL_ACCEPTANCE.md#competitive-base-評估) · [來源紀錄](../../benchmarks/competitive/provenance.json)

| 項目 | 可重現結果 |
| --- | --- |
| 增量改名 | 三個固定案例的兩輪測試中，相較舊增量流程快 1.51～2.86 倍，節點位移 0，受影響路徑 0。相對同輪完整重排仍較慢。 |
| 來源位置查詢 | 500 頂點、5,000 次查詢的 Node 微基準中位數由 160.973 降至 10.422 ms。範圍為 ownership 查詢。 |
| 完整自動排版 | 14 個固定案例的非時間品質欄位與幾何一致。部分完整管線耗時增加，逐案原始資料保留。 |
| 三組共同平面圖 | 使用固定座標比較 SVG，另外標記 4 個因共同 Adapter 範圍無法等價比較的案例。各入口計時工作量不同，資料供逐項比較。 |

[重跑方式、量測環境與原始資料](../../benchmarks/competitive/REPORT.md)

## 驗收與重現

最新 main 的 16 項 CI 全通過，涵蓋打包、整合及 Chromium／Firefox／Edge／WebKit／原生 Safari 測試。正式站 Chromium、Firefox、WebKit 皆通過。乾淨 clone 安裝及 Teacher SVG 匯出通過，126 項回歸、7 組可執行 Golden 通過，另有 4 組標為 Pending。瀏覽器與原生管線通過 44 組一致性案例。[整合 CI](https://github.com/yyyunx/pretty-state-machine-diagrams/actions/runs/47365632611) · [Pages 與正式站驗收](https://github.com/yyyunx/pretty-state-machine-diagrams/actions/runs/47365632778)

在凍結版本的根目錄執行：

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python -m tests.integration.golden
python -m pretty_smd generate examples/submachine-internal.smd.json --teacher --output demo.svg
```

## 已知限制與跨組交接

- #15 的明確 SMD 介面、#17 的本地 Golden 框架與 #18 的 Mock 雙向定位已驗收結案。#19、#20 維持關閉。移交保留原 Issue 的驗收條件與歷史。
- Phase 2 — Cross-group Integration 包含 #16（正式 PA Converter，External Blocker）、#29（正式交接契約）、#30（四組 Pending Golden 的核定）與 #31（正式來源位置契約與驗收）。R 的固定快照仍屬暫定，S 的交付位置待取得。Submachine 跨機器展開及 ConnectionPointReference 尚未支援。
- 其他組可先透過 `ResolvedModelAdapter` 交接已明確解析的 SMD，跑共用 Golden 並走分支與 PR。正式 PA 接入待核定版本與映射後，沿用 `ConverterAdapter` 和現有下游管線。協作確認以本人 groupctl 紀錄為準。

[開發流程](../../docs/BASE_REPOSITORY.md) · [契約](../../docs/SHARED_CONTRACT.md) · [Converter 狀態](../../docs/CONVERTER_STATUS.md) · [#16](https://github.com/yyyunx/pretty-state-machine-diagrams/issues/16) · [#29](https://github.com/yyyunx/pretty-state-machine-diagrams/issues/29) · [#30](https://github.com/yyyunx/pretty-state-machine-diagrams/issues/30) · [#31](https://github.com/yyyunx/pretty-state-machine-diagrams/issues/31)

## 文件版本與簽認

README 指向的 `FINAL_INTEGRATION.md` 中，#5–#7 合併順序及首次 Pages 設定為歷史紀錄。架構文件的早期階段計畫與需求文件末段的兩組 Mock 是原始驗收範圍。評估文件前段的舊 F 基線及 Pages run 也用於歷史比較。本次驗收以所列凍結 SHA、兩個 main CI runs、需求追溯表及 Competitive Base 評估段落為準。

groupctl 候選 `E-20261204T154510Z-yyyunx-e6f1e1c970` 綁定上述 SHA。本人的 FINAL 已記錄於 `E-20261204T175515Z-yyyunx-8fb4e3d68e`，狀態為含已知限制交付。原簽認報告與驗收證據是發布當時的快照，本摘要提供後續 Issue 結案與移交的最新狀態。main 維持 1 位核准及 13 個必要 CI。[已簽認報告](final_report.md) · [FINAL 紀錄](final.json) · [驗收證據](competitive-evidence.json)
