"""Command-line entry point for Terminal Quest: Production Is Down."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable

from game_logic import apply_choice, ending_key, new_game, rank_for_score
from story import ENDINGS, SCENARIOS
from terminal_ui import (
    Theme,
    clear_screen,
    render_consequence,
    render_ending,
    render_header,
    render_help,
    render_scenario,
    render_status,
)


InputFunction = Callable[[str], str]


def choose_difficulty(input_fn: InputFunction, output: Callable[..., None]) -> str | None:
    output("Select difficulty: 1) Easy  2) Normal  3) Hard  (M) Menu")
    mapping = {"1": "easy", "2": "normal", "3": "hard", "e": "easy", "n": "normal", "h": "hard"}
    while True:
        answer = input_fn("Difficulty> ").strip().lower()
        if answer in mapping:
            return mapping[answer]
        if answer in {"m", "menu"}:
            return None
        output("Please enter 1, 2, 3, or M.")


def play_game(difficulty: str, theme: Theme, input_fn: InputFunction | None = None,
              output: Callable[..., None] = print) -> None:
    if input_fn is None:
        input_fn = input
    state = new_game(difficulty)
    total = len(SCENARIOS)
    clear_screen()
    render_header(theme, output)
    output(theme.paint(f"Difficulty: {state.difficulty.name} — {state.difficulty.description}", Theme.YELLOW))
    output("Your shift ends when the incident is contained, your metrics hit zero, or the clock wins.")
    output()

    for index, scenario in enumerate(SCENARIOS, start=1):
        if state.is_over:
            break
        render_status(state, theme, output)
        render_scenario(scenario, index, total, theme, output)
        valid = {item.key for item in scenario.options}
        while True:
            answer = input_fn("Your move [A/B/C]> ").strip().lower()
            if answer in {"?", "help"}:
                render_help(theme, output)
                continue
            if answer not in valid:
                output(f"Please choose {', '.join(key.upper() for key in sorted(valid))}, or ? for help.")
                continue
            try:
                record = apply_choice(state, scenario, answer)
            except ValueError as error:
                output(str(error))
                continue
            render_consequence(record, theme, output)
            break

    ending = ENDINGS[ending_key(state)]
    render_status(state, theme, output)
    render_ending(ending, state, theme, rank_for_score(state.score), output)


def show_menu(theme: Theme, output: Callable[..., None] = print) -> None:
    render_header(theme, output)
    output(theme.paint("1) Start a new incident", Theme.BOLD, Theme.GREEN))
    output("2) Help / how to play")
    output("3) Quit (production can wait)")
    output()


def run(input_fn: InputFunction | None = None, output: Callable[..., None] = print,
        color: bool = True) -> int:
    """Run the menu and replay loop. Returns an exit status for the CLI."""
    if input_fn is None:
        input_fn = input
    theme = Theme(color)
    clear_screen()
    valid_menu_choices = {"1", "play", "start", "2", "help", "?", "3", "q", "quit", "exit"}
    while True:
        show_menu(theme, output)
        while True:
            choice = input_fn("Menu> ").strip().lower()
            if choice in valid_menu_choices:
                break
            output("Please choose 1, 2, or 3.")
        if choice in {"1", "play", "start"}:
            difficulty = choose_difficulty(input_fn, output)
            if difficulty is None:
                clear_screen()
                continue
            play_game(difficulty, theme, input_fn, output)
            while True:
                replay = input_fn("Run another incident? [Y/n]> ").strip().lower()
                if replay in {"", "y", "yes"}:
                    clear_screen()
                    break
                if replay in {"n", "no", "q", "quit"}:
                    output("Pager silenced. For now.")
                    return 0
                output("Please answer Y or N.")
            continue
        if choice in {"2", "help", "?"}:
            render_help(theme, output)
            input_fn("Press Enter to return to the menu>")
            clear_screen()
            continue
        if choice in {"3", "q", "quit", "exit"}:
            output("Pager silenced. For now.")
            return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="A sarcastic on-call production outage adventure.")
    parser.add_argument("--no-color", action="store_true", help="disable ANSI colors")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        return run(color=not args.no_color)
    except (KeyboardInterrupt, EOFError):
        print("\nPager acknowledged. Shift ended early; the postmortem will be brief.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
