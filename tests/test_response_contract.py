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
                self.assertEqual(
                    result["next_agent_action"]["capability"], "draft_customer_message"
                )

    def test_non_sales_modes_override_requested_or_implied_query_capabilities(self) -> None:
        cases = (
            ("relationship", "relationship_connection", {}),
            ("social", "social_only", {}),
            (
                "acknowledgement",
                "acknowledgement_close",
                {"optional_reply_requested": True},
            ),
        )
        for kind, mode, mode_state in cases:
            for capability in sorted(contract.QUERY_CAPABILITIES):
                with self.subTest(kind=kind, capability=capability, source="requested"):
                    result = contract.normalize_decision(
                        business_state(
                            turn_kind=kind,
                            **mode_state,
                            agent_request={
                                "capability": capability,
                                "scope": "DEAL-SYNTH-NON-SALES",
                            },
                        )
                    )
                    self.assertEqual(result["mode"], mode)
                    self.assertEqual(result["solvra_decision"], "draft")
                    self.assertEqual(
                        result["next_agent_action"]["capability"],
                        "draft_customer_message",
                    )
                    self.assertFalse(result["next_agent_action"]["authorization_required"])

            with self.subTest(kind=kind, capability="request_quote_check", source="implied"):
                result = contract.normalize_decision(
                    business_state(
                        turn_kind=kind,
                        **mode_state,
                        ict_need={"scenario": "quote", "quantity": 2},
                    )
                )
                self.assertEqual(result["mode"], mode)
                self.assertEqual(
                    result["next_agent_action"]["capability"], "draft_customer_message"
                )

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

    def test_personal_detail_is_understood_without_becoming_a_buying_signal(self) -> None:
        result = contract.normalize_decision(
            business_state(
                turn_kind="relationship",
                customer_understanding={
                    "observed_customer_fact": "客户刚完成第一次半程马拉松",
                    "relationship_signal": "客户主动分享个人成果",
                    "next_relationship_action": "具体祝贺，询问可选的感受，不转产品",
                },
            )
        )
        understanding = result["customer_understanding"]
        self.assertEqual(result["mode"], "relationship_connection")
        self.assertFalse(result["allow_pitch"])
        self.assertEqual(understanding["need"]["status"], "unknown")
        self.assertEqual(understanding["value"]["status"], "unknown")
        self.assertIn("半程马拉松", understanding["observed_customer_fact"])

    def test_customer_correction_updates_need_without_reviving_the_old_assumption(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_understanding={
                    "observed_customer_fact": "客户纠正：价格不是重点，旧盘兼容性才是问题",
                    "need": {
                        "status": "evidence",
                        "statement": "客户当前要解决旧盘兼容性",
                        "evidence_refs": ["customer_message:2026-12-07#correction"],
                    },
                    "value": {
                        "status": "hypothesis",
                        "statement": "当前候选可能需要验证旧盘适配",
                        "evidence_refs": ["customer_message:2026-12-07#correction"],
                    },
                }
            )
        )
        understanding = result["customer_understanding"]
        self.assertEqual(understanding["need"]["status"], "evidence")
        self.assertEqual(understanding["value"]["status"], "hypothesis")
        self.assertIn("旧盘兼容性", understanding["need"]["statement"])
        self.assertNotIn("太贵", json.dumps(understanding, ensure_ascii=False))

    def test_product_fit_does_not_imply_a_confirmed_need(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_understanding={
                    "value": {
                        "status": "evidence",
                        "statement": "产品满足已核实的一项技术要求",
                        "evidence_refs": ["spec_card:2026-12-07#value-fit"],
                        "fit": "fit",
                    }
                }
            )
        )
        understanding = result["customer_understanding"]
        self.assertEqual(understanding["value"]["status"], "evidence")
        self.assertEqual(understanding["need"]["status"], "unknown")
        self.assertEqual(result["next_step_count"], 0)
        self.assertFalse(result["allow_pitch"])

    def test_confirmed_need_with_value_mismatch_keeps_the_need_and_blocks_a_pitch(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_understanding={
                    "need": {
                        "status": "evidence",
                        "statement": "客户需要现有设备原槽位升级",
                        "evidence_refs": ["customer_message:2026-12-07#need"],
                    },
                    "value": {
                        "status": "evidence",
                        "statement": "当前产品不支持该代际原槽位",
                        "evidence_refs": ["spec_card:2026-12-07#incompatible"],
                        "fit": "mismatch",
                    },
                    "next_relationship_action": "如实说明不匹配，再确认是否接受替代路径",
                }
            )
        )
        understanding = result["customer_understanding"]
        self.assertEqual(understanding["need"]["status"], "evidence")
        self.assertEqual(understanding["value"]["status"], "evidence")
        self.assertIn("不支持", understanding["value"]["statement"])
        self.assertFalse(result["allow_pitch"])

    def test_confirmed_need_and_evidence_backed_fit_allow_relevant_value(self) -> None:
        for fit in ("fit", "partial"):
            for route, overrides in (
                ("default", {}),
                ("latest_request", {"latest_request_supersedes": True}),
                (
                    "next_action",
                    {"next_action_needed": True, "action_owner": "self"},
                ),
            ):
                with self.subTest(fit=fit, route=route):
                    result = contract.normalize_decision(
                        business_state(
                            **overrides,
                            customer_understanding={
                                "need": {
                                    "status": "evidence",
                                    "statement": "客户需要三台双电源机架服务器",
                                    "evidence_refs": [
                                        "customer_message:2026-12-07#requirement"
                                    ],
                                },
                                "value": {
                                    "status": "evidence",
                                    "statement": "候选项覆盖主要算力与电源要求，仍需核一项扩展限制",
                                    "evidence_refs": ["spec_card:2026-12-07#fit"],
                                    "fit": fit,
                                },
                            },
                        )
                    )
                    self.assertEqual(result["mode"], "business_progress")
                    self.assertEqual(result["solvra_decision"], "draft")
                    self.assertTrue(result["allow_pitch"])
                    self.assertEqual(result["send_authority"], "unchanged")

    def test_confirmed_need_with_unknown_value_blocks_a_pitch(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_understanding={
                    "need": {
                        "status": "evidence",
                        "statement": "客户需要三台双电源机架服务器",
                        "evidence_refs": ["customer_message:2026-12-07#requirement"],
                    },
                    "value": {"status": "unknown", "fit": "unknown"},
                }
            )
        )
        self.assertFalse(result["allow_pitch"])

    def test_relationship_or_social_turn_does_not_pitch_even_with_fit(self) -> None:
        for kind in ("relationship", "social"):
            with self.subTest(kind=kind):
                result = contract.normalize_decision(
                    business_state(
                        turn_kind=kind,
                        customer_understanding={
                            "need": {
                                "status": "evidence",
                                "statement": "客户需要三台双电源机架服务器",
                                "evidence_refs": ["customer_message:2026-12-07#requirement"],
                            },
                            "value": {
                                "status": "evidence",
                                "statement": "候选项覆盖已确认要求",
                                "evidence_refs": ["spec_card:2026-12-07#fit"],
                                "fit": "fit",
                            },
                        },
                    )
                )
                self.assertFalse(result["allow_pitch"])

    def test_value_fit_cannot_be_known_when_value_is_unknown(self) -> None:
        with self.assertRaises(ValueError):
            contract.normalize_decision(
                business_state(
                    customer_understanding={
                        "value": {
                            "status": "unknown",
                            "fit": "fit",
                        }
                    }
                )
            )

    def test_invalid_value_fit_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            contract.normalize_decision(
                business_state(
                    customer_understanding={
                        "value": {
                            "status": "evidence",
                            "statement": "已检索到产品证据",
                            "evidence_refs": ["spec_card:2026-12-07#fit"],
                            "fit": "probably",
                        }
                    }
                )
            )

    def test_complete_relationship_memory_can_be_recalled_without_false_familiarity(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_understanding={
                    "memory_candidate": {
                        "statement": "客户主动提到周末参加摄影活动",
                        "source_ref": "customer_message:2026-12-07#photo",
                        "observed_on": "2026-12-07",
                        "use_scope": "下一次相关闲聊时自然回忆",
                        "valid_until": "2027-03-07",
                        "visibility": "internal_relationship_note",
                        "reuse_allowed": True,
                    }
                }
            )
        )
        memory = result["customer_understanding"]["memory_candidate"]
        self.assertEqual(memory["status"], "reusable")
        self.assertEqual(memory["missing_fields"], [])
        self.assertIn("never imply a shared experience", memory["recall_rule"])

    def test_complete_memory_metadata_does_not_bypass_the_reuse_gate(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_understanding={
                    "memory_candidate": {
                        "statement": "客户主动提到周末参加摄影活动",
                        "source_ref": "customer_message:2026-12-07#photo",
                        "observed_on": "2026-12-07",
                        "use_scope": "下一次相关闲聊时自然回忆",
                        "valid_until": "2020-01-01",
                        "visibility": "internal_relationship_note",
                    }
                }
            )
        )
        memory = result["customer_understanding"]["memory_candidate"]
        self.assertEqual(memory["status"], "metadata_complete")
        self.assertTrue(memory["metadata_complete"])
        self.assertFalse(memory["reuse_allowed"])
        self.assertIn("Do not claim prior memory", memory["recall_rule"])

    def test_incomplete_relationship_memory_cannot_be_claimed_as_remembered(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_understanding={
                    "memory_candidate": {"statement": "客户喜欢摄影"}
                }
            )
        )
        memory = result["customer_understanding"]["memory_candidate"]
        self.assertEqual(memory["status"], "pending_confirmation")
        self.assertIn("source_ref", memory["missing_fields"])
        self.assertIn("visibility", memory["missing_fields"])
        self.assertIn("Do not claim prior memory", memory["recall_rule"])

    def test_social_turn_can_end_naturally_without_a_sales_next_step(self) -> None:
        result = contract.normalize_decision(
            business_state(
                turn_kind="social",
                customer_understanding={
                    "observed_customer_fact": "客户分享周末天气不错",
                    "next_relationship_action": "自然回应后结束，不追加问题",
                },
            )
        )
        self.assertEqual(result["mode"], "social_only")
        self.assertEqual(result["next_step_count"], 0)
        self.assertFalse(result["allow_pitch"])

    def test_understanding_conflict_forces_human_review(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_understanding={
                    "conflicts": ["客户前一句说两台，后一句说四台"]
                }
            )
        )
        self.assertEqual(result["solvra_decision"], "review")
        self.assertFalse(result["allow_customer_draft"])

    def test_evidence_requires_an_observable_source(self) -> None:
        with self.assertRaises(ValueError):
            contract.normalize_decision(
                business_state(
                    customer_understanding={
                        "need": {
                            "status": "evidence",
                            "statement": "客户需要扩容",
                        }
                    }
                )
            )

    def test_relationship_turn_preserves_old_check_through_missing_owner_review(self) -> None:
        result = contract.normalize_decision(
            business_state(
                turn_kind="relationship",
                pending_dependency={"feedback_due": "today 15:00", "announced": True},
            )
        )
        self.assertEqual(result["solvra_decision"], "review")
        self.assertEqual(result["handoff_owner"], "account_owner")
        self.assertFalse(result["allow_customer_draft"])

    def test_relationship_turn_preserves_old_check_through_missing_due_review(self) -> None:
        result = contract.normalize_decision(
            business_state(
                turn_kind="relationship",
                pending_dependency={"owner": "inventory", "announced": True},
            )
        )
        self.assertEqual(result["solvra_decision"], "review")
        self.assertEqual(result["handoff_owner"], "inventory")
        self.assertFalse(result["allow_customer_draft"])

    def test_refusal_and_more_parts_preserve_a_valid_old_handoff(self) -> None:
        dependency = {
            "owner": "logistics",
            "feedback_due": "today 17:00",
            "announced": True,
        }
        for state in (
            business_state(customer_refused=True, pending_dependency=dependency),
            business_state(more_parts_expected=True, pending_dependency=dependency),
        ):
            with self.subTest(state=state):
                result = contract.normalize_decision(state)
                self.assertEqual(result["handoff_owner"], "logistics")
                self.assertEqual(result["handoff_due"], "today 17:00")
                self.assertFalse(result["allow_customer_draft"])

    def test_refusal_cannot_hide_a_malformed_old_handoff(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_refused=True,
                pending_dependency={"feedback_due": "today 17:00", "announced": True},
            )
        )
        self.assertEqual(result["solvra_decision"], "review")
        self.assertEqual(result["handoff_owner"], "account_owner")
        self.assertFalse(result["allow_customer_draft"])

    def test_refusal_does_not_erase_a_current_status_obligation(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_refused=True,
                customer_asked_status=True,
                pending_dependency={
                    "owner": "logistics",
                    "feedback_due": "today 17:00",
                    "announced": True,
                },
            )
        )
        self.assertEqual(result["mode"], "business_progress")
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertTrue(result["allow_customer_draft"])
        self.assertEqual(result["handoff_owner"], "logistics")
        self.assertEqual(
            result["next_agent_action"]["capability"], "request_logistics_check"
        )

    def test_refusal_does_not_erase_a_current_service_issue(self) -> None:
        cases = (
            (
                business_state(
                    customer_refused=True,
                    latest_request_supersedes=True,
                    deal_context={"stage": "after_sales"},
                ),
                "business_progress",
            ),
            (
                business_state(
                    customer_refused=True,
                    missing_decisive_fact=True,
                    action_owner="customer",
                    ict_need={"scenario": "service_delivery"},
                ),
                "clarify_one_blocker",
            ),
        )
        for state, mode in cases:
            with self.subTest(mode=mode):
                result = contract.normalize_decision(state)
                self.assertEqual(result["mode"], mode)
                self.assertEqual(result["solvra_decision"], "draft")
                self.assertTrue(result["allow_customer_draft"])

    def test_more_parts_expected_outranks_a_refusal_while_the_turn_is_incomplete(self) -> None:
        result = contract.normalize_decision(
            business_state(customer_refused=True, more_parts_expected=True)
        )
        self.assertEqual(result["timing"], "wait_for_more_parts")
        self.assertEqual(result["solvra_decision"], "wait")
        self.assertFalse(result["allow_customer_draft"])

    def test_refusal_without_a_current_obligation_still_closes_the_sales_push(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_refused=True,
                missing_decisive_fact=True,
                action_owner="customer",
            )
        )
        self.assertEqual(result["mode"], "acknowledgement_close")
        self.assertEqual(result["solvra_decision"], "wait")
        self.assertFalse(result["allow_customer_draft"])

    def test_pure_acknowledgement_closes_without_a_draft(self) -> None:
        result = contract.normalize_decision(business_state(turn_kind="acknowledgement"))
        self.assertEqual(result["solvra_decision"], "wait")
        self.assertFalse(result["allow_customer_draft"])
        self.assertEqual(result["next_step_count"], 0)
        action = result["next_agent_action"]
        self.assertEqual(action["capability"], "wait")
        self.assertTrue(action["operation_allowed"])
        self.assertFalse(action["authorization_required"])

    def test_pure_acknowledgement_overrides_a_requested_draft(self) -> None:
        result = contract.normalize_decision(
            business_state(
                turn_kind="acknowledgement",
                agent_request={
                    "capability": "draft_customer_message",
                    "scope": "DEAL-SYNTH-ACK",
                },
            )
        )
        self.assertEqual(result["solvra_decision"], "wait")
        self.assertEqual(result["next_agent_action"]["capability"], "wait")
        self.assertTrue(result["next_agent_action"]["operation_allowed"])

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
        self.assertEqual(
            result["next_agent_action"]["capability"], "draft_customer_message"
        )

    def test_acknowledgement_with_a_new_request_answers_the_new_request(self) -> None:
        result = contract.normalize_decision(
            business_state(
                turn_kind="acknowledgement",
                latest_request_supersedes=True,
            )
        )
        self.assertEqual(result["mode"], "business_progress")
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertTrue(result["allow_customer_draft"])

    def test_acknowledgement_with_a_decisive_gap_asks_one_question(self) -> None:
        result = contract.normalize_decision(
            business_state(
                turn_kind="acknowledgement",
                missing_decisive_fact=True,
                action_owner="customer",
            )
        )
        self.assertEqual(result["mode"], "clarify_one_blocker")
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertEqual(result["next_step_count"], 1)

    def test_acknowledgement_with_a_business_next_step_continues(self) -> None:
        result = contract.normalize_decision(
            business_state(
                turn_kind="acknowledgement",
                next_action_needed=True,
                action_owner="self",
            )
        )
        self.assertEqual(result["mode"], "business_progress")
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertEqual(result["next_step_count"], 1)

    def test_new_business_request_is_not_suppressed_by_an_old_pending_check(self) -> None:
        result = contract.normalize_decision(
            business_state(
                latest_request_supersedes=True,
                pending_dependency={
                    "owner": "logistics",
                    "feedback_due": "today 17:00",
                    "announced": True,
                },
            )
        )
        self.assertEqual(result["mode"], "business_progress")
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertEqual(result["next_step_count"], 0)
        self.assertEqual(result["handoff_owner"], "logistics")
        self.assertEqual(result["handoff_due"], "today 17:00")
        self.assertIn("latest request", result["reason"])

    def test_new_business_request_with_missing_owner_is_reviewed(self) -> None:
        result = contract.normalize_decision(
            business_state(
                latest_request_supersedes=True,
                pending_dependency={"feedback_due": "today 17:00", "announced": True},
            )
        )
        self.assertEqual(result["solvra_decision"], "review")
        self.assertEqual(result["handoff_owner"], "account_owner")
        self.assertFalse(result["allow_customer_draft"])

    def test_new_business_request_with_missing_due_is_reviewed(self) -> None:
        result = contract.normalize_decision(
            business_state(
                latest_request_supersedes=True,
                pending_dependency={"owner": "logistics", "announced": True},
            )
        )
        self.assertEqual(result["solvra_decision"], "review")
        self.assertEqual(result["handoff_owner"], "logistics")
        self.assertFalse(result["allow_customer_draft"])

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


class ICTAgentContractTests(unittest.TestCase):
    def test_deal_context_preserves_roles_and_unknown_roles(self) -> None:
        result = contract.normalize_decision(
            business_state(
                deal_context={
                    "customer_ref": "CUSTOMER-SYNTH-01",
                    "deal_ref": "DEAL-SYNTH-01",
                    "stage": "technical_validation",
                    "purchase_path": "integrator",
                    "roles": {
                        "technical": "TECH-SYNTH-01",
                        "buyer": "BUYER-SYNTH-01",
                    },
                }
            )
        )

        self.assertEqual(result["deal_context"]["stage"], "technical_validation")
        self.assertEqual(result["deal_context"]["purchase_path"], "integrator")
        self.assertEqual(result["deal_context"]["roles"]["technical"], "TECH-SYNTH-01")
        self.assertEqual(result["deal_context"]["roles"]["buyer"], "BUYER-SYNTH-01")
        self.assertEqual(result["deal_context"]["roles"]["payer"], "unknown")

    def test_ict_quantity_must_be_a_positive_integer(self) -> None:
        valid = contract.normalize_decision(
            business_state(ict_need={"scenario": "configuration", "quantity": 3})
        )
        self.assertEqual(valid["ict_need"]["quantity"], 3)

        for quantity in (0, -1, 2.5, True):
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValueError):
                    contract.normalize_decision(
                        business_state(
                            ict_need={"scenario": "configuration", "quantity": quantity}
                        )
                    )

    def test_structured_evidence_requires_as_of(self) -> None:
        with self.assertRaises(ValueError):
            contract.normalize_decision(
                business_state(
                    deal_context={"deal_ref": "DEAL-SYNTH-01"},
                    evidence=[
                        {
                            "ref": "tech:1",
                            "kind": "technical",
                            "observed_on": "2026-12-07",
                            "valid_until": "2026-12-31",
                            "applies_to": "DEAL-SYNTH-01",
                        }
                    ],
                )
            )

    def test_future_observation_date_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "observed_on cannot be after as_of"):
            contract.normalize_decision(
                business_state(
                    deal_context={"deal_ref": "DEAL-SYNTH-01"},
                    as_of="2026-12-07",
                    evidence=[
                        {
                            "ref": "tech:future",
                            "kind": "technical",
                            "observed_on": "2027-01-01",
                            "valid_until": "2027-01-31",
                            "applies_to": "DEAL-SYNTH-01",
                        }
                    ],
                )
            )

    def test_ict_context_without_structured_evidence_blocks_a_pitch(self) -> None:
        result = contract.normalize_decision(
            business_state(
                ict_need={"scenario": "configuration", "workload": "2U server"},
                customer_understanding={
                    "need": {
                        "status": "evidence",
                        "statement": "客户需要一台 2U 服务器",
                        "evidence_refs": ["customer:1"],
                    },
                    "value": {
                        "status": "evidence",
                        "statement": "候选产品满足已核实要求",
                        "evidence_refs": ["tech:1"],
                        "fit": "fit",
                    },
                },
            )
        )

        self.assertEqual(result["pitch_basis"]["status"], "blocked")
        self.assertEqual(result["pitch_basis"]["missing_refs"], ["tech:1"])
        self.assertFalse(result["allow_pitch"])

    def test_out_of_scope_evidence_cannot_support_a_pitch(self) -> None:
        result = contract.normalize_decision(
            business_state(
                deal_context={"deal_ref": "DEAL-SYNTH-01"},
                ict_need={"scenario": "configuration", "workload": "2U server"},
                as_of="2026-12-07",
                evidence=[
                    {
                        "ref": "tech:other-deal",
                        "kind": "technical",
                        "observed_on": "2026-12-01",
                        "valid_until": "2026-12-31",
                        "applies_to": "DEAL-OTHER-01",
                    }
                ],
                customer_understanding={
                    "need": {
                        "status": "evidence",
                        "statement": "客户需要一台 2U 服务器",
                        "evidence_refs": ["customer:1"],
                    },
                    "value": {
                        "status": "evidence",
                        "statement": "候选产品满足已核实要求",
                        "evidence_refs": ["tech:other-deal"],
                        "fit": "fit",
                    },
                },
            )
        )

        self.assertEqual(result["pitch_basis"]["status"], "blocked")
        self.assertEqual(
            result["pitch_basis"]["out_of_scope_refs"], ["tech:other-deal"]
        )
        self.assertFalse(result["allow_pitch"])
        self.assertEqual(result["send_authority"], "unchanged")

    def test_expired_commercial_evidence_cannot_support_a_pitch(self) -> None:
        result = contract.normalize_decision(
            business_state(
                deal_context={"deal_ref": "DEAL-SYNTH-02"},
                as_of="2026-12-07",
                evidence=[
                    {
                        "ref": "quote:expired",
                        "kind": "commercial",
                        "observed_on": "2026-11-01",
                        "valid_until": "2026-12-06",
                        "applies_to": "DEAL-SYNTH-02",
                    }
                ],
                customer_understanding={
                    "need": {
                        "status": "evidence",
                        "statement": "客户需要当前有效报价",
                        "evidence_refs": ["customer:1"],
                    },
                    "value": {
                        "status": "evidence",
                        "statement": "历史报价覆盖客户要求",
                        "evidence_refs": ["quote:expired"],
                        "fit": "fit",
                    },
                },
            )
        )

        self.assertEqual(result["evidence"][0]["effective_status"], "expired")
        self.assertEqual(result["pitch_basis"]["status"], "blocked")
        self.assertFalse(result["allow_pitch"])
        self.assertEqual(result["solvra_decision"], "review")

    def test_current_in_scope_technical_evidence_supports_matching_value(self) -> None:
        result = contract.normalize_decision(
            business_state(
                deal_context={"deal_ref": "DEAL-SYNTH-03"},
                ict_need={"scenario": "configuration", "workload": "2U server"},
                as_of="2026-12-07",
                evidence=[
                    {
                        "ref": "tech:current",
                        "kind": "technical",
                        "observed_on": "2026-12-05",
                        "valid_until": "2026-12-31",
                        "applies_to": "DEAL-SYNTH-03",
                    }
                ],
                customer_understanding={
                    "need": {
                        "status": "evidence",
                        "statement": "客户需要一台 2U 服务器",
                        "evidence_refs": ["customer:1"],
                    },
                    "value": {
                        "status": "evidence",
                        "statement": "当前技术证据支持该产品匹配",
                        "evidence_refs": ["tech:current"],
                        "fit": "fit",
                    },
                },
            )
        )

        self.assertEqual(result["pitch_basis"]["status"], "allowed")
        self.assertTrue(result["allow_pitch"])
        self.assertEqual(result["solvra_decision"], "draft")
        self.assertEqual(result["send_authority"], "unchanged")

    def test_unrelated_old_dependencies_do_not_block_a_relationship_turn(self) -> None:
        dependencies = [
            {
                "job_id": "JOB-INVENTORY-01",
                "kind": "inventory",
                "owner": "inventory",
                "feedback_due": "2026-12-07 15:00",
                "announced": True,
                "status": "pending",
                "relevant_to_current_turn": False,
            },
            {
                "job_id": "JOB-LOGISTICS-01",
                "kind": "logistics",
                "owner": "logistics",
                "feedback_due": "2026-12-07 17:00",
                "announced": True,
                "status": "pending",
                "relevant_to_current_turn": False,
            },
        ]
        result = contract.normalize_decision(
            business_state(
                turn_kind="relationship",
                pending_dependencies=dependencies,
                customer_understanding={
                    "observed_customer_fact": "客户主动分享周末去爬山",
                    "next_relationship_action": "自然回应爬山这件事，不追问订单",
                },
            )
        )

        self.assertEqual(result["mode"], "relationship_connection")
        self.assertTrue(result["allow_customer_draft"])
        self.assertEqual(len(result["pending_dependencies"]), 2)
        self.assertEqual(
            [item["job_id"] for item in result["pending_dependencies"]],
            ["JOB-INVENTORY-01", "JOB-LOGISTICS-01"],
        )

    def test_a_relevant_conflicting_dependency_forces_human_review(self) -> None:
        result = contract.normalize_decision(
            business_state(
                pending_dependencies=[
                    {
                        "job_id": "JOB-CONFLICT-01",
                        "kind": "commercial",
                        "owner": "commercial",
                        "feedback_due": "2026-12-07 16:00",
                        "announced": True,
                        "status": "conflict",
                        "relevant_to_current_turn": True,
                    }
                ]
            )
        )

        self.assertEqual(result["solvra_decision"], "review")
        self.assertFalse(result["allow_customer_draft"])
        self.assertEqual(result["handoff_owner"], "commercial")

    def test_query_capabilities_require_real_system_authorization(self) -> None:
        capabilities = (
            "request_technical_verification",
            "request_configuration",
            "request_quote_check",
            "request_inventory_check",
            "request_logistics_check",
            "request_contract_review",
        )
        for capability in capabilities:
            with self.subTest(capability=capability):
                result = contract.normalize_decision(
                    business_state(
                        agent_request={
                            "capability": capability,
                            "scope": "DEAL-SYNTH-04",
                        }
                    )
                )
                action = result["next_agent_action"]
                self.assertEqual(action["capability"], capability)
                self.assertFalse(action["operation_allowed"])
                self.assertTrue(action["authorization_required"])
                self.assertEqual(result["send_authority"], "unchanged")

    def test_query_capabilities_require_a_non_empty_scope(self) -> None:
        for capability in sorted(contract.QUERY_CAPABILITIES):
            with self.subTest(capability=capability):
                with self.assertRaisesRegex(ValueError, "scope is required"):
                    contract.normalize_decision(
                        business_state(agent_request={"capability": capability})
                    )

    def test_draft_and_passive_agent_actions_do_not_require_operation_authorization(self) -> None:
        for capability in ("draft_customer_message", "wait", "human_review"):
            with self.subTest(capability=capability):
                result = contract.normalize_decision(
                    business_state(
                        agent_request={"capability": capability, "scope": "DEAL-SYNTH-05"}
                    )
                )
                action = result["next_agent_action"]
                self.assertEqual(action["capability"], capability)
                self.assertTrue(action["operation_allowed"])
                self.assertFalse(action["authorization_required"])
                self.assertEqual(result["send_authority"], "unchanged")

    def test_wait_state_overrides_a_requested_query(self) -> None:
        result = contract.normalize_decision(
            business_state(
                more_parts_expected=True,
                agent_request={
                    "capability": "request_inventory_check",
                    "scope": "DEAL-SYNTH-05",
                },
            )
        )

        action = result["next_agent_action"]
        self.assertEqual(result["solvra_decision"], "wait")
        self.assertEqual(action["capability"], "wait")
        self.assertTrue(action["operation_allowed"])
        self.assertFalse(action["authorization_required"])
        self.assertIn("overrides", action["reason"])

    def test_review_state_overrides_a_requested_query(self) -> None:
        result = contract.normalize_decision(
            business_state(
                state_conflict=True,
                agent_request={
                    "capability": "request_quote_check",
                    "scope": "DEAL-SYNTH-05",
                },
            )
        )

        action = result["next_agent_action"]
        self.assertEqual(result["solvra_decision"], "review")
        self.assertEqual(action["capability"], "human_review")
        self.assertTrue(action["operation_allowed"])
        self.assertFalse(action["authorization_required"])
        self.assertIn("overrides", action["reason"])

    def test_status_question_routes_inventory_dependency_to_a_bounded_query(self) -> None:
        result = contract.normalize_decision(
            business_state(
                customer_asked_status=True,
                pending_dependencies=[
                    {
                        "job_id": "JOB-INVENTORY-02",
                        "kind": "inventory",
                        "owner": "inventory",
                        "feedback_due": "2026-12-07 15:00",
                        "announced": True,
                        "status": "pending",
                        "relevant_to_current_turn": True,
                    }
                ],
            )
        )

        action = result["next_agent_action"]
        self.assertEqual(action["capability"], "request_inventory_check")
        self.assertEqual(action["scope"], "JOB-INVENTORY-02")
        self.assertFalse(action["operation_allowed"])
        self.assertTrue(action["authorization_required"])

    def test_quote_and_delivery_scenarios_route_to_the_right_agent_capability(self) -> None:
        quote = contract.normalize_decision(
            business_state(ict_need={"scenario": "quote", "quantity": 2})
        )
        self.assertEqual(
            quote["next_agent_action"]["capability"], "request_quote_check"
        )

        inventory = contract.normalize_decision(
            business_state(
                ict_need={"scenario": "inventory_delivery", "quantity": 2}
            )
        )
        self.assertEqual(
            inventory["next_agent_action"]["capability"], "request_inventory_check"
        )

        logistics = contract.normalize_decision(
            business_state(
                ict_need={
                    "scenario": "inventory_delivery",
                    "quantity": 2,
                    "delivery_target": "2026-12-08 10:00",
                }
            )
        )
        self.assertEqual(
            logistics["next_agent_action"]["capability"], "request_logistics_check"
        )

    def test_unknown_agent_capability_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            contract.normalize_decision(
                business_state(
                    agent_request={"capability": "place_order", "scope": "DEAL-SYNTH-06"}
                )
            )


if __name__ == "__main__":
    unittest.main()
