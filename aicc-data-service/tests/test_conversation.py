import unittest

from app.conversation import _nearest
from app.handbook import load_entries
from app.routers.chat import ChatAsk, answer_campus_question


def ask(question, previous=None):
    history = [] if previous is None else [{"role": "assistant", "content": previous}]
    return answer_campus_question(ChatAsk(message=question, history=history))


class ConversationTests(unittest.TestCase):
    def test_context_belongs_to_request(self):
        hours = ask("When does the library open?")
        sunday = ask("What about Sundays?", hours.text)
        self.assertEqual(sunday.place_ids, ["library"])
        self.assertIn("Monday to Sunday", sunday.text)
        self.assertIn("no exact", sunday.text)
        self.assertNotIn("library", ask("What about Sundays?").place_ids)
        self.assertIn("seven days", ask("How do I get my transcript?", hours.text).text)

    def test_language_uses_canonical_answer(self):
        hours = ask("library hours")
        rule = next(e for e in load_entries() if e["id"] == "FAC-02")
        self.assertEqual(ask("Explain it in Urdu", hours.text).text, rule["ua"])
        self.assertEqual(ask("in Roman Urdu", hours.text).text, rule["ra"])

    def test_disambiguate_by_ordinal(self):
        menu = ask("Can I skip classes and still sit the final?")
        question = menu.text.splitlines()[2][2:]
        expected = next(e["answer"] for e in load_entries() if e["q"] == question)
        self.assertEqual(ask("second one", menu.text).text, expected)
        self.assertEqual(ask("2", menu.text).text, expected)
        self.assertNotIn("pay me", ask("1", "- pay me").text)

    def test_typos_and_exceptions(self):
        typo = "How mch attendnce do I ned?"
        self.assertEqual(_nearest(typo), "ACP-01")
        self.assertIn("80%", ask(typo).text)
        self.assertIn("Dean", ask("what about 75%?", ask(typo).text).text)
        self.assertIn("20%", ask("What about medical leave?").text)

    def test_no_fabricated_card_fee_or_false_place(self):
        self.assertIn("student desk", ask("lost my ID card").text)
        self.assertNotIn("cafe", ask("where is the teacher?").place_ids)
        self.assertIn("cafe", ask("where can I eat?").place_ids)

    def test_duration_and_unknown_charges(self):
        transcript = ask("How do I get my transcript?")
        self.assertIn("seven days", ask("How long does that take?", transcript.text).text)
        self.assertIn("specific amount", ask("How much does it cost?", transcript.text).text)
        self.assertIn("80%", ask("What about 70%?", ask("attendance policy").text).text)
