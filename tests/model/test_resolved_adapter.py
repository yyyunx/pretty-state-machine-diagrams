from copy import deepcopy
import json
from pathlib import Path
from unittest import TestCase

from pretty_smd import generate
from src.model import ModelError, ResolvedModelAdapter


class ResolvedAdapterTests(TestCase):
    def test_existing_models_use_the_public_injection_seam(self):
        root = Path(__file__).resolve().parents[2]
        for name in ("basic", "nested-orthogonal", "submachine-internal"):
            with self.subTest(name=name):
                model = json.loads((root / "examples" / f"{name}.smd.json").read_text(encoding="utf-8"))
                original = deepcopy(model)
                result = generate(model, input_format="pa", adapter=ResolvedModelAdapter())
                self.assertEqual(result.model, original)
                self.assertIn("<svg", result.svg)
                self.assertEqual(model, original)
                result.model["id"] = "changed"
                self.assertEqual(model, original)

    def test_raw_pa_and_dangling_references_remain_diagnostics(self):
        for source in ("ref A", {"schemaVersion": "0.1.0-draft", "id": "m", "regions": [
            {"id": "r", "vertices": [], "transitions": [{"id": "e", "sourceId": "a", "targetId": "b"}]}
        ]}):
            with self.subTest(source=source), self.assertRaises(ModelError):
                ResolvedModelAdapter().adapt(source)
