from __future__ import annotations

import numpy as np

from elo_model_example import EloModel, _example_bracket
from tournament_simulator import GroupTable, run_tournament, simulate_once


def _build_groups(ratings: dict[str, float]) -> list[GroupTable]:
    teams = list(ratings.keys())
    return [
        GroupTable("A", tuple(teams[0:4])),
        GroupTable("B", tuple(teams[4:8])),
        GroupTable("C", tuple(teams[8:12])),
        GroupTable("D", tuple(teams[12:16])),
    ]


def _ratings() -> dict[str, float]:
    return {f"T{i:02d}": 1800 + i * 10 for i in range(16)}


def test_win_draw_loss_sums_to_one() -> None:
    model = EloModel(_ratings())
    w, d, loss = model.win_draw_loss("T15", "T00")
    assert abs(w + d + loss - 1.0) < 1e-9


def test_stronger_team_has_higher_win_probability() -> None:
    model = EloModel(_ratings())
    strong_w, _, _ = model.win_draw_loss("T15", "T00")
    weak_w, _, _ = model.win_draw_loss("T00", "T15")
    assert strong_w > weak_w


def test_title_probabilities_sum_to_one() -> None:
    ratings = _ratings()
    result = run_tournament(_build_groups(ratings), _example_bracket, EloModel(ratings), runs=2000)
    assert abs(sum(result.title_probabilities.values()) - 1.0) < 1e-9


def test_favorite_never_dominates() -> None:
    ratings = _ratings()
    result = run_tournament(_build_groups(ratings), _example_bracket, EloModel(ratings), runs=5000)
    top_prob = next(iter(result.title_probabilities.values()))
    assert top_prob < 0.5


def test_simulation_is_deterministic_with_seed() -> None:
    ratings = _ratings()
    groups = _build_groups(ratings)
    a = run_tournament(groups, _example_bracket, EloModel(ratings), runs=1000, seed=7)
    b = run_tournament(groups, _example_bracket, EloModel(ratings), runs=1000, seed=7)
    assert a.title_probabilities == b.title_probabilities


def test_single_simulation_returns_valid_champion() -> None:
    ratings = _ratings()
    rng = np.random.default_rng(0)
    champion, final_pair = simulate_once(_build_groups(ratings), _example_bracket, EloModel(ratings), rng)
    assert champion in ratings
    assert champion in final_pair
