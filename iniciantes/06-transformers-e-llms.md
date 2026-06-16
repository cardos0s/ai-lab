# 💬 Transformers e LLMs — o que está por trás do ChatGPT

> Chegamos no que todo mundo quer entender: como funciona o ChatGPT, o Claude, o Gemini. Eles são **LLMs** — Modelos de Linguagem Grandes — e por baixo deles tem uma ideia de 2017 que virou a IA de cabeça pra baixo: o **transformer**. Vamos do começo, simples. (No repo, o [kart-ai-coach](../llm-agents/kart-ai-coach) é um exemplo de app que usa LLMs de verdade.)

## Primeiro: o que é um "modelo de linguagem"?

Antes do transformer, antes de tudo, a ideia base de um LLM é quase decepcionante de tão simples: **prever a próxima palavra.**

É isso. Você dá um começo de texto — "O céu está" — e o modelo prevê o que vem depois: "azul" (provável), "nublado" (provável), "verde" (improvável). Ele dá uma probabilidade pra cada palavra possível e escolhe.

"Mas só isso vira o ChatGPT?" Vira. O truque é a **escala**. Quando você treina esse "prever a próxima palavra" com **quase todo texto da internet** e um modelo **gigantesco** (bilhões daqueles pesos do [capítulo 3](./03-redes-neurais.md)), prever a próxima palavra exige, na prática, **entender** gramática, fatos, lógica, raciocínio. Pra completar "A capital da França é ___" corretamente, o modelo teve que aprender geografia. Pra completar um código, teve que aprender a programar. A "inteligência" emerge da tarefa simples feita em escala absurda.

> 🔑 **A grande sacada mental:** o ChatGPT não "busca respostas num banco de dados". Ele **gera** texto uma palavra (token) por vez, prevendo a continuação mais provável, com base em tudo que aprendeu. Quando ele responde você, está completando o texto da conversa.

## Tokens: os pedacinhos de texto

Um detalhe importante: o modelo não trabalha exatamente com "palavras", e sim com **tokens** — pedacinhos de texto que podem ser uma palavra inteira ("casa"), um pedaço ("incrivel" + "mente") ou até um sinal de pontuação. "Prever a próxima palavra" é, mais precisamente, "prever o próximo token". É também por isso que o uso desses modelos é cobrado **por token** — é a unidade que eles processam.

## O problema que as RNNs não resolviam bem

No [capítulo das RNNs](./05-redes-recorrentes.md), vimos que elas leem a sequência **em ordem, um item por vez**, e esquecem coisas distantes. Pra textos longos, isso é ruim: quando o modelo chega no fim de um parágrafo, já perdeu o fio do começo. E ler em ordem é **lento**.

Em 2017, um artigo com o título perfeito — *"Attention Is All You Need"* ("Atenção é tudo que você precisa") — propôs jogar fora a leitura em ordem e usar só um mecanismo: a **atenção**. Nasceu o **transformer**.

## Atenção: o coração do transformer

A ideia de **atenção** é genial e intuitiva. Em vez de ler em ordem carregando uma memória que se dilui, o modelo olha pra **todas as palavras de uma vez** e, pra cada palavra, decide **em quais outras ela deve prestar atenção** pra entender o significado.

Pega a frase: *"O animal não atravessou a rua porque **ele** estava cansado."*

Pra entender a quem "ele" se refere, você (e o transformer) precisa conectar "ele" a "animal", lá no começo. A atenção faz exatamente isso: ao processar "ele", o modelo dá **peso alto** pra "animal" e peso baixo pras outras palavras. Ele "presta atenção" na palavra certa, não importa quão longe ela esteja na frase.

```
   O   animal  não  atravessou  a   rua  porque  ELE  estava cansado
                ▲                                  │
                └──────── "ele" presta muita ──────┘
                          atenção em "animal"
```

E isso é feito pra **todas as palavras ao mesmo tempo**, em paralelo. Foi o que resolveu os dois problemas da RNN de uma tacada: **não esquece o que está longe** (olha tudo de uma vez) e **é rápido** (paralelo, não em fila). Essa capacidade de relacionar qualquer palavra com qualquer outra, em qualquer distância, é o que deu aos transformers o poder de entender contexto longo de verdade.

## Então o que é um LLM?

Juntando tudo: um **LLM (Large Language Model)** é um **transformer gigante**, treinado pra prever o próximo token, em uma quantidade colossal de texto. "Large" porque tem **bilhões de parâmetros** e foi treinado em **trilhões de tokens**. É o mesmo motor de aprendizado dos capítulos anteriores ([gradiente descendente](./02-como-a-maquina-aprende.md)), só que numa escala que custa milhões de dólares pra treinar.

## Como ele vira um assistente educado

O treino tem mais de uma fase, e isso explica por que o ChatGPT não só completa texto, mas **conversa** e **ajuda**:

1. **Pré-treino:** o modelo lê a internet inteira aprendendo a prever o próximo token. No fim dessa fase ele sabe *muito*, mas é meio selvagem — completa texto sem necessariamente ser útil ou educado.
2. **Ajuste fino (fine-tuning) com instruções:** mostram a ele exemplos de "pergunta → boa resposta", ensinando a **seguir instruções** e responder de forma útil.
3. **Aprendizado com feedback humano (RLHF):** pessoas avaliam respostas como boas ou ruins, e o modelo é ajustado (com [aprendizado por reforço](./01-o-que-e-ia.md), lembra?) pra preferir o que os humanos gostam — respostas úteis, honestas e seguras.

É essa receita que transforma um "completador de texto" num assistente que você conversa.

## O que isso significa na prática (e os perigos)

Entender o mecanismo te deixa esperta no uso:

- **Ele "alucina".** Como o modelo *gera* a continuação mais provável, ele às vezes inventa fatos com confiança total — porque "soa provável", não porque verificou. Nunca confie cegamente; cheque o que importa.
- **Ele não sabe do mundo depois do treino.** O conhecimento dele congela na data em que foi treinado (a não ser que tenha acesso a busca/ferramentas).
- **O prompt importa muito.** Como ele continua o texto que você dá, *como* você pergunta muda a resposta. Por isso existe a "engenharia de prompt" — e por que o [kart-ai-coach](../llm-agents/kart-ai-coach) deste repo tem um arquivo só pra montar o prompt certo a partir da telemetria.
- **Você "traz sua própria chave".** Apps que usam LLM (como o kart-ai-coach) conectam-se à API do provedor (Claude, Gemini, OpenAI) — o modelo roda no servidor deles, e o app só manda o texto e recebe a resposta.

## O que levar daqui

- Um **LLM** prevê o **próximo token**, e a inteligência emerge de fazer isso em **escala gigante**.
- O **transformer** é a arquitetura por baixo, e seu segredo é a **atenção**: relacionar cada palavra com todas as outras, de uma vez.
- A atenção resolveu os problemas da RNN: **não esquece o longe** e é **rápida/paralela**.
- ChatGPT/Claude/Gemini = transformer gigante + ajuste fino + feedback humano pra virar assistente.
- Ele **gera, não consulta** — daí a genialidade e também as **alucinações**.

🎉 **Você chegou ao fim da trilha!** Saiu de "o que é IA?" até entender, por dentro, o que faz o ChatGPT funcionar. Não é mágica — é matemática simples, repetida em escala impressionante.

➡️ Termo solto? [Glossário](./07-glossario.md) · Quer ver código? Comece pelo [perceptron](../neural-networks/perceptron) (a rede mais simples) e suba até o [kart-ai-coach](../llm-agents/kart-ai-coach) (LLMs na prática).
