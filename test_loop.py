"""Tests for the parts that must never depend on a model. No API key needed: python -m unittest"""
import json
import unittest
from types import SimpleNamespace

from loop import HANDOFF, Draft, Problem, Verdict, answer, check_facts

RECORD = json.load(open("cases.json"))["conversations"][0]["record"]


class FakeClaude:
    """Hands back scripted answers in order, and keeps what it was sent."""

    def __init__(self, *answers):
        self.answers, self.sent, self.messages = list(answers), [], self

    def parse(self, **request):
        self.sent.append(request["messages"][0]["content"])
        out = self.answers.pop(0)
        return SimpleNamespace(stop_reason="end_turn" if out else "refusal", parsed_output=out)


def draft(reply, **facts):
    return Draft(facts_used=[{"field": k.replace("__", "."), "value": v} for k, v in facts.items()], reply=reply)


FINE = Verdict(problems=[])


class Loop(unittest.TestCase):
    def test_wrong_fact_is_caught_without_a_model(self):
        self.assertIn("order.total is 64.00", check_facts(draft("Hi", order__total="46.00"), RECORD, "")[0])

    def test_made_up_number_is_caught(self):
        self.assertTrue(check_facts(draft("You'll get $99 back."), RECORD, ""))
        self.assertFalse(check_facts(draft("You'll get $64 back."), RECORD, ""))

    def test_good_draft_is_sent(self):
        self.assertEqual(answer(FakeClaude(draft("Sure."), FINE), RECORD, "Hi")["reply"], "Sure.")

    def test_objection_without_a_real_quote_cannot_block(self):
        lie = Verdict(problems=[Problem(quote="free courier", why="not in policy")])
        self.assertEqual(answer(FakeClaude(draft("Sure."), lie), RECORD, "Hi")["sent_by"], "claude")

    def test_blocked_draft_is_rewritten_with_the_reason(self):
        no = Verdict(problems=[Problem(quote="free courier", why="not in policy")])
        claude = FakeClaude(draft("We send a free courier."), no, draft("You can return it."), FINE)
        self.assertEqual(answer(claude, RECORD, "Hi")["reply"], "You can return it.")
        self.assertIn("not in policy", claude.sent[2])

    def test_three_bad_drafts_go_to_a_person(self):
        result = answer(FakeClaude(*[draft("That's $99.")] * 3), RECORD, "Hi")
        self.assertEqual((result["reply"], len(result["tries"])), (HANDOFF, 3))

    def test_refusal_goes_to_a_person(self):
        self.assertEqual(answer(FakeClaude(None), RECORD, "Hi")["reply"], HANDOFF)


if __name__ == "__main__":
    unittest.main()
