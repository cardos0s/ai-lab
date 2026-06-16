from __future__ import annotations

from elo_model_example import EloModel
from worldcup_2026_data import GROUPS, RATINGS
from worldcup_simulator import run_world_cup


def test_all_48_teams_have_ratings() -> None:
    teams = [t for group in GROUPS.values() for t in group]
    assert len(teams) == 48
    assert all(t in RATINGS for t in teams)


def test_no_duplicate_teams() -> None:
    teams = [t for group in GROUPS.values() for t in group]
    assert len(teams) == len(set(teams))


def test_title_probabilities_sum_to_one() -> None:
    result = run_world_cup(GROUPS, EloModel(RATINGS), runs=3000)
    assert abs(sum(result.title_probabilities.values()) - 1.0) < 1e-9


def test_no_team_dominates_with_48() -> None:
    result = run_world_cup(GROUPS, EloModel(RATINGS), runs=5000)
    top_prob = next(iter(result.title_probabilities.values()))
    assert top_prob < 0.25


def test_stronger_team_wins_more_often() -> None:
    result = run_world_cup(GROUPS, EloModel(RATINGS), runs=5000)
    probs = result.title_probabilities
    assert probs.get("Argentina", 0) > probs.get("Haiti", 0)


def test_deterministic_with_seed() -> None:
    a = run_world_cup(GROUPS, EloModel(RATINGS), runs=2000, seed=11)
    b = run_world_cup(GROUPS, EloModel(RATINGS), runs=2000, seed=11)
    assert a.title_probabilities == b.title_probabilities