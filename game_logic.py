"""Rules and state management for Terminal Quest."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil


@dataclass(frozen=True)
class Difficulty:
    name: str
    starting_health: int
    starting_minutes: int
    starting_reputation: int
    time_multiplier: float
    description: str


DIFFICULTIES = {
    "easy": Difficulty("Easy", 95, 145, 65, 0.8, "More runway, gentler pager math."),
    "normal": Difficulty("Normal", 80, 120, 50, 1.0, "A realistic Friday with a suspiciously calm dashboard."),
    "hard": Difficulty("Hard", 70, 105, 42, 1.2, "Less time, sharper consequences, same coffee."),
}


@dataclass(frozen=True)
class Outcome:
    key: str
    label: str
    consequence: str
    health_delta: int
    reputation_delta: int
    time_cost: int
    score_delta: int
    rolled_back: bool = False


@dataclass(frozen=True)
class Scenario:
    key: str
    title: str
    briefing: str
    options: tuple[Outcome, ...]


@dataclass(frozen=True)
class Ending:
    key: str
    title: str
    body: str
    grade: str


@dataclass
class ChoiceResult:
    consequence: str
    health_delta: int
    reputation_delta: int
    time_spent: int
    score_delta: int


@dataclass
class GameState:
    difficulty: Difficulty
    health: int
    minutes: int
    reputation: int
    score: int = 0
    decisions_made: int = 0
    rolled_back: bool = False

    @property
    def is_over(self) -> bool:
        return self.health <= 0 or self.minutes <= 0 or self.reputation <= 0


def new_game(difficulty: str = "normal") -> GameState:
    """Create a fresh state, accepting difficulty names case-insensitively."""
    key = difficulty.strip().lower()
    if key not in DIFFICULTIES:
        raise ValueError(f"Unknown difficulty: {difficulty!r}")
    settings = DIFFICULTIES[key]
    return GameState(
        difficulty=settings,
        health=settings.starting_health,
        minutes=settings.starting_minutes,
        reputation=settings.starting_reputation,
    )


def apply_choice(state: GameState, scenario: Scenario, choice_key: str) -> ChoiceResult:
    """Apply one valid option to a game state and return its recorded result."""
    normalized = choice_key.strip().lower()
    outcome = next((item for item in scenario.options if item.key == normalized), None)
    if outcome is None:
        allowed = ", ".join(item.key.upper() for item in scenario.options)
        raise ValueError(f"Choose one of: {allowed}")
    if state.is_over:
        raise ValueError("This incident has ended. Start a new run to continue.")

    previous_health = state.health
    previous_reputation = state.reputation
    time_spent = min(state.minutes, ceil(outcome.time_cost * state.difficulty.time_multiplier))
    state.health = max(0, min(100, state.health + outcome.health_delta))
    state.reputation = max(0, min(100, state.reputation + outcome.reputation_delta))
    state.minutes = max(0, state.minutes - time_spent)
    state.score += outcome.score_delta
    state.decisions_made += 1
    state.rolled_back = state.rolled_back or outcome.rolled_back

    return ChoiceResult(
        consequence=outcome.consequence,
        health_delta=state.health - previous_health,
        reputation_delta=state.reputation - previous_reputation,
        time_spent=time_spent,
        score_delta=outcome.score_delta,
    )


def ending_key(state: GameState) -> str:
    """Select the ending reached by the current state."""
    if state.minutes <= 0:
        return "time_expired"
    if state.health <= 0:
        return "service_down"
    if state.reputation <= 0:
        return "reputation_burned"
    if state.score >= 650 and state.health >= 75 and state.reputation >= 65:
        return "heroic_recovery"
    if state.rolled_back and state.health >= 35:
        return "rollback_victory"
    if state.health >= 55 and state.reputation >= 40:
        return "stable_enough"
    return "monday_problem"


def rank_for_score(score: int) -> str:
    """Return a short, mildly judgmental score rank."""
    if score >= 750:
        return "Principal Pager Whisperer"
    if score >= 550:
        return "Senior Incident Wrangler"
    if score >= 350:
        return "Competent, Somehow"
    if score >= 150:
        return "Ticket Archaeologist"
    return "Friday's Root Cause"
