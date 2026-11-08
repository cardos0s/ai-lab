"""
Geometria do brinco bovino, para impressão 3D em duas cores.

O formato reproduz o brinco "bandeira" clássico: corpo com cantos arredondados,
ombros inclinados que afunilam num pescoço, furo com colar na ponta e uma aba
trapezoidal embaixo.

Na face de cima ficam, em relevo (cor 2):
  - uma moldura fina acompanhando a borda;
  - o ícone de vaca e a marca (ex.: REBANHO) nos ombros;
  - o nome do produtor;
  - o número do animal;
  - um aro em volta do rebaixo onde se cola a etiqueta de papel com o QR code
    (gerada à parte, em PDF, por etiquetas.py).

Tudo é desenhado em 2D com shapely (milímetros, eixo Y apontando para o furo)
e depois extrudado com trimesh.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import trimesh
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely import affinity
from shapely.geometry import MultiPolygon, Point, Polygon, box
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

PASTA_FONTES = Path(__file__).resolve().parent / "fontes"
FONTE_TITULO = PASTA_FONTES / "Inter-ExtraBold.otf"   # número, marca
FONTE_TEXTO = PASTA_FONTES / "Inter-Bold.otf"         # nome, rótulos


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

    # Rebaixo para a etiqueta do QR code
    bolso_lado: float = 27.0
    bolso_profundidade: float = 0.6
    bolso_raio: float = 2.5
    folga_etiqueta: float = 0.5      # etiqueta = bolso - 2 * folga
    aro: float = 1.0                 # largura do aro em relevo em volta do bolso

    # Moldura que acompanha a borda
    moldura_recuo: float = 2.2
    moldura_largura: float = 0.8

    @property
    def etiqueta_lado(self) -> float:
        return self.bolso_lado - 2 * self.folga_etiqueta

    @property
    def etiqueta_raio(self) -> float:
        return max(self.bolso_raio - self.folga_etiqueta, 0.5)

    @property
    def comprimento(self) -> float:
        return self.y_furo + self.largura_pescoco / 2 + self.aba_altura


@dataclass
class Conteudo:
    """O que vai escrito no brinco."""

    numero: str = "0001"
    produtor: str = "Davi Cardoso"
    marca: str = "REBANHO"
    rotulo_numero: str = "Nº"        # texto pequeno acima do número ("" = sem)
    moldura: bool = True
    icone: bool = True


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
    return Polygon(_arredondar([v[0] for v in vertices], [v[1] for v in vertices]))


def placa(d: Dimensoes) -> BaseGeometry:
    furo = Point(0, d.y_furo).buffer(d.diametro_furo / 2, 64)
    return contorno(d).difference(furo)


def colar(d: Dimensoes) -> BaseGeometry:
    externo = Point(0, d.y_furo).buffer(d.diametro_colar / 2, 64)
    return externo.difference(Point(0, d.y_furo).buffer(d.diametro_furo / 2, 64))


def quadrado_arredondado(cx: float, cy: float, lado: float, raio: float) -> Polygon:
    meio = lado / 2 - raio
    return box(cx - meio, cy - meio, cx + meio, cy + meio).buffer(raio, 32)


def moldura(d: Dimensoes) -> BaseGeometry:
    """Linha fina paralela à borda; fecha no pescoço, logo abaixo do colar."""
    y_corte = d.y_furo - d.diametro_colar / 2 - 2.5
    regiao = contorno(d).intersection(box(-d.largura, 0, d.largura, y_corte))
    raio = 1.5
    externa = regiao.buffer(-d.moldura_recuo).buffer(-raio).buffer(raio)
    return externa.difference(externa.buffer(-d.moldura_largura))


# --------------------------------------------------------------------------- #
# Ícone
# --------------------------------------------------------------------------- #
def _elipse(cx: float, cy: float, rx: float, ry: float, angulo: float = 0.0) -> BaseGeometry:
    e = affinity.scale(Point(0, 0).buffer(1, 64), rx, ry)
    return affinity.translate(affinity.rotate(e, angulo, origin=(0, 0)), cx, cy)


def _chifre(lado: int) -> BaseGeometry:
    """Chifre afinando ao longo de uma curva de Bézier quadrática."""
    p0, p1, p2 = np.array([0.26, 0.46]), np.array([0.70, 0.52]), np.array([0.64, 0.92])
    partes = []
    for t in np.linspace(0, 1, 40):
        x, y = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t**2 * p2
        partes.append(Point(x * lado, y).buffer(0.13 * (1 - t) + 0.035 * t, 32))
    return unary_union(partes)


def icone_vaca() -> BaseGeometry:
    """Cabeça de vaca de frente, desenhada só com formas simples."""
    rosto = Polygon([(-0.34, 0.42), (0.34, 0.42), (0.20, -0.36), (-0.20, -0.36)]).buffer(0.21, 32)
    focinho = _elipse(0, -0.50, 0.36, 0.25)
    orelhas = [_elipse(s * 0.68, 0.24, 0.27, 0.12, -22 * s) for s in (-1, 1)]
    cabeca = unary_union([rosto, *orelhas, _chifre(-1), _chifre(1)])
    cabeca = cabeca.difference(focinho.buffer(0.075))             # sulco do focinho
    cabeca = cabeca.difference(unary_union([Point(s * 0.19, 0.10).buffer(0.075, 32)
                                            for s in (-1, 1)]))    # olhos
    narinas = unary_union([_elipse(s * 0.15, -0.52, 0.075, 0.095) for s in (-1, 1)])
    return unary_union([cabeca, focinho.difference(narinas)])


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
        x, y = np.asarray(pts).T
        area_assinada = 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
        if abs(area_assinada) > 1e-9:
            aneis.append((abs(area_assinada), area_assinada > 0, Polygon(pts).buffer(0)))
    if not aneis:
        return Polygon()
    aneis.sort(key=lambda a: a[0], reverse=True)
    sentido_cheio = aneis[0][1]
    geom: BaseGeometry = Polygon()
    for _, sentido, poly in aneis:
        geom = geom.union(poly) if sentido == sentido_cheio else geom.difference(poly)
    return geom


class Fonte:
    def __init__(self, caminho: str | Path):
        self.caminho = Path(caminho)
        self._ttf = TTFont(str(self.caminho))
        self._glifos = self._ttf.getGlyphSet()
        self._cmap = self._ttf.getBestCmap()
        self.upm = self._ttf["head"].unitsPerEm

    def texto(self, texto: str, espacamento: float = 0.0) -> BaseGeometry:
        """Geometria do texto em unidades da fonte (1 em = upm).

        espacamento: espaço extra entre letras, em frações de em.
        """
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


@dataclass
class Fontes:
    titulo: Fonte = field(default_factory=lambda: Fonte(FONTE_TITULO))
    texto: Fonte = field(default_factory=lambda: Fonte(FONTE_TEXTO))


def encaixar(geom: BaseGeometry, caixa: tuple[float, float, float, float],
             esticar_max: float = 1.0, alinhar: str = "centro") -> BaseGeometry:
    """Escala a geometria para caber na caixa (x0, y0, x1, y1).

    esticar_max > 1 permite alongar na vertical (números altos e estreitos,
    como nos brincos comerciais) quando a largura é o fator limitante.
    alinhar: "centro" ou "base" (encosta na parte de baixo da caixa).
    """
    x0, y0, x1, y1 = caixa
    gx0, gy0, gx1, gy1 = geom.bounds
    sx = (x1 - x0) / (gx1 - gx0)
    sy = (y1 - y0) / (gy1 - gy0)
    s = min(sx, sy)
    g = affinity.scale(geom, xfact=s, yfact=min(sy, s * esticar_max), origin=(0, 0))
    gx0, gy0, gx1, gy1 = g.bounds
    dy = (y0 - gy0) if alinhar == "base" else (y0 + y1) / 2 - (gy0 + gy1) / 2
    return affinity.translate(g, xoff=(x0 + x1) / 2 - (gx0 + gx1) / 2, yoff=dy)


def texto_altura(fonte: Fonte, texto: str, altura: float, centro: tuple[float, float],
                 espacamento: float = 0.0, largura_max: float | None = None) -> BaseGeometry:
    """Texto com a altura das maiúsculas fixa, centralizado; encolhe se passar da largura."""
    g = fonte.texto(texto, espacamento)
    _, gy0, _, gy1 = g.bounds
    s = altura / (gy1 - gy0)
    g = affinity.scale(g, xfact=s, yfact=s, origin=(0, 0))
    gx0, gy0, gx1, gy1 = g.bounds
    if largura_max is not None and gx1 - gx0 > largura_max:
        k = largura_max / (gx1 - gx0)
        g = affinity.scale(g, xfact=k, yfact=k, origin=(0, 0))
        gx0, gy0, gx1, gy1 = g.bounds
    return affinity.translate(g, xoff=centro[0] - (gx0 + gx1) / 2, yoff=centro[1] - (gy0 + gy1) / 2)


# --------------------------------------------------------------------------- #
# Layout
# --------------------------------------------------------------------------- #
@dataclass
class Layout:
    relevos: dict[str, BaseGeometry]   # tudo que sobe na cor 2
    bolso: Polygon                     # rebaixo da etiqueta
    etiqueta: Polygon                  # onde a etiqueta de papel fica

    def detalhes(self) -> BaseGeometry:
        return unary_union([g for g in self.relevos.values() if not g.is_empty])


def montar_layout(d: Dimensoes, c: Conteudo, fontes: Fontes) -> Layout:
    k = d.largura / 72.0                      # o layout foi pensado para 72 mm
    hw = d.largura / 2
    borda = d.moldura_recuo + d.moldura_largura + 1.6 * k   # respiro depois da moldura
    inclinacao = (hw - d.largura_pescoco / 2) / (d.y_pescoco - d.altura_corpo)

    def meia_largura_ombro(y: float) -> float:
        return hw - max(y - d.altura_corpo, 0) * inclinacao - borda

    relevos: dict[str, BaseGeometry] = {}
    if c.moldura:
        relevos["moldura"] = moldura(d)

    # Ícone na ponta dos ombros, marca logo abaixo.
    y_marca = d.altura_corpo + 3.2 * k
    alt_marca = 4.6 * k
    relevos["marca"] = texto_altura(
        fontes.titulo, c.marca.upper(), alt_marca, (0, y_marca), espacamento=0.16,
        largura_max=2 * meia_largura_ombro(y_marca + alt_marca / 2))
    if c.icone:
        y0_icone = y_marca + alt_marca / 2 + 2.4 * k
        alt_icone = 10.5 * k
        lim = meia_largura_ombro(y0_icone + alt_icone)
        relevos["icone"] = encaixar(icone_vaca(), (-lim, y0_icone, lim, y0_icone + alt_icone))

    # Nome do produtor entre a marca e o bloco de baixo.
    y_nome = d.altura_corpo - 6.6 * k
    relevos["produtor"] = texto_altura(
        fontes.texto, c.produtor.upper(), 3.3 * k, (0, y_nome), espacamento=0.10,
        largura_max=d.largura - 2 * borda)

    # Bloco de baixo: bolso da etiqueta à esquerda, número à direita.
    topo_bloco = y_nome - 3.3 * k / 2 - 4.6 * k
    base_bloco = 5.6 * k
    externo = d.bolso_lado + 2 * d.aro
    cx = -hw + borda + externo / 2
    cy = (topo_bloco + base_bloco) / 2
    bolso = quadrado_arredondado(cx, cy, d.bolso_lado, d.bolso_raio)
    relevos["aro"] = bolso.buffer(d.aro, 32).difference(bolso)
    etiqueta = quadrado_arredondado(cx, cy, d.etiqueta_lado, d.etiqueta_raio)

    # O número ocupa a largura livre; o rótulo fica logo acima dele e o
    # conjunto é centralizado na altura do bolso.
    x0_num = cx + externo / 2 + 3.0 * k
    x1_num = hw - borda
    alt_rot = 3.0 * k if c.rotulo_numero else 0.0
    vao = 2.2 * k if c.rotulo_numero else 0.0
    numero = encaixar(fontes.titulo.texto(c.numero, 0.03),
                      (x0_num, cy - externo / 2, x1_num, cy + externo / 2 - alt_rot - vao),
                      esticar_max=1.45)
    _, ny0, _, ny1 = numero.bounds
    numero = affinity.translate(numero, yoff=cy - (ny0 + ny1 + alt_rot + vao) / 2)
    relevos["numero"] = numero
    if c.rotulo_numero:
        nx0, _, nx1, ny1 = numero.bounds
        relevos["rotulo"] = texto_altura(
            fontes.texto, c.rotulo_numero.upper(), alt_rot,
            ((nx0 + nx1) / 2, ny1 + vao + alt_rot / 2), espacamento=0.12,
            largura_max=nx1 - nx0)

    return Layout(relevos, bolso, etiqueta)


# --------------------------------------------------------------------------- #
# 3D
# --------------------------------------------------------------------------- #
def poligonos(geom: BaseGeometry) -> list[Polygon]:
    if isinstance(geom, Polygon):
        return [] if geom.is_empty else [geom]
    if isinstance(geom, MultiPolygon):
        return [g for g in geom.geoms if not g.is_empty]
    return [g for g in getattr(geom, "geoms", []) if isinstance(g, Polygon) and not g.is_empty]


def extrudar(geom: BaseGeometry, z0: float, altura: float) -> trimesh.Trimesh:
    malhas = [trimesh.creation.extrude_polygon(p, altura) for p in poligonos(geom)]
    malha = trimesh.util.concatenate(malhas)
    malha.apply_translation([0, 0, z0])
    return malha


@dataclass
class Brinco:
    base: trimesh.Trimesh       # placa + colar, com o rebaixo (cor 1)
    detalhes: trimesh.Trimesh   # moldura, textos, ícone e aro (cor 2)
    layout: Layout
    dimensoes: Dimensoes
    deslocamento: tuple[float, float]   # (dx, dy) aplicado para centralizar no STL

    def peca_unica(self) -> trimesh.Trimesh:
        """Base + detalhes fundidos, para impressão em uma cor com troca na altura."""
        return trimesh.boolean.union([self.base, self.detalhes], engine="manifold")


def gerar_brinco(d: Dimensoes, c: Conteudo, fontes: Fontes | None = None) -> Brinco:
    fontes = fontes or Fontes()
    layout = montar_layout(d, c, fontes)

    # Conferências: nada sai da borda nem invade a moldura ou o bolso.
    det2d = layout.detalhes()
    fora = det2d.difference(contorno(d).buffer(-0.8)).area
    if fora > 1e-3:
        raise ValueError(f"Os detalhes saem da borda do brinco ({fora:.2f} mm²). "
                         "Encurte o texto ou aumente --largura.")
    conteudo = unary_union([g for nome, g in layout.relevos.items() if nome not in ("moldura", "aro")])
    if c.moldura and conteudo.intersection(layout.relevos["moldura"].buffer(0.6)).area > 1e-3:
        raise ValueError("Os textos encostam na moldura. Encurte o texto ou use --sem-moldura.")
    if conteudo.intersection(layout.bolso.buffer(d.aro + 0.6)).area > 1e-3:
        raise ValueError("Os textos invadem o espaço da etiqueta do QR.")

    sobra = 0.2  # sobreposição para a união booleana não ter faces coplanares
    placa_3d = trimesh.boolean.union(
        [extrudar(placa(d), 0.0, d.espessura),
         extrudar(colar(d), d.espessura - sobra, d.altura_colar + sobra)],
        engine="manifold",
    )
    rebaixo = extrudar(layout.bolso, d.espessura - d.bolso_profundidade, d.bolso_profundidade + 1.0)
    base = trimesh.boolean.difference([placa_3d, rebaixo], engine="manifold")
    detalhes = extrudar(det2d, d.espessura, d.relevo)

    # Centraliza no XY pelo contorno, base em Z = 0.
    x0, y0, x1, y1 = contorno(d).bounds
    dx, dy = -(x0 + x1) / 2, -(y0 + y1) / 2
    base.apply_translation([dx, dy, 0])
    detalhes.apply_translation([dx, dy, 0])
    return Brinco(base, detalhes, layout, d, (dx, dy))
