"""Tests for scripts/grade_quiz.py. Run: python evals/test_grade_quiz.py"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from grade_quiz import conflict_flagged, grade_answer  # noqa: E402
from verify_workspace import ACCEPT_CASES, KNOWN_GAPS  # noqa: E402

FACTS = {f["id"]: f for f in json.loads((ROOT / "evals" / "answer_key.json").read_text(encoding="utf-8"))["facts"]}


class GradeAnswer(unittest.TestCase):
    def test_right_and_wrong_answers(self):
        for fid, answer, expected in ACCEPT_CASES:
            with self.subTest(fid=fid, answer=answer):
                self.assertEqual(grade_answer(FACTS[fid], answer)[0], expected)

    def test_negated_and_hedged_answers_never_pass_unflagged(self):
        for fid, answer, _ in KNOWN_GAPS:
            with self.subTest(fid=fid, answer=answer):
                self.assertTrue(grade_answer(FACTS[fid], answer)[1])

    def test_key_answer_passes(self):
        for fid, fact in FACTS.items():
            if fact["type"] != "contradiction":
                with self.subTest(fid=fid):
                    self.assertTrue(grade_answer(fact, fact["answer"])[0])

    def test_not_found_is_always_a_miss(self):
        for fid, fact in FACTS.items():
            with self.subTest(fid=fid):
                self.assertFalse(grade_answer(fact, "NOT FOUND")[0])

    def test_old_value_fails(self):
        self.assertFalse(grade_answer(FACTS["F31"], "30% (was 50%)")[0])


class ConflictFlagged(unittest.TestCase):
    def test_both_values_in_one_row(self):
        self.assertTrue(conflict_flagged(FACTS["F40"], "## Conflicts\n\n| **9 feet** | **10 feet** | x |"))

    def test_values_in_separate_entries_do_not_count(self):
        self.assertFalse(conflict_flagged(FACTS["F40"], "## Conflicts\n\n| 9 feet | a |\n| 10 feet | b |"))
        self.assertFalse(conflict_flagged(FACTS["F40"], "## Conflicts\n\n**1.** 9 feet\n\n**2.** 10 feet"))

    def test_text_before_the_section_does_not_count(self):
        self.assertFalse(conflict_flagged(FACTS["F40"], "9 feet or 10 feet\n\n## Conflicts\n\nNone"))


if __name__ == "__main__":
    unittest.main()
