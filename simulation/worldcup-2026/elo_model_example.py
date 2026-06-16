from __future__ import annotations

import numpy as np

from tournament_simulator import GroupTable, run_tournament


class EloModel:
    def __init__(self, ratings: dict[str, float], draw_base: float = 0.26) -> None:
        self._ratings = ratings
        self._draw_base = draw_base

    def win_draw_loss(self, home: str, away: str) -> tuple[float, float, float]:
        ra, rb = self._ratings[home], self._ratings[away]
        expected = 1.0 / (1.0 + 10 ** ((rb - ra) / 400.0))
        draw = self._draw_base * (1.0 - abs(expected - 0.5))
        win = expected * (1.0 - draw)
        loss = (1.0 - expected) * (1.0 - draw)
        total = win + draw + loss
        return win / total, draw / total, loss / total


def _example_bracket(qualified: dict[str, tuple[str, str]]) -> list[tuple[str, str]]:
    a1, a2 = qualified["A"]
    b1, b2 = qualified["B"]
    c1, c2 = qualified["C"]
    d1, d2 = qualified["D"]
    return [(a1, b2), (c1, d2), (b1, a2), (d1, c2)]


if __name__ == "__main__":
    ratings = {
        "Brasil": 2050, "Argentina": 2060, "Franca": 2040, "Espanha": 2030,
        "Inglaterra": 1990, "Portugal": 1980, "Alemanha": 1960, "Holanda": 1970,
        "Croacia": 1900, "Marrocos": 1910, "Uruguai": 1920, "Belgica": 1940,
        "Mexico": 1820, "EUA": 1810, "Japao": 1830, "Senegal": 1840,
    }
    teams = list(ratings.keys())
    groups = [
        GroupTable("A", tuple(teams[0:4])),
        GroupTable("B", tuple(teams[4:8])),
        GroupTable("C", tuple(teams[8:12])),
        GroupTable("D", tuple(teams[12:16])),
    ]
    model = EloModel(ratings)
    result = run_tournament(groups, _example_bracket, model, runs=20_000)

    print(f"Simulacoes: {result.runs}\n")
    print("Probabilidade de titulo (top 10):")
    for team, prob in list(result.title_probabilities.items())[:10]:
        bar = "#" * round(prob * 60)
        print(f"  {team:12s} {prob*100:5.1f}%  {bar}")

    favorite, fav_prob = next(iter(result.title_probabilities.items()))
    print(f"\nFavorito: {favorite} com {fav_prob*100:.1f}%")
    print("Repare: o favorito de 16 selecoes nao chega perto de 50%.")
