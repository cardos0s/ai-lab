"""
Geometria do brinco bovino com QR code, para impressão 3D em duas cores.

O formato reproduz o brinco "bandeira" clássico: corpo retangular com cantos
arredondados, ombros inclinados que afunilam num pescoço, furo com colar em
relevo na ponta e uma pequena aba trapezoidal embaixo.

Sobre a face de cima ficam, em relevo (cor 2):
  - a marca (ex.: REBANHO) nos ombros;
  - o nome do produtor numa faixa logo abaixo;
  - o QR code à esquerda e o número da vaca à direita.

Tudo é desenhado em 2D com shapely (milímetros, eixo Y apontando para o furo)
e depois extrudado com trimesh.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import qrcode
import trimesh
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely import affinity
from shapely.geometry import MultiPolygon, Point, Polygon, box
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

# Fontes em negrito procuradas, em ordem, quando --fonte não é informado.
FONTES_PADRAO = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]

NIVEIS_ECC = {
    "L": qrcode.constants.ERROR_CORRECT_L,
    "M": qrcode.constants.ERROR_CORRECT_M,
    "Q": qrcode.constants.ERROR_CORRECT_Q,
    "H": qrcode.constants.ERROR_CORRECT_H,
}


# --------------------------------------------------------------------------- #
# Parâmetros
# --------------------------------------------------------------------------- #
@dataclass
class Dimensoes:
    """Medidas do brinco em milímetros (origem no centro da base do corpo)."""

    largura: float = 72.0            # largura do corpo
    altura_corpo: float = 49.0       # base do corpo até o início dos ombros
    y_pescoco: float = 70.0          # onde os ombros encontram o pescoço
    largura_pescoco: float = 20.0
    y_furo: float = 91.0             # centro do furo (ponta = y_furo + pescoço/2)
    diametro_furo: float = 11.0
    diametro_colar: float = 16.0
    altura_colar: float = 1.6        # quanto o colar sobe acima da placa
    aba_largura_topo: float = 20.0
    aba_largura_base: float = 12.0
    aba_altura: float = 7.0
    espessura: float = 2.4           # placa (cor 1)
    relevo: float = 0.6              # altura dos detalhes (cor 2)
    raio_canto: float = 3.0          # cantos de baixo do corpo
    raio_ombro: float = 12.0         # transição lateral -> ombro
    raio_pescoco: float = 2.5        # transição ombro -> pescoço (côncava)
    raio_aba: float = 1.5
    margem: float = 3.0              # distância mínima dos detalhes até a borda


@dataclass
class Conteudo:
    """O que vai escrito no brinco."""

    numero: str = "0001"
    produtor: str = "Davi Cardoso"
    marca: str = "REBANHO"
    qr_dados: str | None = None      # None -> usa o texto padrão abaixo
    qr_ecc: str = "M"

    def texto_qr(self) -> str:
        if self.qr_dados is not None:
            return self.qr_dados.format(
                numero=self.numero, produtor=self.produtor, marca=self.marca
            )
        return f"{self.marca}\nProdutor: {self.produtor}\nVaca: {self.numero}"


# --------------------------------------------------------------------------- #
# Contorno
# --------------------------------------------------------------------------- #
def _arredondar(pontos: list[tuple[float, float]], raios: list[float],
                corda: float = 0.25) -> list[tuple[float, float]]:
    """Troca cada vértice por um arco tangente às duas arestas (raio 0 = mantém)."""
    p = np.asarray(pontos, dtype=float)
    n = len(p)
    saida: list[tuple[float, float]] = []
    for i in range(n):
        r = raios[i]
        if r <= 0:
            saida.append(tuple(p[i]))
            continue
        u1 = p[i - 1] - p[i]
        u2 = p[(i + 1) % n] - p[i]
        u1 /= np.linalg.norm(u1)
        u2 /= np.linalg.norm(u2)
        theta = math.acos(float(np.clip(np.dot(u1, u2), -1.0, 1.0)))
        d = r / math.tan(theta / 2)
        t1 = p[i] + u1 * d
        t2 = p[i] + u2 * d
        bissetriz = (u1 + u2) / np.linalg.norm(u1 + u2)
        centro = p[i] + bissetriz * (r / math.sin(theta / 2))
        a1 = math.atan2(*(t1 - centro)[::-1])
        a2 = math.atan2(*(t2 - centro)[::-1])
        delta = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        passos = max(4, math.ceil(abs(delta) * r / corda))
        for k in range(passos + 1):
            a = a1 + delta * k / passos
            saida.append((centro[0] + r * math.cos(a), centro[1] + r * math.sin(a)))
    return saida


def contorno(d: Dimensoes) -> Polygon:
    """Silhueta externa do brinco (sem o furo)."""
    hw = d.largura / 2
    nw = d.largura_pescoco / 2
    at = d.aba_largura_topo / 2
    ab = d.aba_largura_base / 2

    # Sentido anti-horário, começando pela aba de baixo.
    vertices = [
        ((-ab, -d.aba_altura), d.raio_aba),
        ((ab, -d.aba_altura), d.raio_aba),
        ((at, 0.0), 1.0),
        ((hw, 0.0), d.raio_canto),
        ((hw, d.altura_corpo), d.raio_ombro),
        ((nw, d.y_pescoco), d.raio_pescoco),
        ((nw, d.y_furo), 0.0),
    ]
    # Ponta do pescoço: semicírculo concêntrico ao furo.
    passos = 48
    for k in range(1, passos):
        a = math.pi * k / passos
        vertices.append(((nw * math.cos(a), d.y_furo + nw * math.sin(a)), 0.0))
    vertices += [
        ((-nw, d.y_furo), 0.0),
        ((-nw, d.y_pescoco), d.raio_pescoco),
        ((-hw, d.altura_corpo), d.raio_ombro),
        ((-hw, 0.0), d.raio_canto),
        ((-at, 0.0), 1.0),
    ]
    pontos = [v[0] for v in vertices]
    raios = [v[1] for v in vertices]
    return Polygon(_arredondar(pontos, raios))


def placa(d: Dimensoes) -> BaseGeometry:
    furo = Point(0, d.y_furo).buffer(d.diametro_furo / 2, 64)
    return contorno(d).difference(furo)


def colar(d: Dimensoes) -> BaseGeometry:
    externo = Point(0, d.y_furo).buffer(d.diametro_colar / 2, 64)
    return externo.difference(Point(0, d.y_furo).buffer(d.diametro_furo / 2, 64))


# --------------------------------------------------------------------------- #
# Texto -> polígonos
# --------------------------------------------------------------------------- #
class _PenPoligonos(BasePen):
    """Converte o contorno de um glifo em listas de pontos (curvas achatadas)."""

    def __init__(self, glyphset, segmentos: int = 12):
        super().__init__(glyphset)
        self.segmentos = segmentos
        self.contornos: list[list[tuple[float, float]]] = []
        self._atual: list[tuple[float, float]] = []

    def _moveTo(self, pt):
        self._atual = [pt]

    def _lineTo(self, pt):
        self._atual.append(pt)

    def _curveToOne(self, p1, p2, p3):
        p0 = self._getCurrentPoint()
        for k in range(1, self.segmentos + 1):
            t = k / self.segmentos
            m = 1 - t
            self._atual.append((
                m**3 * p0[0] + 3 * m * m * t * p1[0] + 3 * m * t * t * p2[0] + t**3 * p3[0],
                m**3 * p0[1] + 3 * m * m * t * p1[1] + 3 * m * t * t * p2[1] + t**3 * p3[1],
            ))

    def _qCurveToOne(self, p1, p2):
        p0 = self._getCurrentPoint()
        for k in range(1, self.segmentos + 1):
            t = k / self.segmentos
            m = 1 - t
            self._atual.append((
                m * m * p0[0] + 2 * m * t * p1[0] + t * t * p2[0],
                m * m * p0[1] + 2 * m * t * p1[1] + t * t * p2[1],
            ))

    def _closePath(self):
        if len(self._atual) >= 3:
            self.contornos.append(self._atual)
        self._atual = []

    _endPath = _closePath


def _contornos_para_geometria(contornos: list[list[tuple[float, float]]]) -> BaseGeometry:
    """Monta o glifo pela regra de enrolamento: maiores primeiro, furos subtraem."""
    aneis = []
    for pts in contornos:
        poly = Polygon(pts)
        x, y = np.asarray(pts).T
        area_assinada = 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
        if abs(area_assinada) > 1e-9:
            aneis.append((abs(area_assinada), area_assinada > 0, poly.buffer(0)))
    if not aneis:
        return Polygon()
    aneis.sort(key=lambda a: a[0], reverse=True)
    sentido_cheio = aneis[0][1]
    geom: BaseGeometry = Polygon()
    for _, sentido, poly in aneis:
        geom = geom.union(poly) if sentido == sentido_cheio else geom.difference(poly)
    return geom


class Fonte:
    def __init__(self, caminho: str | Path | None = None):
        self.caminho = Path(caminho) if caminho else _achar_fonte()
        self._ttf = TTFont(str(self.caminho))
        self._glifos = self._ttf.getGlyphSet()
        self._cmap = self._ttf.getBestCmap()
        self.upm = self._ttf["head"].unitsPerEm

    def texto(self, texto: str, espacamento: float = 0.0) -> BaseGeometry:
        """Geometria do texto em unidades da fonte (1 em = upm)."""
        partes = []
        x = 0.0
        for ch in texto:
            nome = self._cmap.get(ord(ch))
            if nome is None:
                raise ValueError(f"A fonte {self.caminho.name} não tem o caractere {ch!r}")
            glifo = self._glifos[nome]
            pen = _PenPoligonos(self._glifos)
            glifo.draw(pen)
            g = _contornos_para_geometria(pen.contornos)
            if not g.is_empty:
                partes.append(affinity.translate(g, xoff=x))
            x += glifo.width + espacamento * self.upm
        return unary_union(partes)


def _achar_fonte() -> Path:
    for caminho in FONTES_PADRAO:
        if Path(caminho).is_file():
            return Path(caminho)
    raise FileNotFoundError(
        "Nenhuma fonte em negrito encontrada. Informe uma com --fonte "
        "(ex.: --fonte C:/Windows/Fonts/arialbd.ttf)."
    )


def encaixar(geom: BaseGeometry, caixa: tuple[float, float, float, float],
             esticar_max: float = 1.0) -> BaseGeometry:
    """Escala a geometria para caber na caixa (x0, y0, x1, y1) e centraliza.

    esticar_max > 1 permite alongar na vertical (números altos e estreitos,
    como nos brincos comerciais) quando a largura é o fator limitante.
    """
    x0, y0, x1, y1 = caixa
    gx0, gy0, gx1, gy1 = geom.bounds
    sx = (x1 - x0) / (gx1 - gx0)
    sy = (y1 - y0) / (gy1 - gy0)
    s = min(sx, sy)
    escala_y = min(sy, s * esticar_max)
    g = affinity.scale(geom, xfact=s, yfact=escala_y, origin=(0, 0))
    gx0, gy0, gx1, gy1 = g.bounds
    return affinity.translate(
        g, xoff=(x0 + x1) / 2 - (gx0 + gx1) / 2, yoff=(y0 + y1) / 2 - (gy0 + gy1) / 2
    )


# --------------------------------------------------------------------------- #
# QR code
# --------------------------------------------------------------------------- #
def matriz_qr(dados: str, ecc: str = "M") -> list[list[bool]]:
    qr = qrcode.QRCode(error_correction=NIVEIS_ECC[ecc.upper()], border=0, box_size=1)
    qr.add_data(dados)
    qr.make(fit=True)
    return qr.get_matrix()


def qr_geometria(matriz: list[list[bool]], x0: float, y0: float, lado: float) -> BaseGeometry:
    """Módulos escuros do QR como polígonos; (x0, y0) = canto inferior esquerdo."""
    n = len(matriz)
    m = lado / n
    quadrados = [
        box(x0 + c * m, y0 + (n - 1 - r) * m, x0 + (c + 1) * m, y0 + (n - r) * m)
        for r, linha in enumerate(matriz)
        for c, escuro in enumerate(linha)
        if escuro
    ]
    # Um respiro de 0,01 mm une módulos que só se tocam pela quina,
    # evitando arestas não-manifold no STL.
    return unary_union(quadrados).buffer(0.01, join_style="mitre")


# --------------------------------------------------------------------------- #
# Layout dos detalhes
# --------------------------------------------------------------------------- #
@dataclass
class Layout:
    marca: BaseGeometry
    produtor: BaseGeometry
    numero: BaseGeometry
    qr: BaseGeometry
    qr_modulos: int
    qr_modulo_mm: float

    def detalhes(self) -> BaseGeometry:
        return unary_union([self.marca, self.produtor, self.numero, self.qr])


def montar_layout(d: Dimensoes, c: Conteudo, fonte: Fonte) -> Layout:
    hw = d.largura / 2
    mg = d.margem

    # Marca nos ombros: a largura útil diminui conforme sobe.
    y0_marca = d.altura_corpo + 1.0
    altura_marca = 6.5
    y1_marca = y0_marca + altura_marca
    inclinacao = (hw - d.largura_pescoco / 2) / (d.y_pescoco - d.altura_corpo)
    meia_largura = hw - (y1_marca - d.altura_corpo) * inclinacao - mg
    marca = encaixar(fonte.texto(c.marca.upper(), 0.02),
                     (-meia_largura, y0_marca, meia_largura, y1_marca))

    # Produtor numa faixa logo abaixo dos ombros.
    y1_prod = d.altura_corpo - 3.0
    y0_prod = y1_prod - 5.0
    produtor = encaixar(fonte.texto(c.produtor.upper(), 0.02),
                        (-hw + mg + 2, y0_prod, hw - mg - 2, y1_prod))

    # QR à esquerda, quadrado, centralizado na altura que sobra.
    altura_livre = y0_prod - 3.0 - mg
    lado = min(altura_livre, d.largura / 2 - mg - 1.0)
    matriz = matriz_qr(c.texto_qr(), c.qr_ecc)
    qr_x0 = -hw + mg
    qr_y0 = mg + (altura_livre - lado) / 2
    qr = qr_geometria(matriz, qr_x0, qr_y0, lado)

    # Número à direita do QR, alto e estreito como nos brincos comerciais.
    numero = encaixar(fonte.texto(c.numero, 0.04),
                      (qr_x0 + lado + 3.0, qr_y0, hw - mg, qr_y0 + lado),
                      esticar_max=1.6)

    return Layout(marca, produtor, numero, qr, len(matriz), lado / len(matriz))


# --------------------------------------------------------------------------- #
# 3D
# --------------------------------------------------------------------------- #
def _poligonos(geom: BaseGeometry) -> list[Polygon]:
    if isinstance(geom, Polygon):
        return [] if geom.is_empty else [geom]
    if isinstance(geom, MultiPolygon):
        return [g for g in geom.geoms if not g.is_empty]
    return [g for g in getattr(geom, "geoms", []) if isinstance(g, Polygon) and not g.is_empty]


def extrudar(geom: BaseGeometry, z0: float, altura: float) -> trimesh.Trimesh:
    malhas = [trimesh.creation.extrude_polygon(p, altura) for p in _poligonos(geom)]
    malha = trimesh.util.concatenate(malhas)
    malha.apply_translation([0, 0, z0])
    return malha


@dataclass
class Brinco:
    base: trimesh.Trimesh       # placa + colar (cor 1)
    detalhes: trimesh.Trimesh   # textos + QR em relevo (cor 2)
    layout: Layout
    dimensoes: Dimensoes

    def peca_unica(self) -> trimesh.Trimesh:
        """Base + detalhes fundidos, para impressão em uma cor com troca na altura."""
        return trimesh.boolean.union([self.base, self.detalhes], engine="manifold")


def gerar_brinco(d: Dimensoes, c: Conteudo, fonte: Fonte) -> Brinco:
    layout = montar_layout(d, c, fonte)

    det2d = layout.detalhes()
    area_util = contorno(d).buffer(-0.8)
    fora = det2d.difference(area_util).area
    if fora > 1e-3:
        raise ValueError(f"Detalhes saem da área do brinco ({fora:.2f} mm²). Reduza o conteúdo.")

    sobra = 0.2  # sobreposição para a união booleana não ter faces coplanares
    base = trimesh.boolean.union(
        [extrudar(placa(d), 0.0, d.espessura),
         extrudar(colar(d), d.espessura - sobra, d.altura_colar + sobra)],
        engine="manifold",
    )
    detalhes = extrudar(det2d, d.espessura, d.relevo)

    # Centraliza no XY pelo contorno, base em Z = 0.
    x0, y0, x1, y1 = contorno(d).bounds
    deslocamento = [-(x0 + x1) / 2, -(y0 + y1) / 2, 0.0]
    base.apply_translation(deslocamento)
    detalhes.apply_translation(deslocamento)
    return Brinco(base, detalhes, layout, d)


# --------------------------------------------------------------------------- #
# Prévia 2D
# --------------------------------------------------------------------------- #
def previa_png(brinco: Brinco, caminho: str | Path, px_por_mm: float = 10.0,
               cor_base=(232, 205, 0), cor_detalhe=(20, 20, 20)) -> None:
    """Desenha a vista de cima (como sai da impressora) num PNG."""
    from PIL import Image, ImageDraw

    d = brinco.dimensoes
    x0, y0, x1, y1 = contorno(d).bounds
    margem = 6.0
    w = int((x1 - x0 + 2 * margem) * px_por_mm)
    h = int((y1 - y0 + 2 * margem) * px_por_mm)
    img = Image.new("RGB", (w, h), (52, 54, 62))
    desenho = ImageDraw.Draw(img)

    def px(pts):
        return [((x - x0 + margem) * px_por_mm, (y1 + margem - y) * px_por_mm) for x, y in pts]

    def pintar(geom, cor, fundo):
        # Maiores primeiro: um polígono dentro do furo de outro (ex.: o centro
        # dos marcadores do QR) é pintado depois e não é apagado.
        for p in sorted(_poligonos(geom), key=lambda p: Polygon(p.exterior).area, reverse=True):
            desenho.polygon(px(p.exterior.coords), fill=cor)
            for furo in p.interiors:
                desenho.polygon(px(furo.coords), fill=fundo)

    fundo = (52, 54, 62)
    pintar(placa(d), cor_base, fundo)
    pintar(colar(d), tuple(int(v * 0.8) for v in cor_base), fundo)
    pintar(brinco.layout.detalhes(), cor_detalhe, cor_base)
    img.save(caminho)
