# Base Repository 開發流程

1. 維護者在 GitHub Settings → Collaborators 邀請其他組的實際帳號，成員接受邀請後使用自己的身分作業。一般開發者授予 Write，管理權限由維護者持有。
2. Clone Group F repository，讀取 README、AGENTS.md、docs 與 schemas。安裝開發依賴及專案指定的 groupctl，執行 doctor。
3. 用自己的 GitHub login 執行 `groupctl join --person YOUR_LOGIN --topic coordination`。既有身分使用 `join --resume`。先執行 inbox／context，發布分工及介面問題。
4. 個人協作事件保留於 `people/YOUR_LOGIN/coordination`。其他成員透過 `groupctl sync`／`inbox` 讀取遠端事件。僅含日常事件的分支可持續保留。
5. 程式或文件工作從最新 `origin/main` 建立自己的 `feature/組別-主題`。先確認責任範圍，測試後 Push，開 PR 至 main。PR 附測試 commit、命令、結果、groupctl 事件及相容性說明。
6. 共用 Schema、Mock、契約與跨模組介面變更，先在 groupctl 取得受影響成員共識，再在 PR 附契約測試與下游影響。原始 PA 語意疑義保留問題及來源。
7. main 要求分支保持最新、必要 CI 全通過、至少一位其他成員核准及討論解決。管理員同樣受規則限制。以 Merge Commit 保留歷史。
8. 合併後由維護者核對 main CI、Pages deploy 與公開站驗收，以合併後 SHA 執行 `groupctl test main`，再準備 FINAL Candidate。候選報告、SHA 與測試證據須相符，最後由人類確認。

main 禁止直接 Push、Force Push 和刪除。groupctl 若產生需要提交的候選或證據檔案，也須透過 PR 納入受保護 main。正式 FINAL 確認由實際操作的人類完成。

[完整協作命令](COLLABORATION.md) · [共同介面](INTERFACE.md)

可立即接入的明確 SMD 範例見 [Resolved Handoff](RESOLVED_HANDOFF.md)，共同回歸執行 `python -m tests.integration.golden`。來源 UI 先用明確標記的 [Mock Source Map](MOCK_SOURCE_MAPPING.md)；不可將它當成 R/S 已確認的 source span。UML／增量修改需保留原生、Browser 與 Teacher SVG 測試。[本輪架構與比較證據](FINAL_ACCEPTANCE.md#competitive-base-評估)
