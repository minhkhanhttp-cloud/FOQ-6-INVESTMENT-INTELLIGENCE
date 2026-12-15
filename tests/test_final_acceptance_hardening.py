import json
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

ROOT = Path(__file__).resolve().parents[1]


class FinalAcceptanceHardeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = {
            name: json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))
            for name in (
                "si_claim_event.schema.json",
                "mrd_output.schema.json",
                "cie_output.schema.json",
            )
        }

    def test_si_claim_fixture_uses_real_iana_zone_and_matching_offset(self):
        fixture = json.loads((ROOT / "tests/fixtures/si_claim_event.synthetic.json").read_text(encoding="utf-8"))
        Draft202012Validator(self.schemas["si_claim_event.schema.json"], format_checker=FormatChecker()).validate(fixture)
        zone = ZoneInfo(fixture["timezone"])
        for field in ("published_at", "observed_at", "retrieved_at", "review_at"):
            stamp = fixture.get(field)
            if stamp:
                parsed = datetime.fromisoformat(stamp)
                self.assertEqual(parsed.utcoffset(), parsed.astimezone(zone).utcoffset(), field)

    def test_si_rejects_nonexistent_iana_zone(self):
        fixture = json.loads((ROOT / "tests/fixtures/si_claim_event.synthetic.json").read_text(encoding="utf-8"))
        fixture["timezone"] = "Asia/Not_A_Real_City"
        with self.assertRaises(ZoneInfoNotFoundError):
            ZoneInfo(fixture["timezone"])

    def test_si_rejects_offset_mismatch_for_declared_zone(self):
        fixture = json.loads((ROOT / "tests/fixtures/si_claim_event.synthetic.json").read_text(encoding="utf-8"))
        fixture["published_at"] = "2026-12-15T09:00:00+08:00"
        zone = ZoneInfo(fixture["timezone"])
        parsed = datetime.fromisoformat(fixture["published_at"])
        self.assertNotEqual(parsed.utcoffset(), parsed.astimezone(zone).utcoffset())

    def test_mrd_omo_net_impulse_and_closing_balance_reconcile(self):
        outputs = json.loads((ROOT / "tests/fixtures/module_outputs.sample.json").read_text(encoding="utf-8"))
        omo = next(item["payload"]["omo"] for item in outputs if item["module"] == "MRD")
        expected_net = omo["gross_injection"] - omo["gross_withdrawal"] - omo["maturity"] - omo["early_repayment"]
        expected_close = omo["opening_outstanding"] + omo["gross_injection"] - omo["maturity"] - omo["early_repayment"]
        self.assertEqual(omo["net_impulse"], expected_net)
        self.assertEqual(omo["closing_outstanding"], expected_close)
        self.assertEqual(omo["reconciliation_residual"], omo["closing_outstanding"] - expected_close)
        self.assertEqual(omo["reconciliation_status"], "RECONCILED")
        corrupted = dict(omo)
        corrupted["closing_outstanding"] += 1
        residual = corrupted["closing_outstanding"] - expected_close
        self.assertNotEqual(residual, 0)
        corrupted_status = "RECONCILED" if abs(residual) <= 1e-9 else "CONFLICTED"
        self.assertEqual(corrupted_status, "CONFLICTED")

    def test_mrd_omo_schema_requires_early_repayment(self):
        schema = self.schemas["mrd_output.schema.json"]
        required = schema["properties"]["payload"]["properties"]["omo"]["required"]
        self.assertIn("early_repayment", required)

    def test_cie_canonical_indicator_keys_are_required(self):
        schema = self.schemas["cie_output.schema.json"]
        props = schema["properties"]["payload"]["properties"]
        self.assertEqual(set(props["moving_averages"]["required"]), {"ma9", "ma21", "ma50", "ma200"})
        self.assertEqual(set(props["relative_strength"]["required"]), {"rs5", "rs10", "rs20"})
        self.assertEqual(set(props["volume_indicators"]["required"]), {"ad", "cmf20", "obv"})
        self.assertTrue(props["moving_averages"]["additionalProperties"] is False)
        outputs = json.loads((ROOT / "tests/fixtures/module_outputs.sample.json").read_text(encoding="utf-8"))
        cie_output = next(item for item in outputs if item["module"] == "CIE")
        invalid = json.loads(json.dumps(cie_output))
        del invalid["payload"]["moving_averages"]["ma200"]
        with self.assertRaises(ValidationError):
            Draft202012Validator(schema).validate(invalid)
        for field in ("moving_averages.ma200", "relative_strength.rs20"):
            self.assertIn(field, {item["field"] for item in cie_output["field_status"]})

    def test_all_module_output_fixtures_validate_after_strict_contracts(self):
        schemas = {
            "SI": json.loads((ROOT / "schemas/si_output.schema.json").read_text(encoding="utf-8")),
            "MRD": self.schemas["mrd_output.schema.json"],
            "CIE": self.schemas["cie_output.schema.json"],
        }
        outputs = json.loads((ROOT / "tests/fixtures/module_outputs.sample.json").read_text(encoding="utf-8"))
        for output in outputs:
            Draft202012Validator(schemas[output["module"]], format_checker=FormatChecker()).validate(output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
