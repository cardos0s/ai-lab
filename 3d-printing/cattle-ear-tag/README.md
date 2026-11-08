# 🐄 Brinco bovino com etiqueta de QR code, para impressão 3D em 2 cores

Gera o STL de um brinco de vaca no formato "bandeira", junto com a folha de **etiquetas de QR code para imprimir em papel**. O brinco tem um **rebaixo** do tamanho exato da etiqueta. Basta recortar e colar.

<p align="center">
  <img src="./exemplo/brinco_0001_3d.jpg" width="440" alt="Brinco 0001 em 3D"/>
  <img src="./exemplo/brinco_0001_previa.png" width="290" alt="Brinco 0001 visto de cima"/>
</p>

## O que vai no brinco

| Elemento | Onde fica |
|---|---|
| Ícone de vaca e a marca **REBANHO** | Nos ombros, perto do furo |
| Nome do produtor (**DAVI CARDOSO**) | Logo abaixo da marca |
| **Nº** e o número do animal | À direita, em números grandes |
| Rebaixo para a etiqueta do QR | À esquerda, 27 × 27 mm, 0,6 mm de fundo, com um aro em volta |
| Moldura fina acompanhando a borda | Contorno do brinco |

O brinco mede **72 × 108 mm**, com placa de 2,4 mm e relevo de 0,6 mm. A fonte é a [Inter](https://rsms.me/inter/) (licença OFL), que já vem em [`fontes/`](./fontes), então o resultado é o mesmo em qualquer computador.

### Por que o QR é de papel

Um QR impresso em plástico sai borrado: cada quadradinho fica com 1 mm e as bordas ficam irregulares. Em papel, numa impressora comum, ele sai **nítido e com alto contraste**. E se a etiqueta estragar, você imprime outra e cola por cima, sem reimprimir o brinco.

Por padrão o QR guarda um texto que qualquer celular lê **sem internet**:

```
REBANHO
Produtor: Davi Cardoso
Vaca: 0001
```

## Arquivos prontos

O brinco **0001** já está em [`exemplo/`](./exemplo):

| Arquivo | Para quê |
|---|---|
| `brinco_0001_base.stl` | Placa com o rebaixo, na **cor 1** (ex.: amarelo) |
| `brinco_0001_detalhes.stl` | Moldura, ícone, textos, número e aro, na **cor 2** (ex.: preto) |
| `brinco_0001_peca_unica.stl` | Tudo numa peça só, para quem não tem AMS (troca de filamento manual) |
| `etiquetas_qr.pdf` | Folha A4 com a etiqueta do QR, no tamanho exato do rebaixo |
| `brinco_0001_previa.png` | Vista de cima, já com a etiqueta colada |

## Gerando outros números

```bash
pip install -r requirements.txt

python gerar_brinco.py --numero 0002                  # um brinco
python gerar_brinco.py --numero 1-30                  # lote: 0001 … 0030 (+ 1 folha com 30 etiquetas)
python gerar_brinco.py --numero 3,8,15 --digitos 3    # lista: 003, 008, 015
python gerar_brinco.py --numero 12 --qr "https://meusite.com/vaca/{numero}"
```

Os arquivos saem em `./saida`. Para o lote todo sai **um único** `etiquetas_qr.pdf`, com 30 etiquetas por página e o número embaixo de cada uma.

| Opção | Padrão | O que faz |
|---|---|---|
| `--numero` | `0001` | Número, faixa (`1-30`) ou lista (`3,8,15`) |
| `--digitos` | `4` | Completa com zeros à esquerda |
| `--produtor` | `Davi Cardoso` | Nome do produtor (vai em maiúsculas) |
| `--marca` | `REBANHO` | Marca nos ombros do brinco |
| `--rotulo` | `Nº` | Texto pequeno acima do número (`--rotulo ""` tira) |
| `--qr` | marca + produtor + número | Conteúdo do QR. Aceita `{numero}`, `{produtor}` e `{marca}` |
| `--ecc` | `M` | Correção de erro do QR: `L`, `M`, `Q` ou `H`. `Q` e `H` aguentam mais sujeira |
| `--sem-moldura` / `--sem-icone` | – | Visual mais limpo |
| `--largura` | `72` | Largura em mm; o resto acompanha na mesma proporção, inclusive a etiqueta |
| `--furo` | `11` | Diâmetro do furo em mm |
| `--espessura` / `--relevo` | `2.4` / `0.6` | Espessura da placa e altura do relevo |

O script recusa o brinco se algum texto ficar comprido demais e encostar na borda, na moldura ou no rebaixo, e diz o que fazer.

## Imprimindo o brinco

**Com AMS (Bambu Studio / OrcaSlicer):**
1. Selecione `..._base.stl` e `..._detalhes.stl` e arraste os dois juntos para o prato.
2. Quando o programa perguntar se quer carregar como **um único objeto com várias partes**, responda **Sim**.
3. Na lista de objetos, coloque a parte `detalhes` no filamento preto.
4. Use camada de 0,2 mm: a placa fica com 12 camadas e o relevo com 3.

**Sem AMS (uma cor só, com troca manual):**
abra `..._peca_unica.stl` e coloque uma **pausa ou troca de filamento na camada que começa em Z = 2,4 mm**. No Bambu Studio essa camada aparece como 2,6 mm na barra de camadas. Tudo o que fica acima dessa altura sai na segunda cor, inclusive o colar do furo.

**Material:** use **PETG** ou **TPU**. PLA fica quebradiço no sol e não é bom para uso no animal.

## Imprimindo e colando a etiqueta

1. Abra `etiquetas_qr.pdf` e imprima em **tamanho real (100%)**, sem marcar "ajustar à página". O ideal é usar **papel adesivo**, de preferência vinil ou fotográfico, que resiste melhor à água.
2. Confira a régua no pé da folha: ela precisa medir **50 mm**. Se não medir, a impressão saiu fora de escala e a etiqueta não vai caber no rebaixo.
3. Recorte na linha cinza. A etiqueta tem 26 × 26 mm e o rebaixo 27 × 27 mm, então sobra 0,5 mm de folga de cada lado.
4. Cole no rebaixo e cubra com **fita transparente larga, laminado a frio ou uma camada de verniz/resina** para aguentar chuva e sujeira.

## Como funciona

```
contorno 2D (shapely) ─┐
texto (fontTools)  ────┼─► layout em mm ─► extrusão (trimesh) ─► booleanas (manifold3d) ─► STL
ícone (shapely)    ────┘
QR (qrcode) ─────────────► PDF vetorial escrito à mão (sem dependências) ──────────────► etiquetas
```

- **Contorno.** O desenho é uma lista de vértices em que cada canto recebe um raio de arredondamento. A moldura é o próprio contorno recuado 2,2 mm, fechando no pescoço logo abaixo do colar.
- **Texto.** O contorno de cada letra é lido direto da fonte, com as curvas de Bézier achatadas em segmentos, e os furos de letras como "O" e "A" são resolvidos pelo sentido de cada contorno. Os textos têm espaçamento entre letras. O número estica até 1,45× na vertical, como os números altos dos brincos comerciais.
- **Ícone.** A cabeça de vaca é feita só de elipses, um trapézio arredondado e chifres que afinam ao longo de uma curva de Bézier. Olhos, narinas e o sulco do focinho são recortes.
- **Rebaixo.** Uma subtração booleana na placa. Por cima dele vai um aro em relevo, na cor 2, que emoldura a etiqueta.
- **Etiquetas.** O PDF é vetorial, com retângulos e a Helvetica do próprio leitor de PDF, então o QR sai perfeito em qualquer impressora. Cada etiqueta tem 2 módulos de margem branca e linha de corte arredondada no formato do rebaixo.

## Estrutura

| Arquivo | Papel |
|---|---|
| `brinco.py` | Geometria: contorno, moldura, ícone, texto, layout, rebaixo e extrusão |
| `etiquetas.py` | QR code: conteúdo, folha A4 em PDF e imagem da etiqueta |
| `previa.py` | Prévia PNG vista de cima, com a etiqueta colada |
| `gerar_brinco.py` | Linha de comando: lotes de números e exportação |
| `fontes/` | Inter ExtraBold e Bold (só caracteres latinos) e a licença OFL |
| `test_brinco.py` | Testes (pytest) |
| `exemplo/` | Brinco 0001 pronto para imprimir |

## Testes

```bash
pytest
```

São 14 testes. Eles conferem que as malhas são fechadas e que o rebaixo tem a profundidade certa (pelo volume da peça). Também conferem que nada em relevo invade o espaço da etiqueta, que nomes longos e outros tamanhos de brinco funcionam, que o PDF pagina certo e que o QR da etiqueta decodifica (este último precisa do `opencv-python-headless`).
