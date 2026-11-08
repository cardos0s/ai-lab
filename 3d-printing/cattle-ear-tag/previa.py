"""Prévia do brinco vista de cima, com a etiqueta do QR já colada."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter
from shapely.geometry import Polygon
from shapely.geometry.base import BaseGeometry

from brinco import Brinco, colar, contorno, placa, poligonos
from etiquetas import imagem_etiqueta

FUNDO = (38, 40, 46)
AMARELO = (242, 196, 0)
PRETO = (28, 28, 30)


def previa_png(brinco: Brinco, dados_qr: str, caminho: str | Path, px_por_mm: float = 10.0,
               ecc: str = "M", cor_base=AMARELO, cor_detalhe=PRETO) -> None:
    ss = 4                                    # desenha 4x maior e reduz (bordas suaves)
    esc = px_por_mm * ss
    d = brinco.dimensoes
    x0, y0, x1, y1 = contorno(d).bounds
    margem = 8.0
    w = round((x1 - x0 + 2 * margem) * esc)
    h = round((y1 - y0 + 2 * margem) * esc)

    def px(pts):
        return [((x - x0 + margem) * esc, (y1 + margem - y) * esc) for x, y in pts]

    def mascara(geom: BaseGeometry) -> Image.Image:
        m = Image.new("L", (w, h), 0)
        desenho = ImageDraw.Draw(m)
        # Maiores primeiro: o que está dentro do furo de outro polígono
        # (ex.: o miolo de um "O") é desenhado depois e não é apagado.
        for p in sorted(poligonos(geom), key=lambda p: Polygon(p.exterior).area, reverse=True):
            desenho.polygon(px(p.exterior.coords), fill=255)
            for furo in p.interiors:
                desenho.polygon(px(furo.coords), fill=0)
        return m

    img = Image.new("RGB", (w, h), FUNDO)

    # Sombra suave embaixo do brinco.
    m_placa = mascara(placa(d))
    sombra = ImageChops.offset(m_placa, round(0.8 * esc), round(1.4 * esc))
    sombra = sombra.filter(ImageFilter.GaussianBlur(2.2 * esc)).point(lambda v: v * 0.55)
    img.paste((10, 10, 12), mask=sombra)

    img.paste(cor_base, mask=m_placa)
    img.paste(tuple(int(v * 0.86) for v in cor_base), mask=mascara(colar(d)))
    img.paste(tuple(int(v * 0.80) for v in cor_base), mask=mascara(brinco.layout.bolso))

    # Etiqueta de papel com o QR, recortada no formato arredondado.
    ex0, ey0, ex1, ey1 = brinco.layout.etiqueta.bounds
    lado_px = round((ex1 - ex0) * esc)
    etiqueta = imagem_etiqueta(dados_qr, lado_px, ecc).convert("RGB")
    canto = px([(ex0, ey1)])[0]
    m_etiqueta = mascara(brinco.layout.etiqueta)
    camada = Image.new("RGB", (w, h), (255, 255, 255))
    camada.paste(etiqueta, (round(canto[0]), round(canto[1])))
    img.paste(camada, mask=m_etiqueta)

    img.paste(cor_detalhe, mask=mascara(brinco.layout.detalhes()))
    img = img.resize((w // ss, h // ss), Image.LANCZOS)
    img.save(caminho)
