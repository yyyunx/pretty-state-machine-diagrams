from copy import deepcopy
import json
from unittest import TestCase
from unittest.mock import patch

from pretty_smd import generate, update_model
from pretty_smd.bridge import request_action
from src.layout.engine import LayoutError


def scene():
    return generate({"schemaVersion":"0.1.0-draft","id":"m","regions":[{"id":"r","vertices":[
        {"id":"a","kind":"state","displayName":"A"},{"id":"b","kind":"state","displayName":"B"}],
        "transitions":[{"id":"e","sourceId":"a","targetId":"b"}]}]})


class IncrementalModelTests(TestCase):
    def test_local_change_keeps_locks_geometry_and_inputs(self):
        original = scene()
        before = deepcopy(original.layout)
        changed = deepcopy(original.model)
        changed["regions"][0]["vertices"][1]["displayName"] = "C"
        bounds = original.layout["nodes"]["a"]["bounds"]
        result = update_model(original.model, original.layout, changed,
                              locked={"a": {"x": bounds["x"], "y": bounds["y"]}})
        self.assertFalse(result["edit"]["fullLayout"])
        self.assertEqual(result["edit"]["node_displacement"], 0)
        self.assertEqual(result["layout"]["nodes"]["a"], original.layout["nodes"]["a"])
        self.assertEqual(original.layout, before)
        self.assertEqual(original.model["regions"][0]["vertices"][1]["displayName"], "B")
        self.assertEqual(result["edit"]["strategy"], "rename-only")
        self.assertEqual(result["edit"]["affected"], 0)
        self.assertEqual(result["layout"]["edges"], original.layout["edges"])
        self.assertEqual(result["provenance"], {})
        self.assertEqual(result["created"], [])

    def test_rename_that_needs_growth_uses_existing_transaction(self):
        original = scene()
        changed = deepcopy(original.model)
        changed["regions"][0]["vertices"][1]["displayName"] = "A much longer state name requiring a wider box"
        result = update_model(original.model, original.layout, changed)
        self.assertNotEqual(result["edit"].get("strategy"), "rename-only")
        self.assertGreater(result["layout"]["nodes"]["b"]["bounds"]["width"],
                           original.layout["nodes"]["b"]["bounds"]["width"])

    def test_rename_does_not_swallow_other_semantic_changes(self):
        original = scene()
        changed = deepcopy(original.model)
        changed["regions"][0]["vertices"][1]["displayName"] = "C"
        changed["regions"][0]["transitions"][0]["effect"] = "work()"
        result = update_model(original.model, original.layout, changed)
        self.assertNotEqual(result["edit"].get("strategy"), "rename-only")
        self.assertIn("work()", result["svg"])

    def test_fallback_is_explicit_and_never_ignores_locks(self):
        original = scene()
        with patch("pretty_smd.incremental.transaction", side_effect=LayoutError("local routing failed")):
            result = update_model(original.model, original.layout, original.model)
            self.assertTrue(result["edit"]["fallback"])
            with self.assertRaises(LayoutError):
                update_model(original.model, original.layout, original.model,
                             locked={"a":{key:original.layout["nodes"]["a"]["bounds"][key] for key in ("x","y")}})

    def test_invalid_new_model_is_not_hidden_by_fallback(self):
        original = scene()
        invalid = deepcopy(original.model)
        invalid["regions"][0]["transitions"][0]["targetId"] = "missing"
        with self.assertRaises(ValueError):
            update_model(original.model, original.layout, invalid)

    def test_bridge_uses_the_same_operation(self):
        original = scene()
        result = request_action("incremental", {"source":json.dumps(original.model),
            "previousModel":original.model,"layout":original.layout,"locked":{}})
        self.assertEqual(result["model"],original.model)
        self.assertFalse(result["edit"]["fallback"])
