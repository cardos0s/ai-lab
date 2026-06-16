# 🤖 O que é Inteligência Artificial, afinal?

> Antes de qualquer rede neural, antes de qualquer código, vamos entender a coisa mais básica: o que é IA, e por que ela é diferente de "programar normal". Sem jargão, com calma. Se você nunca estudou isso, é o lugar certo pra começar.

## A diferença entre "programar" e "ensinar"

Imagina que eu te peço pra escrever um programa que reconhece se uma foto tem um gato.

Do jeito **tradicional**, você teria que escrever regras na mão: "se tem duas orelhas pontudas... se tem bigodes... se tem pelo...". E aí você descobre que existe gato sem pelo, gato deitado que não mostra a orelha, gato de costas. Cada exceção é uma regra nova. Você nunca termina. É impossível escrever regra pra tudo.

A **Inteligência Artificial** vira esse problema do avesso. Em vez de você escrever as regras, você **mostra milhares de exemplos** ("isto é gato", "isto não é gato") e deixa o computador **descobrir as regras sozinho**. É a diferença entre *programar* (você dita o passo a passo) e *ensinar* (você dá exemplos e a máquina aprende o padrão).

Essa é a ideia central de IA moderna, e tudo que vem depois é detalhe dela: **aprender a partir de dados, em vez de ser programado com regras.**

## As "bonecas russas": IA, Machine Learning e Deep Learning

Você vai ver esses três termos o tempo todo, e muita gente usa como sinônimo. Não são. Eles são bonecas russas — um dentro do outro:

```
┌─────────────────────────────────────────────┐
│  INTELIGÊNCIA ARTIFICIAL (IA)               │  ← o guarda-chuva: qualquer máquina
│   "máquinas fazendo coisas que pareciam      │     que parece "inteligente"
│    precisar de inteligência humana"          │
│  ┌───────────────────────────────────────┐  │
│  │  MACHINE LEARNING (ML)                │  │  ← a máquina APRENDE com dados
│  │   "aprender padrões a partir de        │  │     (em vez de regras fixas)
│  │    exemplos, sem regras fixas"         │  │
│  │  ┌─────────────────────────────────┐  │  │
│  │  │  DEEP LEARNING                  │  │  │  ← ML usando REDES NEURAIS
│  │  │   "ML com redes neurais         │  │  │     com muitas camadas
│  │  │    profundas (muitas camadas)"  │  │  │
│  │  └─────────────────────────────────┘  │  │
│  └───────────────────────────────────────┘  │
└─────────────────────────────────────────────┘
```

- **IA** é o termo mais amplo. Inclui até coisas antigas que não "aprendem" — um xadrez que segue regras programadas já era chamado de IA.
- **Machine Learning** é o pedaço onde a máquina **aprende com dados**. É o que domina hoje.
- **Deep Learning** é um tipo específico de ML que usa **redes neurais profundas** — e é o que está por trás de quase tudo que te impressiona (ChatGPT, reconhecimento facial, carros autônomos).

Quando alguém diz "IA" hoje em dia, quase sempre está falando de Deep Learning. Mas saber a hierarquia evita confusão.

## Os três jeitos de aprender

Dentro de Machine Learning, existem três grandes formas da máquina aprender. Vale conhecer porque mudam tudo:

### 1. Aprendizado supervisionado (o mais comum)
Você dá exemplos **com a resposta certa**. "Esta foto é gato (resposta: sim)", "esta é cachorro (resposta: não)". A máquina aprende a associar entrada → resposta. É como estudar com um gabarito: você erra, vê a resposta certa, ajusta. A maioria dos projetos práticos é assim — inclusive a [previsão da Copa](../simulation/worldcup-2026) e o [perceptron](../neural-networks/perceptron) deste repositório.

### 2. Aprendizado não-supervisionado
Você dá os dados **sem resposta** e pede pra máquina **achar padrões sozinha**. "Aqui estão 10.000 clientes, me agrupe os parecidos." Ela não sabe o que cada grupo significa — só percebe que uns se parecem mais com outros. Útil pra descobrir estrutura escondida nos dados.

### 3. Aprendizado por reforço
A máquina aprende **por tentativa e erro, com recompensa**. Como treinar um cachorro: acertou, ganha petisco; errou, nada. É assim que IAs aprendem a jogar videogame ou a controlar um robô — elas tentam, recebem uma "pontuação", e ajustam pra maximizar a recompensa.

## Por que isso explodiu agora?

A teoria de redes neurais existe desde os anos 1950 (o [perceptron](../neural-networks/perceptron) é de 1957!). Então por que só agora a IA ficou incrível? Três coisas se juntaram:

1. **Dados** — a internet gerou montanhas de texto, imagens e vídeo pra treinar.
2. **Poder de computação** — as placas de vídeo (GPUs) ficaram absurdamente rápidas pra esse tipo de conta.
3. **Algoritmos melhores** — descobertas como os *transformers* (você vai ver no [guia de LLMs](./06-transformers-e-llms.md)) destravaram o que era impossível antes.

Não foi uma ideia genial nova. Foi a teoria antiga finalmente encontrando dados e máquina suficientes pra brilhar.

## O que vem agora

Você já tem o mapa. Daqui pra frente a gente desce nos detalhes, sempre na mesma pegada (simples, com analogia):

- **[Como a máquina realmente aprende](./02-como-a-maquina-aprende.md)** — o mecanismo por trás, sem mistério.
- Depois, os tipos de rede neural, um a um — **[neurais](./03-redes-neurais.md)**, **[convolucionais (imagens)](./04-redes-convolucionais.md)**, **[recorrentes (sequências)](./05-redes-recorrentes.md)** — até chegar nos **[LLMs como o ChatGPT](./06-transformers-e-llms.md)**.

> 💡 Não tem termo difícil que não esteja explicado no [glossário](./07-glossario.md). Bateu dúvida num nome, é lá.

➡️ Próximo: [Como a máquina aprende](./02-como-a-maquina-aprende.md).
