"""ANSI styling and terminal rendering helpers."""

from __future__ import annotations

import os
import shutil
import sys
from collections.abc import Callable


class Theme:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled and "NO_COLOR" not in os.environ and sys.stdout.isatty()

    def paint(self, text: str, *styles: str) -> str:
        if not self.enabled:
            return text
        return f"{''.join(styles)}{text}{self.RESET}"


LOGO = r"""
 _____                  _             _   ____                      _
|_   _|__ _ __ _ __ ___ (_)_ __   __ _| | / __ \ _   _  ___  ___| |_
  | |/ _ \ '__| '_ ` _ \| | '_ \ / _` | |/ / _` | | | |/ _ \/ __| __|
  | |  __/ |  | | | | | | | | | | (_| | | | (_| | |_| |  __/\__ \ |_
  |_|\___|_|  |_| |_| |_|_|_| |_|\__,_|_|  \__,|\__,_|\___||___/\__|
                                                  |___/
              P R O D U C T I O N   I S   D O W N
"""
COMPACT_LOGO = "+----------------------+\n| TERMINAL QUEST       |\n| PRODUCTION IS DOWN   |\n+----------------------+"


def clear_screen() -> None:
    if sys.stdout.isatty():
        print("\033[2J\033[H", end="")


def render_header(theme: Theme, output: Callable[..., None] = print) -> None:
    width = shutil.get_terminal_size((80, 24)).columns
    logo = LOGO if width >= 70 else COMPACT_LOGO
    output(theme.paint(logo, Theme.CYAN, Theme.BOLD))
    output(theme.paint("MLH Global Hack Week: Open Source Week  |  Friday, 17:42", Theme.DIM))
    output()


def meter(label: str, value: int, width: int = 20) -> str:
    value = max(0, min(100, value))
    filled = round(width * value / 100)
    return f"{label:<12} [{'#' * filled}{'.' * (width - filled)}] {value:>3}%"


def render_status(state, theme: Theme, output: Callable[..., None] = print) -> None:
    health_style = Theme.GREEN if state.health >= 60 else Theme.YELLOW if state.health >= 30 else Theme.RED
    rep_style = Theme.GREEN if state.reputation >= 60 else Theme.YELLOW if state.reputation >= 30 else Theme.RED
    time_style = Theme.GREEN if state.minutes > 45 else Theme.YELLOW if state.minutes > 15 else Theme.RED
    output(theme.paint(meter("SERVER", state.health), health_style))
    output(theme.paint(f"TIME         {state.minutes:>3} min remaining", time_style))
    output(theme.paint(meter("REPUTATION", state.reputation), rep_style))
    output(theme.paint(f"SCORE        {state.score:>4} pts   |   DECISIONS {state.decisions_made}", Theme.MAGENTA))
    output()


def render_help(theme: Theme, output: Callable[..., None] = print) -> None:
    output(theme.paint("HOW TO SURVIVE THE INCIDENT", Theme.BOLD, Theme.YELLOW))
    output("Choose A, B, or C for each incident. Choices affect server health, remaining time, reputation, and score.")
    output("Type ? at a decision to see this help again. There are up to ten incidents; failed metrics can end a run early.")
    output("Easy gives more time. Hard makes every minute count. There is no autosave, which is itself a design decision.")
    output("Keyboard shortcut: Ctrl-C ends the run cleanly. Try not to do that during the database failover.")
    output()


def render_scenario(scenario, index: int, total: int, theme: Theme,
                    output: Callable[..., None] = print) -> None:
    output(theme.paint(f"INCIDENT {index}/{total}  ·  {scenario.title}", Theme.BOLD, Theme.CYAN))
    output(scenario.briefing)
    output()
    for choice in scenario.options:
        output(theme.paint(f"  {choice.key.upper()}) ", Theme.BOLD, Theme.YELLOW) + choice.label)
    output(theme.paint("     (Type ? for help)", Theme.DIM))
    output()


def render_consequence(record, theme: Theme, output: Callable[..., None] = print) -> None:
    style = Theme.RED if min(record.health_delta, record.reputation_delta, record.score_delta) < 0 else Theme.GREEN
    output(theme.paint(f"→ {record.consequence}", style))
    output(theme.paint(
        f"  Δ server {record.health_delta:+d}  |  Δ rep {record.reputation_delta:+d}  |  -{record.time_spent} min  |  {record.score_delta:+d} pts",
        Theme.DIM,
    ))
    output()


def render_ending(ending, state, theme: Theme, rank: str,
                  output: Callable[..., None] = print) -> None:
    output(theme.paint("=" * 68, Theme.CYAN))
    output(theme.paint(f"ENDING {ending.grade}: {ending.title}", Theme.BOLD, Theme.MAGENTA))
    output(ending.body)
    output()
    output(theme.paint(
        f"Final score: {state.score} ({rank})  |  Server: {state.health}%  |  Reputation: {state.reputation}%  |  Time: {state.minutes} min",
        Theme.BOLD,
    ))
    output(theme.paint("=" * 68, Theme.CYAN))
    output()
