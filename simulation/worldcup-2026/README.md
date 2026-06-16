# 🏆 World Cup 2026 — previsão por Elo + Monte Carlo

Estima as probabilidades de título da Copa do Mundo de 2026 (48 seleções) combinando um **modelo Elo** com **simulação de Monte Carlo** do torneio inteiro.

## Como funciona

```
Ratings Elo  ──►  modelo de partida (win/draw/loss)  ──►  simula o torneio N vezes  ──►  % de título
```

1. **Modelo Elo** ([`elo_model_example.py`](./elo_model_example.py)) — a partir do rating de cada seleção, calcula a probabilidade de vitória/empate/derrota de um confronto. A fórmula é a clássica do Elo (`1 / (1 + 10^((rb-ra)/400))`), com um termo de empate proporcional ao equilíbrio do jogo.
2. **Simulação de Monte Carlo** ([`worldcup_simulator.py`](./worldcup_simulator.py)) — roda o torneio completo (fase de grupos + mata-mata) **dezenas de milhares de vezes**, sorteando cada resultado segundo as probabilidades do modelo.
3. **Probabilidade de título** — a fração de simulações em que cada seleção foi campeã.

## Rodando

```bash
pip install -r requirements.txt
python run_worldcup_2026.py
```

Saída (exemplo, 30.000 simulações):

```
Probabilidade de TITULO (top 15):
  Argentina           11.9%  ##############
  Espanha             10.8%  #############
  Franca              10.4%  ############
  Inglaterra           7.9%  #########
  Portugal             7.4%  #########
  Brasil               7.0%  ########
  ...
Favorito: Argentina com apenas 11.9% de chance de titulo.
Com 48 selecoes, nem o favorito passa de ~1 em 6.
```

## A lição que o número conta

O resultado mais interessante não é "quem ganha" — é que **nem o favorito passa de ~1 em 6** de chance de título. Com 48 seleções e o acaso de um mata-mata, a incerteza é enorme. O projeto é, no fundo, uma demonstração de que **probabilidade não é previsão**: o modelo não diz quem vai ganhar, diz o quão incerto o torneio é.

## Estrutura

| Arquivo | Papel |
|---|---|
| `elo_model_example.py` | Modelo Elo → probabilidade de win/draw/loss |
| `worldcup_2026_data.py` | Dados: grupos e ratings das 48 seleções |
| `tournament_simulator.py` | Motor de simulação de um torneio (grupos + mata-mata) |
| `worldcup_simulator.py` | Orquestra as N simulações e agrega as probabilidades |
| `run_worldcup_2026.py` | Runner — roda e imprime o ranking |
| `test_*.py` | Testes (pytest) — `12 passed` |

## Testes

```bash
pytest
```
✅ **12/12 testes** — validam que há 48 seleções sem duplicatas, que as probabilidades do Elo somam 1, e que a simulação produz um campeão válido.

## Conceitos demonstrados
- **Sistema de rating Elo** aplicado a previsão esportiva
- **Método de Monte Carlo** — estimar probabilidades por simulação repetida
- Modelagem de incerteza e a diferença entre **probabilidade** e **previsão**
