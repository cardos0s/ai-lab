# 🧠 Redes Neurais (RN) — o tijolo de tudo

> "Rede neural" parece coisa de cérebro, complicada. Mas no fundo é uma calculadora glorificada feita de peças simples. Neste capítulo a gente monta uma, peça por peça, e você vai ver que não tem mistério — só multiplicação e bom senso. Tem um exemplo real no repo: o [perceptron](../neural-networks/perceptron).

## De onde veio a inspiração

O cérebro é feito de **neurônios**: células que recebem sinais de outras, e, se o estímulo for forte o bastante, "disparam" um sinal pra frente. Bilhões deles conectados formam o pensamento.

Nos anos 1950, cientistas pensaram: e se a gente imitar isso com matemática? Nasceu o **neurônio artificial** — uma versão minúscula e simplificada dessa ideia. Atenção: é uma *inspiração*, não uma cópia. O neurônio artificial é muito mais simples que o real. Mas a ideia de "muitas unidades simples conectadas geram comportamento complexo" se mostrou poderosíssima.

## O neurônio artificial: uma peça boba

Um neurônio artificial faz três coisas, nessa ordem:

```
entradas ──► (multiplica cada uma por um peso e soma) ──► (passa por uma função) ──► saída
```

Vamos com um exemplo concreto. Imagine um neurônio que decide "vou levar guarda-chuva?". Ele recebe três entradas:

- Está nublado? (0 ou 1)
- A previsão deu chuva? (0 ou 1)
- Você vai andar muito na rua? (0 ou 1)

Cada entrada tem um **peso** — o quanto ela importa. "Previsão deu chuva" provavelmente pesa mais que "está nublado". O neurônio:

1. **Multiplica** cada entrada pelo seu peso.
2. **Soma** tudo (mais um número extra, o *bias*, que ajusta o "ponto de partida").
3. Passa o resultado por uma **função de ativação**, que decide a saída final.

Os **pesos são os números que a máquina aprende** (lembra do [capítulo anterior](./02-como-a-maquina-aprende.md)?). No começo são aleatórios; o treino ajusta eles até o neurônio dar respostas boas. É literalmente o "ajustar números até errar menos" na prática.

## A função de ativação: o "decisor"

Por que não usar só a soma? Porque a soma sozinha é uma linha reta — e o mundo não é reto. A **função de ativação** introduz uma "dobra", uma não-linearidade, que permite a rede aprender padrões complicados.

A mais simples é o **degrau**: se a soma passa de um limite, dispara 1; senão, 0 (é o que o [perceptron](../neural-networks/perceptron) original usava). Hoje a mais comum se chama **ReLU**, e é quase boba: se o número é negativo, vira 0; se é positivo, passa direto. Simples assim, e funciona muito bem.

> Não precisa decorar as funções. Só precisa entender o papel delas: **dar à rede a capacidade de aprender coisas que não são uma simples linha reta.**

## Um neurônio é fraco. Uma rede é forte.

Um neurônio sozinho só consegue decidir coisas bem simples (separar dados com uma linha reta). É o limite famoso do perceptron. A mágica acontece quando você **empilha muitos neurônios em camadas**:

```
        camada de        camadas            camada de
        entrada          escondidas          saída
   o ──────────► o ──────► o ──────► o
   o ──────────► o ──────► o ──────► o ──────► resultado
   o ──────────► o ──────► o ──────► o
   (os dados)    (onde a "mágica" acontece)   (a resposta)
```

- A **camada de entrada** recebe os dados (os pixels de uma imagem, por exemplo).
- As **camadas escondidas** (no meio) são onde a rede combina e recombina as informações, achando padrões cada vez mais abstratos. "Profundo" em *Deep* Learning vem daqui: muitas camadas escondidas.
- A **camada de saída** dá a resposta final (é gato? qual número? qual palavra?).

Cada neurônio de uma camada se conecta a todos da próxima, e cada conexão tem seu peso. Uma rede dessas pode ter milhões de pesos — todos ajustados no treino. Quando você empilha camadas, a rede aprende **hierarquia**: as primeiras camadas pegam coisas simples (uma borda, um tom), as seguintes combinam em coisas complexas (um olho, um rosto). É essa montagem em camadas que dá o poder.

## Como a rede aprende: forward e backward

O treino de uma rede neural tem dois movimentos que se alternam:

1. **Forward (pra frente):** os dados entram, passam camada por camada, e saem como uma previsão. "Acho que é um gato com 70% de certeza."
2. **Backward (pra trás):** compara a previsão com a resposta certa, mede o erro, e — aqui o pulo do gato — **distribui a culpa do erro de volta** por todas as camadas, ajustando cada peso na direção que reduz o erro. Esse processo se chama **backpropagation** (retropropagação).

É o [gradiente descendente](./02-como-a-maquina-aprende.md) do capítulo anterior, aplicado camada por camada, de trás pra frente. Forward pra prever, backward pra aprender. Repete milhões de vezes. Pronto — a rede aprendeu.

## O que você precisa levar daqui

- Um **neurônio** = multiplica entradas por pesos, soma, passa por uma função. Bobinho.
- **Pesos** são o que a máquina aprende.
- **Empilhar neurônios em camadas** é o que dá poder — cada camada aprende algo mais abstrato.
- A rede aprende com **forward** (prever) + **backward/backpropagation** (corrigir os pesos).

E o mais importante: **tudo que vem a seguir é uma rede neural com um arranjo especial.** Redes convolucionais, recorrentes, transformers — todas são neurônios em camadas, com truques diferentes de organização pra resolver problemas diferentes. Você já entende o tijolo; agora vamos ver as construções.

➡️ Próximo: redes feitas pra **enxergar** — as [Convolucionais (CNN/RNC)](./04-redes-convolucionais.md).
