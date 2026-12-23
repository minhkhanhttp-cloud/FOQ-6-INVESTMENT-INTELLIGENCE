import unittest
from foq6.engines.decision_intelligence import (
    classify_breakout_retest, calculate_event_reaction, evaluate_esi,
    evaluate_bfi_gates, integrate_research_state,
)


class CIEBreakoutTests(unittest.TestCase):
    def test_breakout_and_retest_reclaim(self):
        bars = [
            {"date":"2026-01-01","high":101,"low":98,"close":100,"matched_volume":100},
            {"date":"2026-01-02","high":103,"low":100,"close":102,"matched_volume":200},
            {"date":"2026-01-03","high":103,"low":100,"close":101,"matched_volume":110},
        ]
        out = classify_breakout_retest(bars, 100, tolerance=0.005, volume_ratio_min=1.2)
        self.assertEqual(out["state"], "RETEST_RECLAIMED")

    def test_missing_breakout_volume_does_not_confirm(self):
        bars = [
            {"date":"2026-01-01","high":101,"low":98,"close":100,"matched_volume":100},
            {"date":"2026-01-02","high":103,"low":100,"close":102,"matched_volume":100},
            {"date":"2026-01-03","high":103,"low":100,"close":101,"matched_volume":110},
        ]
        self.assertEqual(classify_breakout_retest(bars, 100)["state"], "NO_CONFIRMED_BREAKOUT")

    def test_duplicate_dates_rejected(self):
        row={"date":"2026-01-01","high":101,"low":98,"close":100,"matched_volume":100}
        with self.assertRaises(ValueError):
            classify_breakout_retest([row,row,row],100)


class SIEventReactionTests(unittest.TestCase):
    def test_event_window_excess_return(self):
        sec=[{"date":f"2026-01-0{i}","close":v} for i,v in enumerate([10,11,12],1)]
        bm=[{"date":f"2026-01-0{i}","close":v} for i,v in enumerate([100,105,110],1)]
        out=calculate_event_reaction("2026-01-01",sec,bm,2)
        self.assertAlmostEqual(out["security_return"],0.2)
        self.assertAlmostEqual(out["benchmark_return"],0.1)
        self.assertAlmostEqual(out["excess_return"],0.1)
        self.assertTrue(out["confounders_review_required"])
        self.assertAlmostEqual(out["event_window_results"]["+1"]["excess_return"], 0.05)
        self.assertEqual(out["event_window_results"]["+3"]["status"], "UNAVAILABLE")

    def test_insufficient_window_unavailable(self):
        out=calculate_event_reaction("2026-01-01",[{"date":"2026-01-01","close":10}],
                                     [{"date":"2026-01-01","close":100}],1)
        self.assertEqual(out["status"],"UNAVAILABLE")

    def test_event_date_on_non_trading_day_uses_next_common_session(self):
        sec=[{"date":"2026-01-01","close":10},
             {"date":"2026-01-03","close":11},
             {"date":"2026-01-04","close":12}]
        bm=[{"date":"2026-01-01","close":100},
            {"date":"2026-01-03","close":105},
            {"date":"2026-01-04","close":110}]
        out=calculate_event_reaction("2026-01-02",sec,bm,1,event_windows=(1,))
        self.assertEqual(out["event_session_0"],"2026-01-03")
        self.assertAlmostEqual(out["excess_return"], (12/11-1)-(110/105-1))

    def test_invalid_event_windows_rejected(self):
        sec=[{"date":"2026-01-01","close":10},{"date":"2026-01-02","close":11}]
        bm=[{"date":"2026-01-01","close":100},{"date":"2026-01-02","close":101}]
        with self.assertRaises(ValueError):
            calculate_event_reaction("2026-01-01",sec,bm,1,event_windows=(1,1))


class ESITests(unittest.TestCase):
    def evidence(self):
        return {key:{"state":"IMPROVING","evidence_ids":[key+"-1"]}
                for key in ("price_structure","relative_strength","selling_pressure",
                            "flow_quality","fundamental_integrity")}

    def test_emerging_signal_is_qualitative(self):
        out=evaluate_esi(self.evidence())
        self.assertEqual(out["state"],"EARLY_SIGNAL_WITH_FLOW_SUPPORT")
        self.assertIsNone(out["numeric_probability"])

    def test_unknown_fundamentals_block_signal(self):
        e=self.evidence()
        e["fundamental_integrity"]["state"]="UNKNOWN"
        self.assertEqual(evaluate_esi(e)["state"],"INSUFFICIENT_EVIDENCE")

    def test_improving_group_requires_traceable_evidence(self):
        e=self.evidence()
        e["price_structure"]["evidence_ids"]=[]
        with self.assertRaises(ValueError):
            evaluate_esi(e)


class BFITests(unittest.TestCase):
    def gates(self):
        return {key:"PASS" for key in ("business_integrity","selling_pressure_weakening",
                "valuation_mos","risk_reward","capital_plan","qa_clear")}

    def test_all_gates_pass_qualifies_without_trade_authorization(self):
        out=evaluate_bfi_gates(self.gates())
        self.assertEqual(out["state"],"QUALIFIED_SETUP")
        self.assertFalse(out["trade_authorization"])

    def test_gate_b_improving_with_a_c_d_e_and_qa_pass_is_setup_developing(self):
        g=self.gates()
        g["selling_pressure_weakening"]="IMPROVING"
        self.assertEqual(evaluate_bfi_gates(g)["state"],"SETUP_DEVELOPING")

    def test_unknown_gate_never_qualifies_or_auto_develops(self):
        g=self.gates()
        g["valuation_mos"]="UNKNOWN"
        self.assertEqual(evaluate_bfi_gates(g)["state"],"INSUFFICIENT_EVIDENCE")

    def test_unknown_gate_b_is_watchlist_only(self):
        g=self.gates()
        g["selling_pressure_weakening"]="UNKNOWN"
        self.assertEqual(evaluate_bfi_gates(g)["state"],"WATCHLIST_INSUFFICIENT_CONFIRMATION")

    def test_improving_is_not_allowed_for_other_gates(self):
        g=self.gates()
        g["valuation_mos"]="IMPROVING"
        with self.assertRaises(ValueError):
            evaluate_bfi_gates(g)

    def test_failed_gate_rejects(self):
        g=self.gates()
        g["business_integrity"]="FAIL"
        self.assertEqual(evaluate_bfi_gates(g)["state"],"REJECTED")


class IntegrationTests(unittest.TestCase):
    def test_bfi_qualified_routes_to_pm07_not_order(self):
        out=integrate_research_state({"state":"RETEST_RECLAIMED"},{"status":"AVAILABLE"},
              {"state":"EARLY_SIGNAL_WITH_FLOW_SUPPORT"},
              {"state":"QUALIFIED_SETUP"})
        self.assertEqual(out["research_state"],"RESEARCH_ELIGIBLE_PENDING_PM07")
        self.assertFalse(out["trade_authorization"])

    def test_blocked_bfi_overrides_positive_esi(self):
        out=integrate_research_state({"state":"RETEST_RECLAIMED"},{"status":"AVAILABLE"},
              {"state":"EARLY_SIGNAL_WITH_FLOW_SUPPORT"},{"state":"BLOCKED"})
        self.assertEqual(out["research_state"],"NOT_ELIGIBLE")


if __name__ == "__main__":
    unittest.main()
