import json
from unittest import TestCase

from pretty_smd import generate
from pretty_smd.bridge import execute_json
from src.model import ModelError
from src.model.external import UnavailableConverterAdapter


class ExternalConverterTests(TestCase):
    def test_sdk_preserves_external_blocker_and_source(self):
        adapter = UnavailableConverterAdapter("R", "Confirmed UML hierarchy export is missing.")
        with self.assertRaises(ModelError) as error:
            generate("System = i1 . C", input_format="pa", adapter=adapter)
        item = error.exception.diagnostics[0]
        self.assertEqual(item.code, "external-converter-blocked")
        self.assertEqual(item.source_text, "System = i1 . C")
        self.assertEqual(item.path, "")

    def test_bridge_surfaces_structured_diagnostic(self):
        result = json.loads(execute_json("generate", json.dumps({
            "source": "System = i1 . C", "format": "pa",
        }), adapter=UnavailableConverterAdapter("S", "Repository unavailable.")))
        self.assertEqual(result["status"], 422)
        self.assertEqual(result["body"]["diagnostics"][0]["code"], "external-converter-blocked")
        self.assertNotIn("svg", result["body"])
