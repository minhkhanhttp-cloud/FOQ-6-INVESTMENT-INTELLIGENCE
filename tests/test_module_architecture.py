"""Regression tests for FOQ-6 module dependency and cross-module contracts."""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class ModuleArchitectureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = json.loads(
            (ROOT / "docs/module_dependency_graph.json").read_text(encoding="utf-8")
        )["dependencies"]

    def test_dependency_graph_is_acyclic(self):
        visiting = set()
        visited = set()

        def visit(node):
            if node in visiting:
                raise AssertionError(f"dependency cycle detected at {node}")
            if node in visited:
                return
            visiting.add(node)
            for dependency in self.graph.get(node, []):
                self.assertIn(dependency, self.graph, f"unknown dependency: {dependency}")
                visit(dependency)
            visiting.remove(node)
            visited.add(node)

        for module in self.graph:
            visit(module)

    def test_portfolio_module_consumes_integration_and_bfi_without_feedback(self):
        self.assertIn("PM-01", self.graph["PM-07"])
        self.assertIn("BFI", self.graph["PM-07"])
        self.assertNotIn("PM-07", self.graph["BFI"])
        self.assertNotIn("PM-01", self.graph["BFI"])

    def test_forbidden_feedback_edges_are_absent(self):
        forbidden = {
            "SI": {"MRD", "CIE", "ESI", "BFI"},
            "MRD": {"CIE", "PM-05", "ESI", "BFI"},
            "CIE": {"MRD", "SI", "ESI", "BFI"},
            "ESI": {"BFI", "PM-01"},
            "BFI": {"PM-07", "PM-01"},
        }
        for module, dependencies in forbidden.items():
            self.assertTrue(
                forbidden[module].isdisjoint(self.graph[module]),
                f"{module} has forbidden dependency: "
                f"{forbidden[module].intersection(self.graph[module])}",
            )

    def test_si_data_and_claim_verification_are_separate(self):
        schema = json.loads(
            (ROOT / "schemas/market_observation.schema.json").read_text(encoding="utf-8")
        )
        properties = schema["properties"]
        self.assertIn("verification_status", properties)
        self.assertIn("claim_verification_status", properties)
        self.assertNotEqual(
            properties["verification_status"]["enum"],
            properties["claim_verification_status"]["enum"],
        )

    def test_cie_volume_basis_and_single_owner_are_documented(self):
        cie = (ROOT / "modules/CIE_CHART_INTELLIGENCE_ENGINE.md").read_text(encoding="utf-8")
        pm03 = (ROOT / "modules/PM-03_TECHNICAL_INTELLIGENCE.md").read_text(encoding="utf-8")
        self.assertIn("matched volume", cie.lower())
        self.assertIn("sole calculation owner", cie.lower())
        self.assertIn("must not independently recalculate", pm03.lower())

    def test_bfi_transition_is_explicit(self):
        bfi = (ROOT / "modules/BFI_BOTTOM_FISHING_INTELLIGENCE.md").read_text(encoding="utf-8")
        self.assertIn("SETUP_DEVELOPING", bfi)
        self.assertIn("QUALIFIED_SETUP", bfi)
        self.assertIn("early-warning state alone is never enough", bfi)

    def test_ex_vingroup_formula_is_explicitly_normalized(self):
        mrd = (ROOT / "modules/MRD_MACRO_RISK_DASHBOARD.md").read_text(encoding="utf-8")
        audit = (ROOT / "docs/CONSISTENCY_AUDIT.md").read_text(encoding="utf-8")
        self.assertIn("re-normalizes", mrd.lower())
        self.assertIn("w_{i,t-1}r_{i,t}", audit)


if __name__ == "__main__":
    unittest.main(verbosity=2)
