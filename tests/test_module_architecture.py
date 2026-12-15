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
        self.assertNotIn("claim_verification_status", properties)
        claim_schema = json.loads(
            (ROOT / "schemas/si_claim_event.schema.json").read_text(encoding="utf-8")
        )
        claim_properties = claim_schema["properties"]
        self.assertIn("claim_verification_status", claim_properties)
        self.assertNotIn("verification_status", claim_properties)
        self.assertEqual(
            claim_properties["claim_verification_status"]["enum"],
            ["VERIFIED", "CORROBORATED", "REPORTED", "UNVERIFIED", "DISPUTED", "DENIED", "RETRACTED_CORRECTED", "EXPIRED"],
        )

    def test_si_claim_event_schema_covers_required_si_record_contract(self):
        schema = json.loads(
            (ROOT / "schemas/si_claim_event.schema.json").read_text(encoding="utf-8")
        )
        required = set(schema["required"])
        expected = {
            "event_category", "transmission_channel", "publisher", "source_reference",
            "expected_direction", "direction_rationale", "materiality",
            "materiality_rationale", "qualitative_confidence", "limitations",
            "next_verification_step", "next_verification_source", "review_at",
            "reaction_windows", "correction_history",
        }
        self.assertTrue(expected.issubset(required), f"Missing required SI fields: {expected - required}")
        props = schema["properties"]
        self.assertEqual(
            props["claim_verification_status"]["enum"],
            ["VERIFIED", "CORROBORATED", "REPORTED", "UNVERIFIED", "DISPUTED", "DENIED", "RETRACTED_CORRECTED", "EXPIRED"],
        )
        self.assertNotIn("verification_status", props)
        self.assertIn("data_provenance", props["reaction_windows"]["items"]["properties"])
        self.assertIn("confounders", props["reaction_windows"]["items"]["properties"])
        self.assertIn("timezone", required)
        self.assertEqual(props["published_at"]["format"], "date-time")

    def test_new_output_contracts_are_referenced_and_have_shared_envelope(self):
        interfaces = (ROOT / "docs/MODULE_INTERFACES.md").read_text(encoding="utf-8")
        for filename in ("si_output.schema.json", "mrd_output.schema.json", "cie_output.schema.json"):
            self.assertIn(filename, interfaces)
            schema = json.loads((ROOT / "schemas" / filename).read_text(encoding="utf-8"))
            required = set(schema["required"])
            self.assertTrue({"module", "status", "as_of", "output_version", "calculation_version", "data_lineage", "quality_flags", "payload", "field_status"}.issubset(required))

    def test_si_sentiment_item_schema_and_omo_output_are_registered(self):
        item_schema = json.loads((ROOT / "schemas/si_sentiment_item.schema.json").read_text(encoding="utf-8"))
        self.assertTrue({"relevance", "annotation_confidence", "content_integrity", "q_weight", "rubric_version"}.issubset(set(item_schema["required"])))
        mrd_schema = json.loads((ROOT / "schemas/mrd_output.schema.json").read_text(encoding="utf-8"))
        self.assertIn("omo", mrd_schema["properties"]["payload"]["required"])
        self.assertIn("net_impulse", mrd_schema["properties"]["payload"]["properties"]["omo"]["required"])

    def test_si_q_weight_fixture_matches_component_product(self):
        items = json.loads((ROOT / "tests/fixtures/si_sentiment_items.sample.json").read_text(encoding="utf-8"))
        for item in items:
            expected = item["relevance"] * item["annotation_confidence"] * item["content_integrity"]
            self.assertAlmostEqual(item["q_weight"], expected, places=12)

    def test_si_timezone_and_sentiment_weight_rubric_are_canonical(self):
        schema = json.loads((ROOT / "schemas/si_claim_event.schema.json").read_text(encoding="utf-8"))
        self.assertIn("timezone", schema["required"])
        si = (ROOT / "modules/SI_SENTIMENT_RUMOR_INTELLIGENCE.md").read_text(encoding="utf-8")
        self.assertIn("q(j)=relevance×annotation_confidence×content_integrity", si)

    def test_mrd_omo_and_cie_default_calculation_policies_are_documented(self):
        mrd = (ROOT / "modules/MRD_MACRO_RISK_DASHBOARD.md").read_text(encoding="utf-8")
        cie = (ROOT / "modules/CIE_CHART_INTELLIGENCE_ENGINE.md").read_text(encoding="utf-8")
        self.assertIn("OMO_net_impulse_t = OMO_injection_t - OMO_withdrawal_t - OMO_maturity_t", mrd)
        self.assertIn("consecutive exchange sessions", cie)
        self.assertIn("POC_TIE", cie)

    def test_interface_contract_references_both_record_schemas(self):
        interfaces = (ROOT / "docs/MODULE_INTERFACES.md").read_text(encoding="utf-8")
        self.assertIn("market_observation.schema.json", interfaces)
        self.assertIn("si_claim_event.schema.json", interfaces)
        self.assertIn("Market Breadth", interfaces)
        self.assertIn("Technical Breadth", interfaces)

    def test_si_and_test_case_headings_are_sequential(self):
        import re
        si = (ROOT / "modules/SI_SENTIMENT_RUMOR_INTELLIGENCE.md").read_text(encoding="utf-8")
        si_numbers = [int(n) for n in re.findall(r"^## (\d+)\.", si, flags=re.M)]
        self.assertEqual(si_numbers, list(range(1, 14)))
        cases = (ROOT / "tests/TEST_CASES.md").read_text(encoding="utf-8")
        case_numbers = [int(n) for n in re.findall(r"^## (\d+)\.", cases, flags=re.M)]
        self.assertEqual(case_numbers, list(range(1, 10)))

    def test_market_and_technical_breadth_have_distinct_owners(self):
        mrd = (ROOT / "modules/MRD_MACRO_RISK_DASHBOARD.md").read_text(encoding="utf-8")
        cie = (ROOT / "modules/CIE_CHART_INTELLIGENCE_ENGINE.md").read_text(encoding="utf-8")
        dictionary = (ROOT / "docs/DATA_DICTIONARY.md").read_text(encoding="utf-8")
        self.assertIn("Market Breadth", mrd)
        self.assertIn("sole calculation owner for **Market Breadth**", cie)
        self.assertIn("Technical Breadth", cie)
        self.assertIn("Market Breadth", dictionary)
        self.assertIn("Technical Breadth", dictionary)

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


    def test_module_headers_match_canonical_dependency_graph(self):
        expected = {
            "SI": {"PM-05", "PM-06", "PM-09"},
            "MRD": {"PM-06", "PM-09", "SI"},
            "CIE": {"PM-03", "PM-05", "PM-06", "PM-09"},
            "ESI": {"PM-02", "PM-03", "PM-05", "PM-06", "PM-08", "PM-09", "SI", "MRD", "CIE"},
            "BFI": {"PM-02", "PM-05", "PM-06", "PM-08", "PM-09", "ESI", "CIE", "MRD"},
        }
        paths = {
            "SI": "modules/SI_SENTIMENT_RUMOR_INTELLIGENCE.md",
            "MRD": "modules/MRD_MACRO_RISK_DASHBOARD.md",
            "CIE": "modules/CIE_CHART_INTELLIGENCE_ENGINE.md",
            "ESI": "modules/ESI_EARLY_SIGNAL_INTELLIGENCE.md",
            "BFI": "modules/BFI_BOTTOM_FISHING_INTELLIGENCE.md",
        }
        import re
        for module, path in paths.items():
            content = (ROOT / path).read_text(encoding="utf-8")
            match = re.search(r"Direct dependencies:\*\*([^\n]+)", content)
            self.assertIsNotNone(match, f"{module} must declare Direct dependencies")
            declared = set(re.findall(r"\b(?:PM-\d{2}|SI|MRD|CIE|ESI|BFI)\b", match.group(1)))
            self.assertEqual(expected[module], declared, f"{module} header differs from canonical contract")
            self.assertEqual(expected[module], set(self.graph[module]), f"{module} graph contract differs")

    def test_interface_registry_does_not_list_bfi_downstream_modules_as_inputs(self):
        interfaces = (ROOT / "docs/MODULE_INTERFACES.md").read_text(encoding="utf-8")
        bfi_rows = [line for line in interfaces.splitlines() if line.startswith("| BFI |")]
        self.assertTrue(bfi_rows)
        for row in bfi_rows:
            required_inputs = row.split("|")[2]
            self.assertNotIn("PM-01", required_inputs)
            self.assertNotIn("PM-07", required_inputs)


    def test_canonical_interface_registry_matches_dependency_graph(self):
        interfaces = (ROOT / "docs/MODULE_INTERFACES.md").read_text(encoding="utf-8")
        canonical = interfaces.split("## 6. Canonical interface contracts", 1)[1]
        expected = {
            "SI": {"PM-09", "PM-05", "PM-06"},
            "MRD": {"PM-09", "PM-06", "SI"},
            "CIE": {"PM-09", "PM-03", "PM-05", "PM-06"},
            "ESI": {"PM-09", "PM-02", "PM-03", "PM-05", "PM-06", "PM-08", "SI", "MRD", "CIE"},
            "BFI": {"PM-02", "PM-05", "PM-06", "PM-08", "PM-09", "ESI", "CIE", "MRD"},
        }
        import re
        for module, required in expected.items():
            rows = [line for line in canonical.splitlines() if line.startswith(f"| {module} |")]
            self.assertEqual(1, len(rows), f"Expected one canonical interface row for {module}")
            direct_dependencies = rows[0].split("|")[4]
            declared = set(re.findall(r"\b(?:PM-\d{2}|SI|MRD|CIE|ESI|BFI)\b", direct_dependencies))
            self.assertEqual(required, declared, f"{module} interface registry differs from approved contract")
            self.assertEqual(required, set(self.graph[module]), f"{module} graph differs from interface registry")



if __name__ == "__main__":
    unittest.main(verbosity=2)
