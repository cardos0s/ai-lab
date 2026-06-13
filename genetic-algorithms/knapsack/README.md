# 🧬 Algoritmo Genético — Problema da Mochila

Implementação em **Python** de um Algoritmo Genético (AG) para resolver o clássico **Problema da Mochila** (*Knapsack Problem*): selecionar a combinação de itens que maximiza o valor total sem estourar o peso máximo.

## Funcionalidades
- **Representação binária** — cromossomos são listas de bits (presença/ausência de cada item)
- **Seleção por roleta** — probabilidade de reprodução proporcional ao fitness
- **Prevenção de auto-cruzamento** — garante pais diferentes no crossover
- **Crossover de um ponto** e **mutação** com taxa configurável (padrão 5%)
- **Visualização** — gráfico evolutivo da média de valor da população por geração (matplotlib)

## Arquivos
| Arquivo | Papel |
|---|---|
| `genetic2020.py` | Núcleo do AG — `population`, `fitness`, `selecao_roleta`, `evolve`, etc. |
| `MochilaAG.py` | Configuração do problema, execução das gerações e plotagem |

## Rodando
```bash
pip install matplotlib
python MochilaAG.py
```

Saída: log do valor médio na mochila por geração + gráfico de evolução.

## Conceitos demonstrados
- Meta-heurística evolutiva (seleção, crossover, mutação)
- Modelagem de um problema de otimização combinatória NP-difícil
- Convergência populacional ao longo das gerações
