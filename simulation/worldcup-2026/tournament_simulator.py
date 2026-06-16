from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Callable, Protocol

import numpy as np


class MatchModel(Protocol):
    def win_draw_loss(self, home: str, away: str) -> tuple[float, float, float]:
        ...


@dataclass(frozen=True)
class Match:
    home: str
    away: str


@dataclass(frozen=True)
class GroupTable:
    name: str
    teams: tuple[str, ...]


@dataclass(frozen=True)
class TournamentResult:
    title_probabilities: dict[str, float]
    final_appearance_probabilities: dict[str, float]
    runs: int


def _resolve_group_stage(
    group: GroupTable,
    model: MatchModel,
    rng: np.random.Generator,
) -> tuple[str, str]:
    points = {team: 0 for team in group.teams}
    goal_diff = {team: 0 for team in group.teams}
    for i, home in enumerate(group.teams):
        for away in group.teams[i + 1 :]:
            w, d, _ = model.win_draw_loss(home, away)
            roll = rng.random()
            if roll < w:
                points[home] += 3
                goal_diff[home] += 1
                goal_diff[away] -= 1
            elif roll < w + d:
                points[home] += 1
                points[away] += 1
            else:
                points[away] += 3
                goal_diff[away] += 1
                goal_diff[home] -= 1
    ranked = sorted(
        group.teams,
        key=lambda t: (points[t], goal_diff[t], rng.random()),
        reverse=True,
    )
    return ranked[0], ranked[1]


def _resolve_knockout(
    home: str,
    away: str,
    model: MatchModel,
    rng: np.random.Generator,
) -> str:
    w, d, _ = model.win_draw_loss(home, away)
    roll = rng.random()
    if roll < w:
        return home
    if roll < w + d:
        return home if rng.random() < 0.5 else away
    return away


def simulate_once(
    groups: list[GroupTable],
    bracket: Callable[[dict[str, tuple[str, str]]], list[tuple[str, str]]],
    model: MatchModel,
    rng: np.random.Generator,
) -> tuple[str, tuple[str, str]]:
    qualified = {g.name: _resolve_group_stage(g, model, rng) for g in groups}
    round_teams = [t for pair in bracket(qualified) for t in pair]
    final_pair: tuple[str, str] | None = None
    while len(round_teams) > 1:
        winners: list[str] = []
        for i in range(0, len(round_teams), 2):
            home, away = round_teams[i], round_teams[i + 1]
            if len(round_teams) == 2:
                final_pair = (home, away)
            winners.append(_resolve_knockout(home, away, model, rng))
        round_teams = winners
    champion = round_teams[0]
    return champion, final_pair if final_pair else (champion, champion)


def run_tournament(
    groups: list[GroupTable],
    bracket: Callable[[dict[str, tuple[str, str]]], list[tuple[str, str]]],
    model: MatchModel,
    runs: int = 10_000,
    seed: int = 42,
) -> TournamentResult:
    rng = np.random.default_rng(seed)
    champions: Counter[str] = Counter()
    finalists: Counter[str] = Counter()
    for _ in range(runs):
        champion, final_pair = simulate_once(groups, bracket, model, rng)
        champions[champion] += 1
        finalists[final_pair[0]] += 1
        finalists[final_pair[1]] += 1
    titles = {team: count / runs for team, count in champions.most_common()}
    finals = {team: count / runs for team, count in finalists.most_common()}
    return TournamentResult(
        title_probabilities=titles,
        final_appearance_probabilities=finals,
        runs=runs,
    )
