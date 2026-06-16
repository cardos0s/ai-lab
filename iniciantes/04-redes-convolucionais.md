# 👁️ Redes Convolucionais (CNN / RNC) — as que enxergam

> Quando você desbloqueia o celular com o rosto, quando o carro lê uma placa, quando uma foto é marcada com seu nome — quase sempre tem uma **rede convolucional** por trás. Elas são as especialistas em **imagem**. Vamos entender por quê, sem fórmula assustadora. (No repo, a [visão computacional do eye-tracking](../computer-vision/eye-controlled-mouse) vive desse mundo.)

> 📌 **Sobre os nomes:** CNN é a sigla em inglês (*Convolutional Neural Network*). Em português você vê **RNC** (Rede Neural Convolucional). É a mesma coisa.

## O problema: imagem é grande demais

Por que não usar a rede neural normal do [capítulo anterior](./03-redes-neurais.md) pra imagens? Por causa do tamanho.

Uma fotinho de 1000x1000 pixels coloridos tem **3 milhões de números** (cada pixel tem 3 valores: vermelho, verde, azul). Se você ligasse cada um desses a uma rede comum, a primeira camada já teria bilhões de conexões. Inviável. E pior: a rede comum trata cada pixel como independente, **ignorando que pixels vizinhos formam coisas juntos** (um olho é um grupo de pixels perto um do outro, não pixels espalhados).

A rede convolucional resolve os dois problemas com uma ideia esperta: **olhar a imagem em pedacinhos, procurando padrões locais.**

## A ideia central: o filtro deslizante

Imagina uma pequena "janelinha" — digamos, 3x3 pixels — que **desliza** por cima da imagem inteira, da esquerda pra direita, de cima pra baixo. Em cada posição, ela olha aquele pedacinho e responde uma pergunta: "tem uma borda vertical aqui? tem? quanto?".

Essa janelinha é um **filtro** (ou *kernel*), e o ato de deslizar ela pela imagem é a **convolução** (daí o nome). O resultado é um novo "mapa" que acende onde aquele padrão aparece.

```
imagem original          filtro desliza         mapa de "bordas verticais"
┌──────────┐            ┌───┐                  ┌──────────┐
│          │   →   passa │ ▓ │ em cada    →     │   ║║     │  (acende onde
│   /▓▓\   │            └───┘ posição          │   ║║     │   tem borda)
│          │                                    │          │
└──────────┘                                    └──────────┘
```

O genial: **o mesmo filtro é usado na imagem inteira**. Em vez de aprender "borda no canto superior" e "borda no canto inferior" separadamente (como a rede comum faria), ela aprende **uma vez** o que é "borda" e procura em todo lugar. Isso reduz brutalmente a quantidade de números a aprender, e respeita a estrutura da imagem.

E não é um filtro só — a rede usa **dezenas** deles, cada um aprendendo a detectar um padrão diferente: bordas, curvas, texturas, manchas de cor.

## A hierarquia: de bordas a rostos

Aqui está a parte mais linda das CNNs, e ela ecoa o que vimos sobre camadas:

- As **primeiras camadas** detectam coisas simples: bordas, cantos, cores.
- As **camadas do meio** combinam isso em coisas maiores: um círculo, uma textura de pelo, o contorno de uma orelha.
- As **camadas finais** combinam de novo em conceitos completos: um olho, um focinho, um rosto de gato.

É como a visão monta o mundo: você não vê "pixels", você vê bordas que viram formas que viram objetos. A CNN reconstrói essa hierarquia sozinha, durante o treino. Ninguém programa "isto é um olho" — a rede descobre que certa combinação de bordas e curvas, que aparece sempre junto, é útil pra reconhecer gatos.

## O pooling: resumir pra não se afogar

Entre as convoluções, as CNNs fazem um passo chamado **pooling**, que é basicamente **encolher a imagem mantendo o que importa**. Imagine pegar cada quadradinho de 2x2 e guardar só o valor mais forte. A imagem fica menor (mais rápida de processar) e a rede ganha uma vantagem: passa a reconhecer o padrão **mesmo que ele se mexa um pouco**. Um gato no canto ou no centro da foto continua sendo um gato — o pooling ajuda a rede a não se importar com a posição exata.

## A receita completa de uma CNN

```
imagem ─► [convolução + ativação] ─► [pooling] ─► [convolução + pooling] ─► ... ─► rede comum ─► resposta
          \____________________ extrai padrões, do simples ao complexo ____________/   \_ decide _/
```

No fim da parte convolucional, a imagem já virou um resumo rico de "que padrões importantes existem aqui". Esse resumo entra numa rede neural comum (a do [capítulo 3](./03-redes-neurais.md)) que dá o veredito final: "é um gato (92%)". Convolução pra **enxergar**, rede comum pra **decidir**.

## Onde você encontra CNNs no mundo

- **Reconhecimento facial** (desbloquear o celular)
- **Diagnóstico médico** por imagem (achar tumor em raio-X)
- **Carros autônomos** (identificar pedestres, placas, faixas)
- **Filtros e efeitos** de câmera
- Qualquer coisa que envolva **"a máquina entender uma imagem"**

O projeto de [rastreamento ocular](../computer-vision/eye-controlled-mouse) deste repositório usa visão computacional clássica (não uma CNN treinada), mas resolve o mesmo tipo de problema — extrair informação de imagem — e é uma ótima porta de entrada prática pro mundo da visão.

## O que levar daqui

- CNN/RNC = a rede especialista em **imagem**.
- O truque é o **filtro deslizante (convolução)**: aprende um padrão e procura ele na imagem toda.
- Ela monta uma **hierarquia**: bordas → formas → objetos.
- **Pooling** encolhe e dá tolerância à posição.
- No fim, uma rede comum usa esses padrões pra decidir.

➡️ Próximo: e quando os dados não são uma imagem parada, mas uma **sequência** (texto, áudio, tempo)? As [Redes Recorrentes (RNN)](./05-redes-recorrentes.md).
