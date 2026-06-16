# 🎓 IA para iniciantes — uma trilha do zero

> Nunca estudou Inteligência Artificial e quer entender de verdade — sem fórmula assustadora, sem jargão jogado na sua cara? Esta trilha foi feita pra você. Cada capítulo explica **uma ideia por vez**, em linguagem simples, com analogias do dia a dia, e na ordem certa pra fazer sentido.

## Como usar

Leia **na ordem**. Cada capítulo se apoia no anterior: a gente começa no "o que é IA?" e termina entendendo, por dentro, o que faz o ChatGPT funcionar. Dá pra ler tudo numa tarde.

## A trilha

| # | Capítulo | O que você vai entender |
|---|---|---|
| 1 | [O que é IA, afinal?](./01-o-que-e-ia.md) | IA vs Machine Learning vs Deep Learning, e os 3 jeitos de aprender |
| 2 | [Como a máquina aprende](./02-como-a-maquina-aprende.md) | O mecanismo por trás de TUDO: ajustar números até errar menos |
| 3 | [Redes Neurais (RN)](./03-redes-neurais.md) | O neurônio artificial e as camadas — o tijolo de todo Deep Learning |
| 4 | [Convolucionais (CNN/RNC)](./04-redes-convolucionais.md) | As redes que **enxergam** — imagem, filtros, hierarquia de padrões |
| 5 | [Recorrentes (RNN)](./05-redes-recorrentes.md) | As redes com **memória** — texto, áudio, sequências |
| 6 | [Transformers e LLMs](./06-transformers-e-llms.md) | O que está por trás do **ChatGPT**: atenção e geração de texto |

📖 Termo difícil em qualquer capítulo? O **[Glossário](./07-glossario.md)** explica cada um em uma frase.

## O fio da meada

```
   O que é IA?  ──►  Como se aprende  ──►  Redes Neurais (a base)
                                                │
                          ┌─────────────────────┼─────────────────────┐
                          ▼                      ▼                      ▼
                  Convolucionais          Recorrentes            Transformers
                  (imagem 👁️)             (sequência 🔁)          (linguagem 💬)
                                                                        │
                                                                       LLMs
                                                                   (ChatGPT 🤖)
```

Repare: **tudo parte da rede neural** do capítulo 3. Convolucionais, recorrentes e transformers são todas redes neurais com um arranjo especial pra resolver um tipo de problema. Entendeu o tijolo, entende as construções.

## E depois? Veja o código de verdade

A teoria fica muito mais sólida quando você olha código rodando. Os projetos deste repositório são uma escada natural, do mais simples ao mais avançado:

1. **[Perceptron](../neural-networks/perceptron)** — a rede neural mais simples que existe (o capítulo 3 na prática).
2. **[Algoritmo Genético / Mochila](../genetic-algorithms/knapsack)** — outra forma de IA: otimização que "evolui" soluções.
3. **[Previsão da Copa 2026](../simulation/worldcup-2026)** — probabilidade e simulação de Monte Carlo, em Python.
4. **[Eye Controlled Mouse](../computer-vision/eye-controlled-mouse)** — visão computacional na prática (o mundo do capítulo 4).
5. **[Kart AI Coach](../llm-agents/kart-ai-coach)** — LLMs de verdade num app (o capítulo 6 na prática).

> 💜 A ideia desta trilha é que **qualquer pessoa curiosa** consiga entender IA. Se algum trecho ficou confuso, provavelmente a explicação podia ser melhor — não é você. Boa leitura!
