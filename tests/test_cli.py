import io
import os
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

from main import main, run
from terminal_ui import Theme, render_header


class CliTests(unittest.TestCase):
    def test_invalid_menu_and_choice_input_are_handled_then_game_completes(self):
        answers = iter([
            "x", "1", "9", "2",  # bad menu, then difficulty selection
            "?", "x", "a",         # help, invalid choice, valid choice
            *(["a"] * 9),            # remaining incidents
            "maybe", "n",            # reject invalid replay input, then quit
        ])
        output = io.StringIO()

        def fake_input(_prompt=""):
            return next(answers)

        with redirect_stdout(output):
            status = run(fake_input, lambda *parts: print(*parts, file=output), color=False)
        text = output.getvalue()
        self.assertEqual(status, 0)
        self.assertIn("Please choose 1, 2, or 3.", text)
        self.assertIn("Please enter 1, 2, 3, or M.", text)
        self.assertIn("HOW TO SURVIVE THE INCIDENT", text)
        self.assertIn("ENDING", text)
        self.assertIn("Please answer Y or N.", text)

    def test_menu_help_waits_before_returning(self):
        answers = iter(["2", "", "3"])
        output = io.StringIO()

        def fake_input(_prompt=""):
            return next(answers)

        with redirect_stdout(output):
            status = run(fake_input, lambda *parts: print(*parts, file=output), color=False)
        self.assertEqual(status, 0)
        self.assertIn("HOW TO SURVIVE THE INCIDENT", output.getvalue())

    def test_no_color_environment_and_narrow_terminal_are_supported(self):
        with patch.dict(os.environ, {}):
            os.environ.pop("NO_COLOR", None)
            with patch("sys.stdout", SimpleNamespace(isatty=lambda: True)):
                self.assertTrue(Theme().enabled)
                os.environ["NO_COLOR"] = "1"
                self.assertFalse(Theme().enabled)

        lines = []
        with patch("terminal_ui.shutil.get_terminal_size", return_value=SimpleNamespace(columns=50)):
            render_header(Theme(False), lambda line="": lines.append(line))
        self.assertIn("TERMINAL QUEST", lines[0])

    def test_keyboard_interrupt_exits_cleanly(self):
        output = io.StringIO()
        with patch("builtins.input", side_effect=KeyboardInterrupt), redirect_stdout(output):
            status = main(["--no-color"])
        self.assertEqual(status, 130)
        self.assertIn("Shift ended early", output.getvalue())

    def test_end_of_input_exits_cleanly(self):
        output = io.StringIO()
        with patch("builtins.input", side_effect=EOFError), redirect_stdout(output):
            status = main(["--no-color"])
        self.assertEqual(status, 130)
        self.assertIn("Shift ended early", output.getvalue())

    def test_replay_starts_a_fresh_run(self):
        answers = iter(["1", "2", *(["a"] * 10), "y", "1", "2", *(["a"] * 10), "n"])
        output = io.StringIO()

        def fake_input(_prompt=""):
            return next(answers)

        with redirect_stdout(output):
            status = run(fake_input, lambda *parts: print(*parts, file=output), color=False)
        text = output.getvalue()
        self.assertEqual(status, 0)
        self.assertEqual(text.count("INCIDENT 10/10"), 2)
        self.assertEqual(text.count("Final score:"), 2)

    def test_poor_choices_end_the_run_when_reputation_reaches_zero(self):
        answers = iter(["1", "2", *(["c"] * 4), "n"])
        output = io.StringIO()

        def fake_input(_prompt=""):
            return next(answers)

        with redirect_stdout(output):
            run(fake_input, lambda *parts: print(*parts, file=output), color=False)
        text = output.getvalue()
        self.assertIn("ENDING F: The Postmortem Has a Calendar Invite", text)
        self.assertIn("DECISIONS 4", text)


if __name__ == "__main__":
    unittest.main()
