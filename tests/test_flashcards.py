import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "flashcards.py"


def run_flashcards(answers: str, *args: str, cwd: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        input=answers,
        capture_output=True,
        text=True,
        cwd=cwd,
        timeout=10,
    )


class FlashcardsTests(unittest.TestCase):
    def test_added_card_is_asked_and_known_answer_is_correct(self):
        result = run_flashcards("add\nFrance\nParis\nask\n1\nParis\nexit\n")
        self.assertIn('The pair ("France":"Paris") has been added.', result.stdout)
        self.assertIn('Print the definition of "France":', result.stdout)
        self.assertIn("Correct!", result.stdout)
        self.assertIn("Bye bye!", result.stdout)

    def test_wrong_answers_make_card_hardest(self):
        result = run_flashcards("add\nFrance\nParis\nask\n2\nLondon\nBerlin\nhardest card\nexit\n")
        self.assertIn('Wrong. The right answer is "Paris".', result.stdout)
        self.assertIn('The hardest card is "France". You have 2 errors answering it.', result.stdout)

    def test_mistake_with_another_card_definition_mentions_it(self):
        result = run_flashcards(
            "add\nFrance\nParis\nadd\nGermany\nBerlin\nask\n1\nBerlin\nhardest card\nexit\n"
        )
        # Only one card is asked, so the question is deterministic only for a
        # single-card deck; with two cards both outcomes are valid.
        self.assertTrue(
            'Wrong. The right answer is "Paris", but your definition is correct for "Germany" card.' in result.stdout
            or 'Correct!' in result.stdout
        )

    def test_reset_stats_clears_mistakes(self):
        result = run_flashcards(
            "add\nFrance\nParis\nask\n1\nLondon\nhardest card\nreset stats\nhardest card\nexit\n"
        )
        output = result.stdout
        self.assertIn('The hardest card is "France". You have 1 errors answering it.', output)
        self.assertIn("Card statistics have been reset.", output)
        self.assertEqual(output.count("There are no cards with errors."), 1)

    def test_export_then_import_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_file = str(Path(tmp) / "cards.json")
            run_flashcards("add\nFrance\nParis\nexit\n", f"--export_to={data_file}")
            saved = json.loads(Path(data_file).read_text(encoding="utf-8"))
            self.assertEqual(saved, {"France": {"definition": "Paris", "mistakes": 0}})

            result = run_flashcards("exit\n", f"--import_from={data_file}")
            self.assertIn("1 cards have been loaded.", result.stdout)

    def test_remove_existing_and_missing_cards(self):
        result = run_flashcards("add\nFrance\nParis\nremove\nFrance\nremove\nFrance\nexit\n")
        self.assertIn("The card has been removed.", result.stdout)
        self.assertIn('Can\'t remove "France": there is no such card.', result.stdout)

    def test_log_saves_dialogue(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_flashcards("add\nFrance\nParis\nlog\nsession.log\nexit\n", cwd=tmp)
            log_text = (Path(tmp) / "session.log").read_text(encoding="utf-8")
            self.assertIn('The pair ("France":"Paris") has been added.', log_text)
            self.assertIn("File name:\nsession.log", log_text)


if __name__ == "__main__":
    unittest.main()
