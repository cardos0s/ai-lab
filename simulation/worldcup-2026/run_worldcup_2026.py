from __future__ import annotations

from elo_model_example import EloModel
from worldcup_2026_data import GROUPS, RATINGS
from worldcup_simulator import run_world_cup


def main(runs: int = 30_000) -> None:
    model = EloModel(RATINGS)
    result = run_world_cup(GROUPS, model, runs=runs)

    print(f"Copa do Mundo 2026 - {result.runs} simulacoes de Monte Carlo\n")
    print("Probabilidade de TITULO (top 15):")
    for team, prob in list(result.title_probabilities.items())[:15]:
        bar = "#" * round(prob * 120)
        print(f"  {team:18s} {prob*100:5.1f}%  {bar}")

    favorite, fav_prob = next(iter(result.title_probabilities.items()))
    print(f"\nFavorito: {favorite} com apenas {fav_prob*100:.1f}% de chance de titulo.")
    print("Com 48 selecoes, nem o favorito passa de ~1 em 6.")
    print("Probabilidade nao e previsao.")


if __name__ == "__main__":
    main()
