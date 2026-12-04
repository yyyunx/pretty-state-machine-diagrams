from copy import deepcopy
import json
from pathlib import Path
from unittest import TestCase

from pretty_smd import generate
from src.model import build_model, validate_model
from src.renderer import RenderError, render


class UMLContextTests(TestCase):
    def test_initial_incoming_and_root_connection_point_are_warnings(self):
        model = build_model({"regions": [{"vertices": [
            {"id": "i", "kind": "pseudostate", "pseudostateKind": "initial"},
            {"id": "e", "kind": "pseudostate", "pseudostateKind": "entryPoint"},
            {"id": "s", "kind": "state"}],
            "transitions": [{"sourceId": "s", "targetId": "i"}]}]})
        notes = validate_model(model, uml=True)
        self.assertEqual({note.code for note in notes},
                         {"uml-initial-incoming-context", "uml-boundary-owner-context"})
        self.assertTrue(all(note.severity == "warning" for note in notes))

    def test_submachine_reference_names_are_consistent_without_inventing_names(self):
        model = build_model({"regions": [{"vertices": [
            {"id": "a", "kind": "submachine", "submachine": {"id": "external", "displayName": "A"}},
            {"id": "b", "kind": "submachine", "submachine": {"id": "external", "displayName": "B"}}],
            "transitions": []}]})
        before = deepcopy(model)
        self.assertEqual(validate_model(model, uml=True)[0].code, "uml-submachine-name-conflict")
        self.assertEqual(model, before)
        model["regions"][0]["vertices"][1]["submachine"]["displayName"] = "A"
        self.assertEqual(validate_model(model, uml=True), ())

    def test_external_boundary_geometry_is_checked_in_regular_and_teacher_svg(self):
        root = Path(__file__).resolve().parents[2]
        model = json.loads((root / "examples/submachine-internal.smd.json").read_text(encoding="utf-8"))
        scene = generate(model)
        for teacher in (False, True):
            self.assertIn("<svg", render(model, scene.layout, teacher=teacher, strict_boundary=True))
            invalid = deepcopy(scene.layout)
            invalid["nodes"]["entry"]["bounds"]["x"] += 40
            with self.assertRaisesRegex(RenderError, "disconnected from owner"):
                render(model, invalid, teacher=teacher, strict_boundary=True)
            self.assertIn("<svg", render(model, invalid, teacher=teacher))
