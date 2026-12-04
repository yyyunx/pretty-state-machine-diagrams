"""Three fixed, small model revisions comparing full and incremental layout."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
from statistics import median
from time import perf_counter

from pretty_smd import generate, update_model
from pretty_smd.benchmark import cases


def translate(value):
    if isinstance(value, dict):
        if "x" in value and "y" in value:
            value["x"] += 100
            value["y"] += 80
        for item in value.values():
            translate(item)
    elif isinstance(value, list):
        for item in value:
            translate(item)


def compare():
    records = []
    for name, model in cases():
        if name not in ("linear", "nested", "orthogonal"):
            continue
        original = generate(model)
        saved = deepcopy(original.layout)
        translate(saved)
        changed = deepcopy(model)
        pending = list(changed["regions"])
        leaves = []
        while pending:
            region = pending.pop()
            for vertex in region["vertices"]:
                pending.extend(vertex.get("regions", ()))
                if vertex["kind"] == "state":
                    leaves.append(vertex)
        leaves[0]["displayName"] = "Edited"
        lock_id = next(iter(saved["nodes"]))
        locked = {lock_id:{axis:saved["nodes"][lock_id]["bounds"][axis] for axis in ("x","y")}}
        full_times, local_times = [], []
        for _ in range(3):
            started = perf_counter()
            full = generate(changed)
            full_times.append((perf_counter()-started)*1000)
            started = perf_counter()
            local = update_model(model, saved, changed, locked=locked)
            local_times.append((perf_counter()-started)*1000)
        displacement = sum(
            ((part["bounds"]["x"]-saved["nodes"][key]["bounds"]["x"])**2+
             (part["bounds"]["y"]-saved["nodes"][key]["bounds"]["y"])**2)**.5
            for key, part in full.layout["nodes"].items()
        )
        quality_keys = ("node_overlaps","disconnected_anchors","edge_node_intersections","broken_paths")
        records.append({"case":name,"scenario":"rename one state in a saved layout translated by (100,80)",
            "full_median_ms":round(median(full_times),3),"incremental_median_ms":round(median(local_times),3),
            "full_node_displacement":round(displacement,3),
            "incremental_node_displacement":local["edit"]["node_displacement"],
            "affected_edges":local["edit"]["affected"],"total_edges":len(saved["edges"]),
            "fallback":local["edit"]["fallback"],"locked_id":lock_id,
            "full_quality":{key:full.quality[key] for key in quality_keys},
            "incremental_quality":{key:local["quality"][key] for key in quality_keys}})
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=Path("integration-output/incremental-comparison.json"))
    args = parser.parse_args()
    records = compare()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(records,indent=2))
