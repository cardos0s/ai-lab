from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

import numpy as np

from tournament_simulator import MatchModel


@dataclass
class _TeamStanding:
    team: str
    points: int = 0
    goal_diff: int = 0
    group: str = ""


def _play_match(
    home: str,
    away: str,
    model: MatchModel,
    rng: np.random.Generator,
) -> tuple[int, int, int, int]:
    w, d, _ = model.win_draw_loss(home, away)
    roll = rng.random()
    if roll < w:
        return 3, 0, 1, -1
    if roll < w + d:
        return 1, 1, 0, 0
    return 0, 3, -1, 1


def _run_group(
    name: str,
    teams: tuple[str, str, str, str],
    model: MatchModel,
    rng: np.random.Generator,
) -> list[_TeamStanding]:
    table = {t: _TeamStanding(t, group=name) for t in teams}
    for i, home in enumerate(teams):
        for away in teams[i + 1 :]:
            hp, ap, hgd, agd = _play_match(home, away, model, rng)
            table[home].points += hp
            table[away].points += ap
            table[home].goal_diff += hgd
            table[away].goal_diff += agd
    return sorted(
        table.values(),
        key=lambda s: (s.points, s.goal_diff, rng.random()),
        reverse=True,
    )


def _knockout(home: str, away: str, model: MatchModel, rng: np.random.Generator) -> str:
    w, d, _ = model.win_draw_loss(home, away)
    roll = rng.random()
    if roll < w:
        return home
    if roll < w + d:
        return home if rng.random() < 0.5 else away
    return away


def _simulate_once(
    groups: dict[str, tuple[str, str, str, str]],
    model: MatchModel,
    rng: np.random.Generator,
) -> tuple[str, str]:
    standings = {name: _run_group(name, teams, model, rng) for name, teams in groups.items()}
    qualified: list[str] = []
    thirds: list[_TeamStanding] = []
    for table in standings.values():
        qualified.append(table[0].team)
        qualified.append(table[1].team)
        thirds.append(table[2])
    best_thirds = sorted(thirds, key=lambda s: (s.points, s.goal_diff, rng.random()), reverse=True)[:8]
    qualified.extend(s.team for s in best_thirds)

    rng.shuffle(qualified)
    round_teams = qualified
    final_pair = (qualified[0], qualified[1])
    while len(round_teams) > 1:
        winners: list[str] = []
        for i in range(0, len(round_teams), 2):
            home, away = round_teams[i], round_teams[i + 1]
            if len(round_teams) == 2:
                final_pair = (home, away)
            winners.append(_knockout(home, away, model, rng))
        round_teams = winners
    return round_teams[0], final_pair[0] if final_pair[0] != round_teams[0] else final_pair[1]


@dataclass(frozen=True)
class WorldCupResult:
    title_probabilities: dict[str, float]
    runner_up_probabilities: dict[str, float]
    runs: int


def run_world_cup(
    groups: dict[str, tuple[str, str, str, str]],
    model: MatchModel,
    runs: int = 20_000,
    seed: int = 42,
) -> WorldCupResult:
    rng = np.random.default_rng(seed)
    champions: Counter[str] = Counter()
    runners: Counter[str] = Counter()
    for _ in range(runs):
        champion, runner_up = _simulate_once(groups, model, rng)
        champions[champion] += 1
        runners[runner_up] += 1
    titles = {t: c / runs for t, c in champions.most_common()}
    seconds = {t: c / runs for t, c in runners.most_common()}
    return WorldCupResult(title_probabilities=titles, runner_up_probabilities=seconds, runs=runs)