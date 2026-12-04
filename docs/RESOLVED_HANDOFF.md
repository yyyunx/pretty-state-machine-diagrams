# 明確模型的 Adapter 接縫

Issue #15 的本地技術接縫沿用既有 SMD Schema。上游已明確提供 SMD 模型時，可用下列呼叫驗證完整管線。

```python
import json
from pathlib import Path
from pretty_smd import generate
from src.model import ResolvedModelAdapter

model = json.loads(Path("examples/submachine-internal.smd.json").read_text(encoding="utf-8"))
result = generate(model, input_format="pa", adapter=ResolvedModelAdapter())
Path("diagram.svg").write_bytes(result.svg.encode("utf-8"))
```

`ResolvedModelAdapter` 只接受明確 SMD draft，配置缺省 ID、驗證 Schema 與引用並複製資料。模型中的外部 Submachine 參照保留給呼叫端解析。一般 PA 文字與未決 ref 維持診斷。

可重跑的線性、守衛分支、巢狀正交案例仍在 shared manifest，Submachine／內部轉移在 examples/submachine-internal.smd.json。以 `python -m unittest tests.model.test_resolved_adapter -v` 驗證新接縫，並用 `python -m tests.integration.golden` 跑共同回歸。

跨組 Grammar、來源位置與欄位映射仍須回覆 Q-yyyunx-4ec9e632c0。Issue #15 保持開啟直到取得本人確認。[共同契約提案](SHARED_CONTRACT.md)
