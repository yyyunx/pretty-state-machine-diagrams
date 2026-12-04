# Phase 2 Converter 查核

Issue #16 仍為 External Blocker。查核日期 2026-12-04。

- R main 固定於 `eaf139ff191d1302ba9945760e67990fcebbb18f`。已有 lexer、parser、semantic analyzer、generator、converter 及 application workflow。docs/grammar.md 明確標示 provisional，正式課程 Grammar 與 target semantics 待確認。IR 的 interaction、sequence、alternative、parallel 仍需來源組別提供到 State／Region／transition 的已核定映射及具名／匿名、行為、Submachine 樣本。
- S 指定網址 `shining-cloud929/process-algebra-converter` 在本次 git clone 仍回 repository not found，需有效網址或存取權。
- R 的本機測試執行遭自動安全審核拒絕，原因是安裝與執行外部 repository 程式可能存取本機環境。本報告只主張原始碼查核，沒有宣稱測試或正式端到端成功。

現有 `ConverterAdapter.adapt(source)` 接縫保持可注入。`UnavailableConverterAdapter(provider, reason)` 透過同一 ModelError／Bridge 回報 `external-converter-blocked`、原始文字與阻塞原因，HTTP 422 且不產生 SVG。來源正式交付後替換成真實 Adapter。

```python
from pretty_smd import generate
from src.model.external import UnavailableConverterAdapter

adapter = UnavailableConverterAdapter("R", "Awaiting confirmed hierarchical SMD export.")
generate("System = i1 . C", input_format="pa", adapter=adapter)
```

下一個交付需要 R/S 的固定版本、執行依賴、正式 Grammar 識別與三組已確認輸入輸出，見 [共同契約](SHARED_CONTRACT.md)。本人確認與 External Blocker 解決前保持 Issue #16 開啟。
