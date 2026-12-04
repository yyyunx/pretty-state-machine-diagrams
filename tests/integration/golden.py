"""Run explicit converter fixtures through independently diagnosed pipeline stages."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree

from jsonschema import Draft202012Validator

from src.layout.engine import LayoutOptions, layout
from src.layout.quality import evaluate, model_index
from src.model import MockConverterAdapter, ModelError, build_model, serialize_model, validate_model
from src.renderer import render
from tests.integration.test_contracts import validate_pair

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "tests" / "fixtures" / "shared"
SVG = "{http://www.w3.org/2000/svg}"


class StageFailure(AssertionError):
    def __init__(self, case, stage, cause):
        self.case, self.stage = case, stage
        super().__init__(f"{case} [{stage}]: {cause}")


def canonical_digest(value):
    """JSON-value digest independent of platform line endings and indentation."""
    return hashlib.sha256(json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def manifest():
    return read_json(FIXTURES / "manifest.json")


def _stage(case, name, operation):
    try:
        return operation()
    except Exception as error:
        raise StageFailure(case, name, error) from error


def _require(condition, message):
    if not condition:
        raise AssertionError(message)


def run_case(case, *, adapter=None, layout_engine=layout, renderer=render, output=None):
    """Adapters implement adapt(source); geometry and renderer can be supplied separately."""
    name = case["id"]
    _require(case["status"] in ("mock-regression", "mock-diagnostic", "smd-regression"),
             "Only executable regression cases can run.")

    def load():
        data = read_json(FIXTURES / case["file"])
        _require(canonical_digest(data) == case["sha256"], "Fixture changed without manifest review.")
        return data

    data = _stage(name, "fixture", load)
    source = deepcopy(data["input"])
    if case["status"] == "mock-diagnostic":
        def check_diagnostic():
            try:
                (adapter or MockConverterAdapter()).adapt(source)
            except ModelError as error:
                actual = [{"code": item.code, "path": item.path, "severity": item.severity,
                           "source_text": item.source_text} for item in error.diagnostics]
                _require(actual == data["expectedDiagnostics"], "Converter diagnostics differ.")
                return {"diagnostics": actual}
            raise AssertionError("Converter accepted an unresolved fixture.")
        return _stage(name, "converter", check_diagnostic)
    model = _stage(name, "converter", lambda: (
        source if case["status"] == "smd-regression" and adapter is None
        else (adapter or MockConverterAdapter()).adapt(source)
    ))

    def check_model():
        validate_model(model, uml=True)
        _require(model == data["expectedModel"], "Model differs from the reviewed baseline structure.")
        _require(model["schemaVersion"] == case["schemaVersion"], "Schema version differs.")
        _require(json.loads(serialize_model(model)) == model, "Model serialization loses information.")

    # Existing adapters can return drafts with missing generated IDs.
    model = _stage(name, "model", lambda: build_model(model))
    _stage(name, "model", check_model)
    original = deepcopy(model)
    geometry = _stage(name, "layout", lambda: layout_engine(model, LayoutOptions(**case["layoutOptions"])))

    def check_layout():
        Draft202012Validator(read_json(ROOT / "schemas/layout.schema.json")).validate(geometry)
        validate_pair(model, geometry)
        _require(model == original, "Layout mutated the semantic model.")
        quality = evaluate(model, geometry, original_model=original)
        for metric in ("node_overlaps", "disconnected_anchors", "broken_paths"):
            _require(quality[metric] == 0, f"{metric} must be zero, got {quality[metric]}.")
        _require(quality["semantic_preservation"], "Semantic preservation failed.")
        return quality

    quality = _stage(name, "layout", check_layout)
    svg = _stage(name, "renderer", lambda: renderer(model, geometry))

    def check_svg():
        tree = ElementTree.fromstring(svg)
        _require(tree.tag == SVG + "svg", "Output root must be SVG.")
        nodes, _, _, edges = model_index(model)
        for attribute, expected in (("data-node-id", nodes), ("data-region-id", {
            key: value for key, value in _regions(model).items() if value.get("displayName")
        }), ("data-edge-id", edges)):
            actual = {element.get(attribute) for element in tree.iter() if element.get(attribute)}
            _require(actual == set(expected), f"SVG {attribute} coverage differs.")
        visible = []
        for element in tree.iter(SVG + "text"):
            spans = element.findall(SVG + "tspan")
            visible.append("\n".join(span.text or "" for span in spans) if spans else element.text or "")
        for label in data["requiredText"]:
            _require(label in visible, f"Required label is missing: {label!r}.")
        anonymous = {key for key, vertex in nodes.items() if "displayName" not in vertex}
        anonymous.update(key for key, region in _regions(model).items() if "displayName" not in region)
        _require(not anonymous.intersection(visible), "An anonymous element exposes an internal ID.")
        for edge in tree.iter(SVG + "polyline"):
            _require(edge.get("marker-end") is not None, "Transition arrow is missing.")
        internal_ids = {item["id"] for vertex in nodes.values()
                        for item in vertex.get("internalTransitions", ())}
        _require(not internal_ids.intersection(geometry["edges"]), "Internal transition routed externally.")
        if internal_ids:
            _require(any(element.get("data-compartment") == "internal-transitions"
                         for element in tree.iter()), "Internal transition compartment missing.")
        _require(model == original, "Renderer mutated the semantic model.")

    _stage(name, "renderer", check_svg)
    if output is not None:
        directory = Path(output)
        directory.mkdir(parents=True, exist_ok=True)
        for suffix, text in (("smd.json", serialize_model(model)),
                             ("layout.json", json.dumps(geometry, ensure_ascii=False, indent=2)),
                             ("svg", svg)):
            (directory / f"{name}.{suffix}").write_bytes(text.encode("utf-8"))
    return {"model": model, "layout": geometry, "svg": svg, "quality": quality}


def _regions(model):
    result = {}
    def visit(region):
        result[region["id"]] = region
        for vertex in region["vertices"]:
            for child in vertex.get("regions", ()):
                visit(child)
    for region in model["regions"]:
        visit(region)
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "integration-output/shared")
    args = parser.parse_args()
    for case in manifest()["cases"]:
        if case["status"] == "pending":
            print(f"{case['id']}: PENDING ({case['owner']}) {case['reason']}")
            continue
        run_case(case, output=args.output)
        print(f"{case['id']}: PASS ({case['status']})")
