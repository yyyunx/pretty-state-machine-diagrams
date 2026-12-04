# Phase 2 Golden Fixtures

執行 `python -m tests.integration.golden`，每組 fixture 驗證精確模型、序列化、Layout Schema／ID／錨點及 SVG 圖元與文字。

`submachine-internal-smd` 固定 PR #12 已合併的本地 SMD 案例，包含 Submachine、內部轉移、外部 self-loop、具名／匿名 Region、巢狀及跨層入口／出口連線。`anonymous-nested-smd` 在同一明確模型移除所有 displayName，驗證匿名處理。

內部轉移 ID 全域唯一且不出現在 Layout edges，SVG 必須保留 internal-transitions compartment。跨組 PA 映射仍由 manifest 的 pending 項目追蹤，本地模型回歸通過不代表跨組語意已確認。
