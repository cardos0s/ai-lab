# 🐄 Brinco bovino com QR code — impressão 3D em 2 cores

Gera o STL de um brinco de vaca no formato "bandeira", com furo e colar na ponta. O QR code, o **nome do produtor**, o **número do animal** e a **marca do rebanho** ficam em relevo.

<p align="center"><img src="./exemplo/brinco_0001_previa.png" width="320" alt="Prévia do brinco 0001"/></p>

O brinco tem **72 × 108 mm**, com placa de 2,4 mm e relevo de 0,6 mm. O QR code tem 29 × 29 módulos de 1,1 mm, um tamanho que um bico de 0,4 mm imprime bem. Por padrão ele guarda um texto que qualquer celular lê sem internet:

```
REBANHO
Produtor: Davi Cardoso
Vaca: 0001
```

## Arquivos prontos

Os arquivos do brinco **0001** já estão em [`exemplo/`](./exemplo):

| Arquivo | Para quê |
|---|---|
| `brinco_0001_base.stl` | Placa e colar, na **cor 1** (ex.: amarelo) |
| `brinco_0001_detalhes.stl` | Textos e QR em relevo, na **cor 2** (ex.: preto) |
| `brinco_0001_peca_unica.stl` | Tudo numa peça só, para quem não tem AMS (troca de filamento manual) |
| `brinco_0001_previa.png` | Vista de cima |

## Gerando outros números

```bash
pip install -r requirements.txt

python gerar_brinco.py --numero 0002                  # um brinco
python gerar_brinco.py --numero 1-30                  # lote: 0001 … 0030
python gerar_brinco.py --numero 3,8,15 --digitos 3    # lista: 003, 008, 015
python gerar_brinco.py --numero 12 --qr "https://meusite.com/vaca/{numero}"
```

Os arquivos saem em `./saida`.

| Opção | Padrão | O que faz |
|---|---|---|
| `--numero` | `0001` | Número, faixa (`1-30`) ou lista (`3,8,15`) |
| `--digitos` | `4` | Completa com zeros à esquerda |
| `--produtor` | `Davi Cardoso` | Nome do produtor (vai em maiúsculas no brinco) |
| `--marca` | `REBANHO` | Marca nos ombros do brinco |
| `--qr` | texto com marca, produtor e número | Conteúdo do QR. Aceita `{numero}`, `{produtor}` e `{marca}` |
| `--ecc` | `M` | Correção de erro do QR: `L`, `M`, `Q` ou `H`. `Q` aguenta mais sujeira (módulo de 0,97 mm) |
| `--largura` | `72` | Largura em mm. O resto do brinco acompanha na mesma proporção |
| `--furo` | `11` | Diâmetro do furo em mm |
| `--espessura` / `--relevo` | `2.4` / `0.6` | Espessura da placa e altura do relevo |
| `--fonte` | DejaVu Sans Bold | Arquivo `.ttf`/`.otf` em negrito. No Windows: `--fonte C:/Windows/Fonts/arialbd.ttf` |

Se o QR ficar com módulo menor que 0,8 mm (texto longo ou brinco pequeno), o script avisa.

## Imprimindo

**Com AMS (Bambu Studio / OrcaSlicer):**
1. Selecione `..._base.stl` e `..._detalhes.stl` e arraste os dois juntos para o prato.
2. Quando o programa perguntar se quer carregar como **um único objeto com várias partes**, responda **Sim**.
3. Na lista de objetos, coloque a parte `detalhes` no filamento preto.
4. Use camada de 0,2 mm: a placa fica com 12 camadas e o relevo com 3.

**Sem AMS (uma cor só, com troca manual):**
abra `..._peca_unica.stl` e coloque uma **pausa ou troca de filamento na camada que começa em Z = 2,4 mm**. No Bambu Studio essa camada aparece como 2,6 mm na barra de camadas. Tudo o que fica acima dessa altura sai na segunda cor, inclusive o colar do furo.

**Material:** use **PETG** ou **TPU**. PLA fica quebradiço no sol e não é bom para uso no animal. O TPU é o mais parecido com um brinco comercial, mas não passa pelo AMS: imprima com troca manual.

## Como funciona

```
contorno 2D (shapely) ─┐
texto (fontTools)  ────┼─► layout em mm ─► extrusão (trimesh) ─► união (manifold3d) ─► STL
QR (qrcode)        ────┘
```

- **Contorno.** O desenho é uma lista de vértices em que cada canto recebe um raio de arredondamento: cantos de baixo, ombros, pescoço e aba. A ponta é um semicírculo concêntrico ao furo.
- **Texto.** O contorno de cada letra é lido direto da fonte, com as curvas de Bézier achatadas em segmentos. Furos de letras como "O" e "A" são resolvidos pelo sentido de cada contorno. Depois o texto é escalado para caber na sua caixa. O número pode esticar até 1,6× na vertical, como os números altos dos brincos comerciais.
- **QR.** Os módulos escuros viram quadrados unidos num polígono só. Um respiro de 0,01 mm liga os módulos que se tocam só pela quina, para o STL não ter arestas não-manifold.
- **Validação.** As malhas saem fechadas (*watertight*). Os testes também leem o QR da prévia com OpenCV para confirmar que ele decodifica.

## Estrutura

| Arquivo | Papel |
|---|---|
| `brinco.py` | Geometria: contorno, texto, QR, layout, extrusão e prévia PNG |
| `gerar_brinco.py` | Linha de comando: lotes de números e exportação dos STL |
| `test_brinco.py` | Testes (pytest) |
| `exemplo/` | Brinco 0001 pronto para imprimir |

## Testes

```bash
pytest
```

São 9 testes. Eles conferem que as malhas são fechadas, que o relevo fica em cima da placa e dentro da borda, que um nome longo cabe e que o QR da prévia decodifica. Os testes de QR precisam do `opencv-python-headless`.
