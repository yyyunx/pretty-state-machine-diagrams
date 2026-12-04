"""Reproduce all fixed F cases; compare an archived baseline with this checkout.

No external repository code is executed by this command. D/E require the separate
reviewed browser harness. Timings include validation and are not cross-language rankings.
"""
import argparse
import json
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
from time import perf_counter


def worker(output):
    from pretty_smd import generate
    from pretty_smd.benchmark import cases
    from src.renderer import render
    from scripts.compare_incremental import compare
    records = []
    all_cases = list(cases())
    all_cases.append(("submachine-internal", json.loads(Path("examples/submachine-internal.smd.json").read_text(encoding="utf-8"))))
    output.mkdir(parents=True, exist_ok=True)
    for name, model in all_cases:
        times, render_times = [], []
        for _ in range(3):
            started = perf_counter()
            result = generate(model)
            times.append((perf_counter()-started)*1000)
            started = perf_counter()
            svg = render(result.model, result.layout)
            render_times.append((perf_counter()-started)*1000)
        (output/(name+".svg")).write_text(svg, encoding="utf-8")
        (output/(name+".json")).write_text(json.dumps({"model":result.model,"layout":result.layout}), encoding="utf-8")
        records.append({"case":name,"generate_median_ms":round(median(times),3),
                        "render_median_ms":round(median(render_times),3),
                        "svg_bytes":len(svg.encode("utf-8")),"quality":result.quality})
    return {"python":platform.python_version(),"platform":platform.platform(),
            "repetitions":3,"cases":records,"incremental":compare()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--output", type=Path, default=Path("integration-output/competitive/reproduction"))
    parser.add_argument("--worker", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    if args.worker:
        result = worker(output)
        (output/"results.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
        return
    roots = {"after":Path(__file__).resolve().parents[1]}
    if args.baseline:
        roots = {"before":args.baseline.resolve(), **roots}
    script = str(Path(__file__).resolve())
    for name, root in roots.items():
        env = dict(os.environ, PYTHONPATH=str(root))
        subprocess.run([sys.executable, script, "--worker", "--output", str(output/name)],
                       cwd=root, env=env, check=True)
    print(output)


if __name__ == "__main__":
    main()
