# 🔁 Redes Recorrentes (RNN) — as que têm memória

> Tem um tipo de dado que as redes anteriores não dão conta: **sequências**. Uma frase, uma música, o preço de uma ação dia após dia. Nesses casos, a **ordem importa** e o que veio antes muda o significado do que vem depois. As redes recorrentes nasceram pra isso.

## O problema: "ele bateu" — bateu o quê?

Pensa na frase "ele bateu o ___". Pra adivinhar a próxima palavra, você precisa do **contexto anterior**. Se antes teve "no jogo de futebol, ele bateu o ___", você pensa "pênalti". Se foi "com o carro, ele bateu o ___", você pensa "para-choque". A mesma palavra ("bateu") muda de sentido dependendo do que veio antes.

As redes que vimos até agora têm um problema fatal aqui: elas olham cada entrada **isoladamente**, sem lembrar do passado. Mostre uma palavra e elas respondem sem memória do resto da frase. Pra sequências, isso não serve.

A **Rede Recorrente** (RNN, de *Recurrent Neural Network*) resolve isso adicionando uma coisa que faltava: **memória**.

## A ideia central: passar um bilhete pra si mesma

A sacada da RNN é simples e elegante. Ela processa a sequência **um elemento por vez** (uma palavra por vez, por exemplo), e a cada passo ela faz duas coisas:

1. Olha a entrada atual (a palavra de agora).
2. Olha um **resumo do que veio antes** — um "bilhete" que ela mesma escreveu no passo anterior.

E produz uma saída **e um novo bilhete**, que ela passa pra frente, pro próximo passo. Esse bilhete é a **memória** (o *estado*), e é o que carrega o contexto adiante.

```
   "no"      "jogo"     "ele"     "bateu"    "o"
    │          │          │          │         │
    ▼          ▼          ▼          ▼         ▼
  [RNN] ─bilhete─► [RNN] ─bilhete─► [RNN] ─bilhete─► [RNN] ─► "pênalti!"
         (passa o resumo do passado adiante a cada palavra)
```

É a mesma rede sendo usada repetidamente (por isso "recorrente"), passando informação de um passo pro próximo. No fim, a última saída foi influenciada por **toda** a sequência. A rede "lembrou" do jogo de futebol quando chegou em "bateu".

## O calcanhar de Aquiles: a memória curta

As RNNs simples têm um problema famoso: **esquecem o que foi dito há muito tempo**. O bilhete vai sendo reescrito a cada palavra, e informações antigas vão se diluindo até sumir. Numa frase curta, tudo bem. Num parágrafo, a rede já não lembra direito do começo quando chega no fim. (O nome técnico do fenômeno é *vanishing gradient* — o sinal de aprendizado some no caminho de volta por sequências longas.)

Pra resolver isso, inventaram versões mais espertas — a mais famosa se chama **LSTM** (*Long Short-Term Memory*, "memória de longo e curto prazo"). A ideia da LSTM é dar à rede **portões** que decidem ativamente o que **guardar**, o que **esquecer** e o que **usar** a cada passo. Em vez de uma memória que se dilui sozinha, ela aprende a proteger as informações importantes por mais tempo. É como a diferença entre uma lousa que você apaga inteira toda hora e um caderno onde você escolhe o que riscar e o que manter.

## Onde as RNNs reinaram (e por que perderam o trono)

Por anos, RNNs e LSTMs foram **as** redes pra qualquer coisa com sequência:

- **Tradução** de idiomas
- **Reconhecimento de voz** (áudio → texto)
- **Previsão de séries temporais** (preços, demanda, clima)
- **Geração de texto** (a primeira onda, antes do ChatGPT)
- **Análise de sentimento** (este comentário é positivo ou negativo?)

Mas elas têm uma limitação dura: como processam **um elemento por vez, em ordem**, são **lentas** (não dá pra paralelizar bem) e ainda sofrem pra lembrar de coisas muito distantes na sequência. 

Em 2017, surgiu uma arquitetura nova que resolveu os dois problemas de uma vez — os **transformers** — e destronou as RNNs pra texto. É a base dos LLMs como o ChatGPT, e é o próximo capítulo. Mas entender RNN é essencial, porque ela introduziu a ideia que os transformers levaram ao extremo: **processar sequências levando o contexto em conta.**

## O que levar daqui

- RNN = a rede pra **sequências** (texto, áudio, séries no tempo), onde a **ordem importa**.
- O truque é a **memória**: ela passa um "bilhete" de contexto de um passo pro próximo.
- RNN simples **esquece coisas distantes**; a **LSTM** resolve com portões que escolhem o que guardar.
- Foram rainhas da linguagem até os **transformers** chegarem — que pegaram a ideia de contexto e fizeram melhor.

➡️ Próximo: a arquitetura que mudou tudo e está por trás do ChatGPT — [Transformers e LLMs](./06-transformers-e-llms.md).
