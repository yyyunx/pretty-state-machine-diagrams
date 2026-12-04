"""Shared regression entry point picked up by the existing unittest CI."""

from copy import deepcopy
from unittest import TestCase

from pretty_smd.pipeline import InputError, prepare_model
from src.model import MockConverterAdapter, ModelError
from src.renderer import render
from tests.integration.golden import StageFailure, manifest, run_case


class SharedGoldenTests(TestCase):
    def setUp(self):
        self.cases = manifest()["cases"]
        self.linear = next(case for case in self.cases if case["id"] == "linear")

    def test_explicit_mock_regressions(self):
        for case in self.cases:
            if case["status"] in ("mock-regression", "mock-diagnostic", "smd-regression"):
                with self.subTest(case=case["id"]):
                    run_case(case)

    def test_pending_cases_require_owner_and_reason(self):
        self.assertEqual(manifest()["contractStatus"], "proposal-awaiting-cross-group-confirmation")
        for case in self.cases:
            self.assertIn(case["status"], ("pending", "mock-regression", "mock-diagnostic", "smd-regression"))
            if case["status"] == "pending":
                self.assertTrue(case["owner"])
                self.assertTrue(case["reason"])
                self.assertNotIn("expectedModel", case)
                with self.subTest(case=case["id"]), self.assertRaises(AssertionError):
                    run_case(case)

    def test_fixture_pin_is_enforced(self):
        case = deepcopy(self.linear)
        case["sha256"] = "0" * 64
        with self.assertRaises(StageFailure) as error:
            run_case(case)
        self.assertEqual(error.exception.stage, "fixture")

    def test_failure_stages_are_reported(self):
        class BrokenConverter:
            def adapt(self, source):
                raise ValueError("upstream failed")

        class BrokenModel:
            def adapt(self, source):
                return {"id": "missing-regions"}

        def broken_layout(model, options):
            return {}

        def broken_renderer(model, geometry):
            return "<html/>"

        for stage, hooks in (
            ("converter", {"adapter": BrokenConverter()}),
            ("model", {"adapter": BrokenModel()}),
            ("layout", {"layout_engine": broken_layout}),
            ("renderer", {"renderer": broken_renderer}),
        ):
            with self.subTest(stage=stage), self.assertRaises(StageFailure) as error:
                run_case(self.linear, **hooks)
            self.assertEqual(error.exception.stage, stage)

    def test_svg_missing_model_content_is_a_renderer_failure(self):
        def missing_labels(model, geometry):
            return render(model, geometry).replace("待機", "")
        with self.assertRaises(StageFailure) as error:
            run_case(self.linear, renderer=missing_labels)
        self.assertEqual(error.exception.stage, "renderer")

    def test_unresolved_mock_diagnostic_and_raw_pa_blocker(self):
        with self.assertRaises(ModelError) as error:
            MockConverterAdapter().adapt({"kind": "unresolved", "operator": "seq", "sourceText": "i1 seq i2"})
        diagnostic = error.exception.diagnostics[0]
        self.assertEqual(diagnostic.code, "unresolved-semantic")
        self.assertEqual(diagnostic.path, "/operator")
        self.assertEqual(diagnostic.source_text, "i1 seq i2")
        with self.assertRaises(InputError):
            prepare_model("System = i1 . C", input_format="pa")
