from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "consultative-sales-communication" / "scripts" / "response_contract.py"
spec = importlib.util.spec_from_file_location("response_contract", SCRIPT)
contract = importlib.util.module_from_spec(spec)
spec.loader.exec_module(contract)


def business_state(**overrides):
    state = {
        "state_conflict": False,
        "customer_refused": False,
        "more_parts_expected": False,
        "optional_reply_requested": False,
        "latest_request_supersedes": False,
        "customer_asked_status": False,
        "feedback_due_reached": False,
        "turn_kind": "business",
        "pending_dependency": None,
        "missing_decisive_fact": False,
        "next_action_needed": False,
    }
    state.update(overrides)
    return state


class ResponseContractTests(unittest.TestCase):
    def test_announced_additional_parts_block_speculative_reply(self) -> None:
        result = contract.normalize_decision(
            business_state(more_parts_expected=True, missing_decisive_fact=True)
        )
        self.assertEqual(result["timing"], "wait_for_more_parts")
        self.assertEqual(result["solvra_decision"], "wait")
        self.assertFalse(result["allow_customer_draft"])

    def test_pending_check_requires_owner_and_feedback_time(self) -> None:
        result = contract.normalize_decision(
            business_state(
                pending_dependency={
                    "owner": "logistics",
                    "feedback_due": "2026-12-07 15:00",
                    "announced": True,
                }
            )
        )
        self.assertEqual(result["solvra_decision"], "wait")
        self.assertEqual(result["handoff_owner"], "logistics")
        self.assertEqual(result["handoff_due"], "2026-12-07 15:00")
        self.assertEqual(result["next_step_count"], 0)

    def test_pending_check_without_owner_goes_to_account_owner(self) -> None:
        result = contract.normalize_decision(
            business_state(pending_dependency={"feedback_due": "today 15:00"})
        )
        self.assertEqual(result["solvra_decision"], "review")
        self.assertEqual(result["handoff_owner"], "account_owner")
        self.assertFalse(result["allow_customer_draft"])

    def test_pending_check_without_feedback_time_is_reviewed(self) -> None:
        result = contract.normalize_decision(
            business_state(
                pending_dependency={"owner": "inventory", "announced": True}
            )
        )
        self.assertEqual(result["solvra_decision"], "review")
        self.assertEqual(result["handoff_owner"], "inventory")

    def test_new_pending_check_is_acknowledged_before_it_is_announced(self) -> None:
        result = contract.normalize_decision(
            business_state(
                pending_dependency={
                    "owner": "logistics",
                    "feedback_due": "today 15:00",
                    "announced": False,
                }
            )
        )
        self.assertEqual(result["timing"], "send_now")
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertEqual(result["next_step_count"], 1)
        self.assertEqual(result["handoff_owner"], "logistics")

    def test_customer_status_question_gets_current_status_not_a_new_promise(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_asked_status=True,
                pending_dependency={
                    "owner": "inventory",
                    "feedback_due": "today 15:00",
                    "announced": True,
                },
            )
        )
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertEqual(result["next_step_count"], 0)
        self.assertIn("current status", result["reason"])

    def test_agreed_checkpoint_gets_an_honest_update_even_when_pending(self) -> None:
        result = contract.normalize_decision(
            business_state(
                feedback_due_reached=True,
                pending_dependency={
                    "owner": "logistics",
                    "feedback_due": "today 17:00",
                    "announced": True,
                },
            )
        )
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertEqual(result["handoff_due"], "today 17:00")
        self.assertIn("agreed checkpoint", result["reason"])

    def test_status_or_checkpoint_for_an_undisclosed_check_is_reviewed(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_asked_status=True,
                pending_dependency={
                    "owner": "inventory",
                    "feedback_due": "today 15:00",
                    "announced": False,
                },
            )
        )
        self.assertEqual(result["solvra_decision"], "review")
        self.assertEqual(result["handoff_owner"], "account_owner")
        self.assertFalse(result["allow_customer_draft"])

    def test_latest_request_supersedes_earlier_fragment(self) -> None:
        result = contract.normalize_decision(
            business_state(
                latest_request_supersedes=True,
                pending_dependency={
                    "owner": "inventory",
                    "feedback_due": "today 15:00",
                    "announced": True,
                },
            )
        )
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertEqual(result["next_step_count"], 0)
        self.assertIn("latest request", result["reason"])

    def test_relationship_and_social_turns_never_enable_a_pitch(self) -> None:
        for kind, mode in (("relationship", "relationship_connection"), ("social", "social_only")):
            with self.subTest(kind=kind):
                result = contract.normalize_decision(business_state(turn_kind=kind))
                self.assertEqual(result["solvra_decision"], "draft")
                self.assertEqual(result["mode"], mode)
                self.assertFalse(result["allow_pitch"])
                self.assertEqual(result["next_step_count"], 0)

    def test_old_pending_check_does_not_suppress_relationship_or_social_turns(self) -> None:
        pending = {
            "owner": "inventory",
            "feedback_due": "today 15:00",
            "announced": True,
        }
        for kind, mode in (("relationship", "relationship_connection"), ("social", "social_only")):
            with self.subTest(kind=kind):
                result = contract.normalize_decision(
                    business_state(turn_kind=kind, pending_dependency=pending)
                )
                self.assertEqual(result["solvra_decision"], "draft")
                self.assertEqual(result["mode"], mode)
                self.assertFalse(result["allow_pitch"])

    def test_pure_acknowledgement_closes_without_a_draft(self) -> None:
        result = contract.normalize_decision(business_state(turn_kind="acknowledgement"))
        self.assertEqual(result["solvra_decision"], "wait")
        self.assertFalse(result["allow_customer_draft"])
        self.assertEqual(result["next_step_count"], 0)

    def test_pure_acknowledgement_closes_even_while_another_check_is_pending(self) -> None:
        result = contract.normalize_decision(
            business_state(
                turn_kind="acknowledgement",
                pending_dependency={
                    "owner": "inventory",
                    "feedback_due": "today 15:00",
                    "announced": True,
                },
            )
        )
        self.assertEqual(result["solvra_decision"], "wait")
        self.assertFalse(result["allow_customer_draft"])

    def test_due_checkpoint_outranks_pure_acknowledgement(self) -> None:
        result = contract.normalize_decision(
            business_state(
                turn_kind="acknowledgement",
                feedback_due_reached=True,
                pending_dependency={
                    "owner": "inventory",
                    "feedback_due": "today 15:00",
                    "announced": True,
                },
            )
        )
        self.assertEqual(result["mode"], "business_progress")
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertTrue(result["allow_customer_draft"])

    def test_requested_acknowledgement_is_not_suppressed_by_an_announced_check(self) -> None:
        result = contract.normalize_decision(
            business_state(
                turn_kind="acknowledgement",
                optional_reply_requested=True,
                pending_dependency={
                    "owner": "inventory",
                    "feedback_due": "today 15:00",
                    "announced": True,
                },
            )
        )
        self.assertEqual(result["mode"], "acknowledgement_close")
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertEqual(result["next_step_count"], 0)

    def test_new_business_request_is_not_suppressed_by_an_old_pending_check(self) -> None:
        result = contract.normalize_decision(
            business_state(
                latest_request_supersedes=True,
                pending_dependency={
                    "owner": "inventory",
                    "feedback_due": "today 15:00",
                    "announced": True,
                },
            )
        )
        self.assertEqual(result["mode"], "business_progress")
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertEqual(result["next_step_count"], 0)
        self.assertIn("latest request", result["reason"])

    def test_new_decisive_clarification_is_not_suppressed_by_an_old_pending_check(self) -> None:
        result = contract.normalize_decision(
            business_state(
                latest_request_supersedes=True,
                missing_decisive_fact=True,
                action_owner="customer",
                pending_dependency={
                    "owner": "inventory",
                    "feedback_due": "today 15:00",
                    "announced": True,
                },
            )
        )
        self.assertEqual(result["mode"], "clarify_one_blocker")
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertEqual(result["next_step_count"], 1)

    def test_status_without_a_tracked_dependency_is_reviewed(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_asked_status=True,
                pending_dependency=None,
            )
        )
        self.assertEqual(result["solvra_decision"], "review")
        self.assertEqual(result["handoff_owner"], "account_owner")
        self.assertFalse(result["allow_customer_draft"])

    def test_business_progress_has_at_most_one_entry_point(self) -> None:
        for state in (
            business_state(missing_decisive_fact=True, action_owner="customer"),
            business_state(next_action_needed=True, action_owner="self"),
        ):
            with self.subTest(state=state):
                result = contract.normalize_decision(state)
                self.assertEqual(result["solvra_decision"], "draft")
                self.assertLessEqual(result["next_step_count"], 1)
                self.assertTrue(result["allow_customer_draft"])

    def test_refusal_and_state_conflict_take_precedence(self) -> None:
        refused = contract.normalize_decision(
            business_state(customer_refused=True, missing_decisive_fact=True)
        )
        self.assertEqual(refused["solvra_decision"], "wait")
        self.assertFalse(refused["allow_customer_draft"])
        conflict = contract.normalize_decision(
            business_state(state_conflict=True, customer_refused=True)
        )
        self.assertEqual(conflict["solvra_decision"], "review")
        self.assertFalse(conflict["allow_customer_draft"])

    def test_invalid_or_incomplete_state_is_rejected(self) -> None:
        invalid = business_state(turn_kind="purchase")
        incomplete = business_state()
        incomplete.pop("state_conflict")
        malformed_dependency = business_state(
            pending_dependency={
                "owner": "inventory",
                "feedback_due": "today 15:00",
            }
        )
        with self.assertRaises(ValueError):
            contract.normalize_decision(invalid)
        with self.assertRaises(ValueError):
            contract.normalize_decision(incomplete)
        with self.assertRaises(ValueError):
            contract.normalize_decision(malformed_dependency)

    def test_cli_returns_structured_wait_for_announced_follow_up(self) -> None:
        state = business_state(more_parts_expected=True)
        run = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input=json.dumps(state),
            capture_output=True,
            text=True,
        )
        self.assertEqual(run.returncode, 0)
        self.assertEqual(json.loads(run.stdout)["solvra_decision"], "wait")


if __name__ == "__main__":
    unittest.main()
