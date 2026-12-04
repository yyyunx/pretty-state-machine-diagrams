# Competitive Base 可重現比較

來源及程式雜湊在 [provenance.json](provenance.json)。F-before 是六個功能 PR 的整合快照 `d8ed2422c36f50382bb476e377fb7b01d720917c`；首次 F-after 量測對應 `b67fddc` 的完整 SHA 與四個實作檔案雜湊，以來源紀錄為準。最後補回改名回應欄位的相容性修正 `ac1dd04` 另記來源及增量重測，沒有覆寫第一次資料。D／E 固定版本及授權說明見 [評估矩陣](../../docs/FINAL_ACCEPTANCE.md#competitive-base-評估)。

#22～#27 依序合併後，正式 Phase 2 main `5489d63e0a8ecd56dd06134381a64281fcd8fe5f` 的完整 Git tree 與 F-before 完全相同；個別 Merge SHA／受測 head 與 tree SHA 保存於來源紀錄。因此量測基線確實對應正式整合內容，而非漏掉尚未合併的功能。

## 方法及資料

- 同一台 Windows 11、CPython 3.13.12，每個 F 案例三次中位數，完整記錄全部既有 13 案例及 Submachine／Internal 示範，未排除退步案例。[before](before.json)／[after](after.json)
- 品質包含 Edge Crossings、Node Overlaps、Label Collisions、Anchor Correctness、繞線、面積與原語意保留。完整自動排版未修改，前後幾何及非時間品質欄位相同。演算法能力維持原有結果：pseudostates 與 submachine-internal 各有 2 處交會；部分案例仍有標籤與路徑交叉。這些不是已修好的項目。
- Chromium 159.0.8154.6，各 25 次暖機後中位數，使用同一份 F 座標、路徑與明確文字的共同平面範圍。D／E 計時為 renderer + SVG 插入 + style/layout；F 為預先生成 SVG 的插入 + style/layout，Python render 時間另列。兩者不能直接作全管線速度排名。[逐案 Browser 資料](browser.json)
- 10 組共同平面案例均保留，4 組階層／Submachine 案例在共同 Adapter 標為 N/A，避免丟棄階層；這不是宣稱 D/E 不支援。D/E 不具對等自動排版 API 的指標不排名。所有共同案例的實際瀏覽器 text bbox 相交數為 0；此量測不等於完整排版／語意正確性。
- 計時順序為 before 後 after，三次為小樣本，CPU 負載、暖機、字型及時間精度皆會影響結果。沒有量測統計顯著性或峰值記憶體，不主張全平台效能領先。

## 增量改名

保存 Layout 平移 (100,80)，改一個 State 名稱，鎖定一個節點。只有新文字能放進原框且通過場景驗證時使用捷徑。

| 案例 | 前增量 ms | 後增量 ms | 同輪完整排版 ms | 前影響邊 → 後 | 增量位移 |
| --- | ---: | ---: | ---: | --- | ---: |
| linear | 26.278 | 16.620 | 10.295 | 2 → 0 | 0 |
| nested | 83.952 | 48.777 | 42.223 | 3 → 0 | 0 |
| orthogonal | 66.958 | 44.379 | 35.311 | 2 → 0 | 0 |

特定改名相較舊增量流程約快 1.51～1.72 倍；仍慢於此輪完整重排，但完整重排分別移動約 512、1665、1409 SVG 單位。四項重大品質計數皆為 0。長名稱、其他語意修改及不能合法保留幾何時，回原交易流程。

最終相容性檢查補回 `provenance={}`／`created=[]` 回應欄位後，只重測受影響的三例，保留 [第二輪原始結果與精確 SHA](incremental-final.json)：

| 案例 | 前增量 ms | 後增量 ms | 同輪完整排版 ms | 增量位移 |
| --- | ---: | ---: | ---: | ---: |
| linear | 78.801 | 27.583 | 15.633 | 0 |
| nested | 201.632 | 97.303 | 91.971 | 0 |
| orthogonal | 145.987 | 87.473 | 77.924 | 0 |

第二輪約 1.67～2.86 倍，仍慢於該輪完整排版。兩輪絕對耗時差距顯示系統負載／暖機影響，不能把第二輪較大的倍率解讀成回應欄位修正帶來額外加速；實質保證是路徑不重繞、位移為 0、鎖定及相容欄位保留。

## 持平及退步

完整排版幾何與品質持平。計時有改善亦有退步，不能歸功於未變更的排版演算法。例如 synthetic-28 181.034 → 205.820 ms、synthetic-48 483.986 → 514.277 ms、Submachine 示範 27.618 → 34.875 ms。原始資料包含所有案例；未只保留有利結果。Browser 各組 API 工作量不同，不以表內毫秒值宣稱 F 較快。

來源 ownership 獨立 microbenchmark：500 頂點、5,000 查詢、含索引建立、五次中位數，160.973 → 10.422 ms（約 15.4 倍）。這只量測查詢，不是瀏覽器 FPS 或完整互動延遲。[Node 原始資料](source-owner.json)

## 重跑

[本輪驗收快照](acceptance.json) 記錄 126 項 Python、7 組 Golden、Chromium 44 組原生一致性及 Firefox 153／WebKit 26.5 的編輯、來源定位、匯出、Workspace、手機／平板與離線驗收。第一次 Chromium 的 UI 階段通過後，原生比較因選到系統 Python 中止；改用專案 `.venv` 只重跑 parity 並通過，沒有將失敗隱藏成單次完整成功。

Python 先依 README 安裝專案；Node harness 需本機 Playwright 與 Chromium。外部版本 clone 後先審查 renderer、geometry、svg-path 及測試；本工具不下載或執行 R/S，也不執行 D/E 的安裝／啟動腳本。

```sh
git archive d8ed2422c36f50382bb476e377fb7b01d720917c -o baseline.zip
# 將 baseline.zip 解壓縮至 integration-output/competitive/F-before
python scripts/competitive_benchmark.py --baseline integration-output/competitive/F-before
node scripts/benchmark_source_owner.cjs integration-output/competitive/F-before
# D/E checkout 分別放在 integration-output/phase2/D 與 E
node scripts/competitive_render.cjs
python -m unittest discover -s tests -v
python -m tests.integration.golden
```

`PLAYWRIGHT_MODULE` 可指向既有套件，`PLAYWRIGHT_BROWSERS_PATH` 可指定已安裝瀏覽器。外部 SVG 與圖像保存至忽略的 integration-output；未將 D/E 原始碼或內嵌樣式複製進產品。Browser compatibility 以 CI 的 Chromium／Firefox／Edge／WebKit 驗收為準；原生 Safari capability check 不等同所有 Safari 裝置通過。

## CI runner 可重現性

最後整合時，GitHub 的 macOS ARM64 runner 容量不足，macOS 打包 job 在兩次嘗試均未取得 runner 即取消。打包改用官方 [macOS 26 Intel image](https://github.com/actions/runner-images#available-images)，保留 macOS 26、原有命令、所有必要 check 名稱與分支保護，並已實際通過。Ubuntu／Windows 不變。原生 Safari 曾試跑 Intel image，但 Safari 26.6 兩次在建立 WebDriver session 前發生 RWIApplication 啟動逾時，尚未載入產品；[失敗紀錄](https://github.com/yyyunx/pretty-state-machine-diagrams/actions/runs/47361889067) 保留，不算成網站驗收成功。Safari 因此沿用已通過的 ARM image 及完整驗收條件。最終原生 macOS 套件打包為 x64；不據此宣稱 Apple Silicon 套件打包已重新驗收。產品程式及效能量測來源未因 runner 修正改變。
