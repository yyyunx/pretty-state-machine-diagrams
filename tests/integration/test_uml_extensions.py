"""Model, SVG and editor contract coverage for state-owned UML elements."""

from copy import deepcopy
import json
from pathlib import Path
from unittest import TestCase
from xml.etree import ElementTree as ET

from pretty_smd import generate, render
from pretty_smd.bridge import execute_json, request_action
from src.model import MockConverterAdapter, ModelError, build_model, serialize_model, transform_model

NS = {"svg": "http://www.w3.org/2000/svg"}
FIXTURE = Path(__file__).resolve().parents[2] / "examples" / "submachine-internal.smd.json"


def vertex(model):
    return model["regions"][0]["vertices"][1]["regions"][0]["vertices"][2]


class UMLExtensionTests(TestCase):
    def setUp(self):
        self.model = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_explicit_adapter_and_round_trip(self):
        resolved = deepcopy(vertex(self.model))
        del resolved["id"]
        del resolved["internalTransitions"][0]["id"]
        adapted = transform_model(
            {"kind": "resolvedBehavior", "regions": [{"body": [resolved]}]}, MockConverterAdapter()
        )
        state = adapted["regions"][0]["vertices"][0]
        self.assertEqual(state["submachine"], resolved["submachine"])
        self.assertEqual(state["internalTransitions"][0]["id"], "internal-transition-1")
        self.assertEqual(json.loads(serialize_model(adapted)), adapted)
        with self.assertRaisesRegex(ModelError, "unresolved-semantic"):
            transform_model({"kind": "ref", "sourceText": "ref Motor"}, MockConverterAdapter())

    def test_schema_rejects_invalid_ownership_and_duplicate_id(self):
        for key, value in (("submachine", None), ("regions", [])):
            invalid = deepcopy(self.model)
            if value is None:
                del vertex(invalid)[key]
            else:
                vertex(invalid)[key] = value
            with self.subTest(key=key), self.assertRaises(ModelError):
                build_model(invalid)
        internal = vertex(self.model)["internalTransitions"][0]
        internal["id"] = "restart"
        with self.assertRaisesRegex(ModelError, "duplicate-id"):
            build_model(self.model)
        internal["id"] = "sample"
        internal["targetId"] = "controller"
        with self.assertRaisesRegex(ModelError, "unknown-field"):
            build_model(self.model)

    def test_internal_compartment_versus_external_self_loop(self):
        scene = generate(self.model)
        svg = ET.fromstring(scene.svg)
        compartment = svg.find(".//svg:g[@data-compartment='internal-transitions']", NS)
        self.assertEqual("".join(compartment.itertext()).strip(), "sample(period) [資料有效 && ready] / record()")
        self.assertEqual(len(scene.layout["edges"]), 7)
        self.assertNotIn("sample", scene.layout["edges"])
        self.assertGreater(len(scene.layout["edges"]["restart"]["points"]), 2)
        self.assertEqual(scene.quality["disconnected_anchors"], 0)
        self.assertEqual(scene.quality["edge_node_intersections"], 0)
        self.assertIn("控制 Control: Motor controller", scene.svg)
        self.assertNotIn("motor-controller-v1", scene.svg)
        visible_text = "".join(svg.itertext())
        self.assertNotIn("anonymous-monitor", visible_text)
        self.assertNotIn("control-region", visible_text)

    def test_anonymous_state_keeps_explicit_machine_name(self):
        del vertex(self.model)["displayName"]
        scene = generate(self.model)
        self.assertIn(": Motor controller", scene.svg)
        del vertex(self.model)["submachine"]["displayName"]
        scene = generate(self.model)
        self.assertNotIn("labelBounds", scene.layout["nodes"]["controller"])
        self.assertNotIn("motor-controller-v1", scene.svg)

    def test_teacher_svg_external_layout_and_browser_bridge(self):
        scene = generate(self.model)
        external = render(scene.model, scene.layout, teacher=True)
        self.assertEqual(external, generate(self.model, teacher=True).svg)
        response = json.loads(execute_json("render", json.dumps({"source": serialize_model(scene.model), "layout": scene.layout})))
        self.assertEqual(response["status"], 200)
        self.assertEqual(response["body"]["svg"], external)
        svg = ET.fromstring(external)
        self.assertFalse(any("tabindex" in element.attrib for element in svg.iter()))
        colors = {element.get(attr) for element in svg.iter() for attr in ("fill", "stroke") if attr in element.attrib}
        self.assertEqual(colors, {"#000", "white", "none"})
        x, y, w, h = svg.attrib["viewBox"].split()
        background = svg.find("svg:rect", NS)
        self.assertEqual([background.get(k) for k in ("x", "y", "width", "height")], [x, y, w, h])

    def test_edit_by_transaction_preserves_separate_edge_sets(self):
        scene = generate(self.model)
        internal = deepcopy(vertex(self.model)["internalTransitions"])
        internal[0]["guard"] = "updated"
        result = request_action("transaction", {
            "source": serialize_model(scene.model), "layout": scene.layout, "locked": {},
            "operations": [{"type": "properties", "id": "controller", "patch": {
                "submachine": {"id": "motor-v2", "displayName": "Motor v2"}, "internalTransitions": internal,
            }}],
        })
        self.assertIn("Motor v2", result["svg"])
        self.assertIn("[updated]", result["svg"])
        self.assertEqual(set(result["layout"]["edges"]), set(scene.layout["edges"]))
        self.assertEqual(vertex(scene.model)["submachine"]["id"], "motor-controller-v1")
