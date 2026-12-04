# Model Revision 的增量排版

Issue #20。既有 edit_layout 已支援節點移動、鎖定、incident／新遮擋邊重路由及失敗時擴大 reroute。Visual Editor transaction 也已支援 Model replacement。因此新入口重用這些機制，讓 SDK 或 Worker 的模型更新可保留儲存座標。

```python
from pretty_smd import update_model

result = update_model(previous_model, previous_layout, updated_model, locked=locked)
print(result["edit"])
```

JSON Bridge／Worker／本機 HTTP 可用 `incremental` action，傳入 source（新 Model JSON 字串）、previousModel、layout、locked 與 options。回傳和既有 transaction 相同的 model、layout、svg、quality，另記錄總時間、節點位移及 fallback。

先驗證舊場景、鎖定位置與新模型，再做局部 transaction。局部失敗時，只有沒有鎖定的模型可回退完整排版；語意錯誤會直接回報。allow_fallback=False 可禁止回退。原始 Model／Layout 不被修改，既有 Workspace 與 Undo／Redo 可繼續保存回傳的場景。

`python -m scripts.compare_incremental` 執行三個固定小模型、每種方式三次，產生 JSON。場景為已保存且整體平移的座標，修改一個 State 名稱。完整 generate 使用原本自動排版，增量更新使用已保存座標與一個鎖定節點。比較中位數時間、總位移、受影響邊及四項品質計數；完整排版原有 API 不接受 saved locks。

這個改善的用途是保留人工版面，不保證每個小模型都更快。比較原始資料應連同執行環境與 commit 審查。未確認的 PA 語意仍由原有 Model Validator／Adapter 處理。

本次 Windows／Python 3.13 的小型比較中，增量更新較慢，但保存版面位移為 0，鎖定位置保留，四項重大品質計數皆為 0。完整排版總位移分別約 512、1665、1409 SVG 單位。

| 模型 | 完整排版中位數 ms | 增量中位數 ms | 局部影響邊／全部邊 |
| --- | ---: | ---: | ---: |
| linear | 18.879 | 76.530 | 2／3 |
| nested | 68.995 | 153.998 | 3／12 |
| orthogonal | 71.163 | 145.428 | 2／10 |

[固定比較原始結果](../benchmarks/phase2/incremental-comparison.json)。此結果支持保留位置的選用入口，速度改善留待有需要時再評估。

## 名稱更新的窄範圍改善

僅葉 State 的 `displayName` 改變時，先確認其餘模型完全相同、原框能容納新文字，再以既有座標執行完整場景驗證，保留全部路徑與鎖定位置。回傳 `edit.strategy="rename-only"`、`affected=0`。文字太長、碰撞、行為／端點／階層等變更均回到原 transaction，不使用這條捷徑。原始資料與警告保留。

首次同機重跑三個固定案例，更新中位數由 26.278／83.952／66.958 ms 降至 16.620／48.777／44.379 ms；仍比該輪完整自動排版慢，但保存位移皆為 0。最終補回 `provenance` 與 `created` 回應欄位，第二輪時間、來源 SHA 與第一輪資料一併保留。這是特定改名情境的成果，不能推論所有局部編輯都較快。[完整環境與前後資料](../benchmarks/competitive/REPORT.md)
