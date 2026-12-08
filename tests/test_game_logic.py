import unittest
from dataclasses import replace

from game_logic import DIFFICULTIES, apply_choice, ending_key, new_game, rank_for_score
from story import ENDINGS, SCENARIOS


class GameLogicTests(unittest.TestCase):
    def test_game_has_ten_incidents_and_required_topics(self):
        self.assertGreaterEqual(len(SCENARIOS), 10)
        keys = {scenario.key for scenario in SCENARIOS}
        self.assertTrue({"kubernetes", "database", "memory_leak", "dns", "bad_deploy", "certificate"}.issubset(keys))

    def test_difficulties_have_different_starting_resources(self):
        easy, normal, hard = (new_game(level) for level in ("easy", "normal", "hard"))
        self.assertGreater(easy.minutes, normal.minutes)
        self.assertGreater(normal.minutes, hard.minutes)
        self.assertGreater(easy.health, hard.health)

    def test_invalid_difficulty_and_choice_are_rejected(self):
        with self.assertRaises(ValueError):
            new_game("impossible")
        with self.assertRaises(ValueError):
            apply_choice(new_game(), SCENARIOS[0], "z")

    def test_choice_updates_resources_rollback_score_and_decision_count(self):
        state = new_game("normal")
        record = apply_choice(state, SCENARIOS[1], "a")
        self.assertEqual(state.health, 94)
        self.assertEqual(state.reputation, 60)
        self.assertEqual(state.minutes, 112)
        self.assertEqual(state.score, 95)
        self.assertTrue(state.rolled_back)
        self.assertEqual(record.consequence, SCENARIOS[1].options[0].consequence)
        self.assertEqual(state.decisions_made, 1)

    def test_resource_values_are_clamped_and_time_cannot_go_negative(self):
        state = new_game("normal")
        state.minutes = 1
        state.health = 99
        state.reputation = 98
        apply_choice(state, SCENARIOS[1], "a")
        self.assertEqual(state.health, 100)
        self.assertEqual(state.reputation, 100)
        self.assertEqual(state.minutes, 0)
        self.assertTrue(state.is_over)
        with self.assertRaises(ValueError):
            apply_choice(state, SCENARIOS[2], "a")

    def test_endings_cover_distinct_outcomes(self):
        states = [new_game() for _ in range(7)]
        states[0].score, states[0].health, states[0].reputation = 700, 80, 70
        states[1].rolled_back = True
        states[2].health, states[2].reputation = 55, 40
        states[3].health = 35
        states[4].minutes = 0
        states[5].health = 0
        states[6].reputation = 0
        keys = [ending_key(state) for state in states]
        self.assertEqual(len(set(keys)), 7)
        self.assertEqual(set(keys), set(ENDINGS))

    def test_every_ending_is_reachable_through_playable_choices(self):
        reachable = set()
        expected = set(ENDINGS)

        def explore(state, scenario_index):
            if reachable == expected:
                return
            if state.is_over or scenario_index == len(SCENARIOS):
                reachable.add(ending_key(state))
                return
            scenario = SCENARIOS[scenario_index]
            for outcome in scenario.options:
                branch = replace(state)
                apply_choice(branch, scenario, outcome.key)
                explore(branch, scenario_index + 1)
                if reachable == expected:
                    return

        for difficulty in DIFFICULTIES:
            explore(new_game(difficulty), 0)
            if reachable == expected:
                break

        self.assertEqual(reachable, expected)

    def test_score_rank(self):
        self.assertEqual(rank_for_score(750), "Principal Pager Whisperer")
        self.assertEqual(rank_for_score(0), "Friday's Root Cause")


if __name__ == "__main__":
    unittest.main()
