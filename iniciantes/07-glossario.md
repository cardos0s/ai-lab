# 📖 Glossário de IA — em português claro

> Os termos que aparecem na trilha (e no mundo da IA), explicados em uma ou duas frases, sem enrolação. Bateu dúvida num nome, é aqui.

### Algoritmo
Uma receita de passos pra resolver um problema. Em IA, o algoritmo é o método de aprender/prever; não confunda com o **modelo** (o resultado treinado).

### Alucinação
Quando um LLM inventa uma informação falsa com cara de verdade. Acontece porque ele **gera** o texto mais provável, não consulta uma fonte. Ver [LLMs](./06-transformers-e-llms.md).

### Aprendizado por reforço
Aprender por tentativa e erro com recompensa, como adestrar um animal. Usado em jogos, robôs e no ajuste final dos LLMs (RLHF). Ver [o que é IA](./01-o-que-e-ia.md).

### Aprendizado supervisionado / não-supervisionado
Supervisionado = aprende com exemplos **que têm a resposta certa**. Não-supervisionado = acha padrões em dados **sem resposta**.

### Atenção (attention)
O mecanismo do transformer que, pra cada palavra, decide em quais outras prestar atenção pra entender o contexto. O coração dos LLMs.

### Backpropagation (retropropagação)
O processo de ajustar os pesos da rede "de trás pra frente", distribuindo a culpa do erro por cada camada. É como a rede aprende. Ver [redes neurais](./03-redes-neurais.md).

### Bias (viés)
(1) Tecnicamente: um número extra que cada neurônio soma, pra ajustar o ponto de partida. (2) Socialmente: quando o modelo aprende preconceitos presentes nos dados de treino.

### CNN / RNC
Rede Neural Convolucional. A rede especialista em **imagem**, que usa filtros deslizantes (convolução). Ver [convolucionais](./04-redes-convolucionais.md).

### Camada (layer)
Um andar de neurônios numa rede. Entrada, escondidas (meio) e saída. "Profundo" = muitas camadas.

### Convolução
A operação de deslizar um filtro pela imagem procurando um padrão. Dá nome às CNNs.

### Dados de treino / teste
Treino = os exemplos que o modelo estuda. Teste = exemplos **separados**, que ele nunca viu, pra checar se aprendeu de verdade (ou só decorou).

### Deep Learning (aprendizado profundo)
Machine Learning usando redes neurais com **muitas camadas**. Por trás de quase toda IA impressionante de hoje.

### Época (epoch)
Uma passada completa por todos os dados de treino. Treinar geralmente leva muitas épocas.

### Fine-tuning (ajuste fino)
Pegar um modelo já treinado e ajustá-lo pra uma tarefa específica com exemplos adicionais. É parte de como o ChatGPT aprende a seguir instruções.

### Função de ativação
A "dobra" que cada neurônio aplica (ReLU, degrau...) pra a rede conseguir aprender padrões que não são uma linha reta.

### Função de perda (loss)
O medidor de erro: um número que diz o quanto o modelo errou. Treinar = deixar esse número o menor possível. Ver [como a máquina aprende](./02-como-a-maquina-aprende.md).

### Gradiente descendente
O método de aprender "descendo a montanha do erro" passo a passo, na direção que reduz o erro. O motor de treino de quase tudo.

### IA (Inteligência Artificial)
O guarda-chuva: máquinas fazendo coisas que pareciam exigir inteligência humana. Inclui ML e Deep Learning dentro.

### Inferência
Usar um modelo já treinado pra fazer uma previsão. O oposto de treinar — é o "trabalho" do modelo no dia a dia.

### LLM (Large Language Model)
Modelo de Linguagem Grande. Um transformer gigante treinado pra prever o próximo token. ChatGPT, Claude e Gemini são LLMs.

### LSTM
Um tipo esperto de RNN, com "portões" que decidem o que guardar e esquecer — pra lembrar de coisas distantes na sequência. Ver [recorrentes](./05-redes-recorrentes.md).

### Machine Learning (ML)
A máquina **aprende padrões com dados**, em vez de seguir regras fixas programadas. O pedaço da IA que domina hoje.

### Modelo
O resultado do treino — a "fórmula" com os pesos ajustados, que faz as previsões. Ex.: o GPT é um modelo.

### Monte Carlo
Estimar uma probabilidade **simulando o evento muitas vezes** e contando os resultados. Usado na [previsão da Copa](../simulation/worldcup-2026).

### Neurônio (artificial)
A peça básica de uma rede: multiplica entradas por pesos, soma, e passa por uma ativação. Inspirado (de longe) no neurônio do cérebro.

### Overfitting (sobreajuste / decoreba)
Quando o modelo vai bem no treino mas mal no mundo real — decorou os exemplos em vez de aprender o padrão.

### Parâmetros / Pesos
Os números ajustáveis dentro do modelo. Treinar = achar os valores certos. Um LLM tem **bilhões** deles.

### Perceptron
O neurônio artificial mais simples, de 1957 — a base de tudo. Tem um [artigo sobre ele](../neural-networks/perceptron) no repo.

### Prompt
O texto que você dá pro LLM. Como ele **continua** o seu texto, a forma de perguntar muda muito a resposta (daí "engenharia de prompt").

### RN (Rede Neural)
Neurônios artificiais conectados em camadas. O tijolo de todo Deep Learning. Ver [redes neurais](./03-redes-neurais.md).

### RNN (Rede Neural Recorrente)
A rede pra **sequências** (texto, áudio, tempo), com memória que passa o contexto adiante. Ver [recorrentes](./05-redes-recorrentes.md).

### ReLU
A função de ativação mais comum: negativo vira 0, positivo passa direto. Simples e eficaz.

### RLHF (aprendizado por reforço com feedback humano)
A fase em que humanos avaliam respostas do LLM e o modelo é ajustado pra preferir as boas. O que deixa o ChatGPT útil e educado.

### Taxa de aprendizado (learning rate)
O tamanho do passo no gradiente descendente. Grande demais pula o alvo; pequeno demais demora demais.

### Token
O pedacinho de texto que o LLM processa (uma palavra, parte dela ou pontuação). O uso de LLMs é cobrado por token.

### Transformer
A arquitetura (de 2017) baseada em **atenção**, que substituiu as RNNs pra linguagem. A base dos LLMs.

### Treinamento
O processo de ajustar os pesos do modelo repetidamente até ele errar pouco. Ver [como a máquina aprende](./02-como-a-maquina-aprende.md).
