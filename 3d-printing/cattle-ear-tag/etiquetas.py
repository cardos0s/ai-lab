"""
Etiquetas de papel com o QR code, para colar no rebaixo do brinco.

O QR impresso em papel (impressora comum, de preferência em papel adesivo)
sai muito mais nítido do que em plástico, e dá para trocar a etiqueta sem
reimprimir o brinco. Este módulo gera:

  - folha_pdf(): uma folha A4 em PDF vetorial com uma etiqueta por animal,
    no tamanho exato do rebaixo, com linha de corte e o número embaixo;
  - imagem_etiqueta(): a etiqueta como imagem (usada na prévia).

O PDF é escrito à mão (só retângulos, curvas e a Helvetica embutida no
leitor de PDF), então não precisa de nenhuma biblioteca extra.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import qrcode

NIVEIS_ECC = {
    "L": qrcode.constants.ERROR_CORRECT_L,
    "M": qrcode.constants.ERROR_CORRECT_M,
    "Q": qrcode.constants.ERROR_CORRECT_Q,
    "H": qrcode.constants.ERROR_CORRECT_H,
}
ZONA_BRANCA = 2      # módulos de margem branca dentro da etiqueta
MM = 72 / 25.4       # pontos PDF por milímetro


@dataclass
class Etiqueta:
    numero: str
    dados: str       # conteúdo do QR


def texto_qr(modelo: str | None, numero: str, produtor: str, marca: str) -> str:
    """Conteúdo do QR. Sem modelo, um texto que o celular lê sem internet."""
    if modelo:
        return modelo.format(numero=numero, produtor=produtor, marca=marca)
    return f"{marca}\nProdutor: {produtor}\nVaca: {numero}"


def matriz_qr(dados: str, ecc: str = "M") -> list[list[bool]]:
    qr = qrcode.QRCode(error_correction=NIVEIS_ECC[ecc.upper()], border=0, box_size=1)
    qr.add_data(dados)
    qr.make(fit=True)
    return qr.get_matrix()


def modulo_mm(dados: str, lado_mm: float, ecc: str = "M") -> float:
    """Tamanho de cada quadradinho do QR na etiqueta impressa."""
    return lado_mm / (len(matriz_qr(dados, ecc)) + 2 * ZONA_BRANCA)


# --------------------------------------------------------------------------- #
# Imagem (prévia)
# --------------------------------------------------------------------------- #
def imagem_etiqueta(dados: str, lado_px: int, ecc: str = "M"):
    from PIL import Image, ImageDraw

    matriz = matriz_qr(dados, ecc)
    n = len(matriz)
    m = lado_px / (n + 2 * ZONA_BRANCA)
    img = Image.new("L", (lado_px, lado_px), 255)
    desenho = ImageDraw.Draw(img)
    for r, linha in enumerate(matriz):
        for c, escuro in enumerate(linha):
            if escuro:
                x = (c + ZONA_BRANCA) * m
                y = (r + ZONA_BRANCA) * m
                desenho.rectangle([round(x), round(y), round(x + m) - 1, round(y + m) - 1], fill=0)
    return img


# --------------------------------------------------------------------------- #
# PDF
# --------------------------------------------------------------------------- #
def _texto_pdf(s: str) -> str:
    s = s.encode("cp1252", errors="replace").decode("latin-1")
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _retangulo_arredondado(x: float, y: float, w: float, h: float, r: float) -> str:
    k = 0.5523 * r
    return (
        f"{x + r:.2f} {y:.2f} m "
        f"{x + w - r:.2f} {y:.2f} l "
        f"{x + w - r + k:.2f} {y:.2f} {x + w:.2f} {y + r - k:.2f} {x + w:.2f} {y + r:.2f} c "
        f"{x + w:.2f} {y + h - r:.2f} l "
        f"{x + w:.2f} {y + h - r + k:.2f} {x + w - r + k:.2f} {y + h:.2f} {x + w - r:.2f} {y + h:.2f} c "
        f"{x + r:.2f} {y + h:.2f} l "
        f"{x + r - k:.2f} {y + h:.2f} {x:.2f} {y + h - r + k:.2f} {x:.2f} {y + h - r:.2f} c "
        f"{x:.2f} {y + r:.2f} l "
        f"{x:.2f} {y + r - k:.2f} {x + r - k:.2f} {y:.2f} {x + r:.2f} {y:.2f} c h"
    )


def _qr_pdf(dados: str, ecc: str, x: float, y: float, lado: float) -> list[str]:
    """Módulos escuros como retângulos; junta os vizinhos de cada linha."""
    matriz = matriz_qr(dados, ecc)
    n = len(matriz)
    m = lado / (n + 2 * ZONA_BRANCA)
    ops = []
    for r, linha in enumerate(matriz):
        c = 0
        while c < n:
            if not linha[c]:
                c += 1
                continue
            ini = c
            while c < n and linha[c]:
                c += 1
            # 0,05 pt de sobreposição evita frestas brancas entre módulos vizinhos
            ops.append(f"{x + (ini + ZONA_BRANCA) * m:.3f} {y + lado - (r + 1 + ZONA_BRANCA) * m:.3f} "
                       f"{(c - ini) * m + 0.05:.3f} {m + 0.05:.3f} re")
    ops.append("f")
    return ops


def folha_pdf(etiquetas: list[Etiqueta], caminho: str | Path, lado_mm: float,
              raio_mm: float, ecc: str = "M", titulo: str = "Etiquetas QR") -> int:
    """Gera a folha A4 de etiquetas. Retorna o número de páginas."""
    pw, ph = 210 * MM, 297 * MM
    margem = 14 * MM
    lado = lado_mm * MM
    raio = raio_mm * MM
    gx, gy = 7 * MM, 11 * MM                      # espaço entre etiquetas (e o número)
    topo = ph - margem - 20 * MM                  # abaixo do cabeçalho
    rodape = margem + 14 * MM
    colunas = max(1, int((pw - 2 * margem + gx) // (lado + gx)))
    linhas = max(1, int((topo - rodape + gy) // (lado + gy)))
    por_pagina = colunas * linhas
    x_ini = (pw - (colunas * lado + (colunas - 1) * gx)) / 2

    paginas = []
    for p in range(0, max(len(etiquetas), 1), por_pagina):
        ops = [
            "BT /F2 13 Tf", f"{margem:.2f} {ph - margem - 4:.2f} Td", f"({_texto_pdf(titulo)}) Tj", "ET",
            "BT /F1 8.5 Tf", f"{margem:.2f} {ph - margem - 17:.2f} Td",
            f"({_texto_pdf('Imprima em TAMANHO REAL (100%, sem ajustar à página), de preferência em papel adesivo.')}) Tj",
            "0 -11 Td",
            f"({_texto_pdf('Recorte na linha cinza, cole no rebaixo do brinco e cubra com fita transparente ou verniz.')}) Tj",
            "ET",
        ]
        for i, et in enumerate(etiquetas[p:p + por_pagina]):
            col, lin = i % colunas, i // colunas
            x = x_ini + col * (lado + gx)
            y = topo - (lin + 1) * lado - lin * gy
            ops += ["0 g"] + _qr_pdf(et.dados, ecc, x, y, lado)
            ops += ["0.6 G 0.4 w", _retangulo_arredondado(x, y, lado, lado, raio) + " S"]
            tam = 8.5
            largura_txt = 0.556 * tam * len(et.numero)   # dígitos da Helvetica: 556/1000 em
            ops += ["0 g", "BT /F2 8.5 Tf", f"{x + lado / 2 - largura_txt / 2:.2f} {y - 4 * MM:.2f} Td",
                    f"({_texto_pdf(et.numero)}) Tj", "ET"]
        # Régua para conferir a escala da impressão.
        rx, ry = margem, margem + 2 * MM
        ops += ["0 g 0.8 w", f"{rx:.2f} {ry:.2f} m {rx + 50 * MM:.2f} {ry:.2f} l S"]
        for t in range(0, 51, 10):
            h = 2.5 * MM if t % 50 == 0 else 1.5 * MM
            ops.append(f"{rx + t * MM:.2f} {ry:.2f} m {rx + t * MM:.2f} {ry + h:.2f} l S")
        ops += ["BT /F1 8 Tf", f"{rx + 52 * MM:.2f} {ry - 1:.2f} Td",
                f"({_texto_pdf('<- esta barra deve medir 50 mm; se não medir, a impressão saiu fora de escala')}) Tj",
                "ET"]
        paginas.append("\n".join(ops).encode("latin-1"))

    # Objetos: 1 catálogo, 2 páginas, 3-4 fontes, depois (página, conteúdo) por página.
    objetos: list[bytes] = []
    kids = " ".join(f"{5 + 2 * i} 0 R" for i in range(len(paginas)))
    objetos.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objetos.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(paginas)} >>".encode())
    for nome in ("Helvetica", "Helvetica-Bold"):
        objetos.append(f"<< /Type /Font /Subtype /Type1 /BaseFont /{nome} "
                       "/Encoding /WinAnsiEncoding >>".encode())
    for i, conteudo in enumerate(paginas):
        objetos.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pw:.2f} {ph:.2f}] "
                       f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> "
                       f"/Contents {6 + 2 * i} 0 R >>".encode())
        objetos.append(f"<< /Length {len(conteudo)} >>\nstream\n".encode() + conteudo + b"\nendstream")

    saida = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    posicoes = []
    for i, obj in enumerate(objetos, start=1):
        posicoes.append(len(saida))
        saida += f"{i} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref = len(saida)
    saida += f"xref\n0 {len(objetos) + 1}\n0000000000 65535 f \n".encode()
    saida += b"".join(f"{p:010d} 00000 n \n".encode() for p in posicoes)
    saida += f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    Path(caminho).write_bytes(bytes(saida))
    return len(paginas)
