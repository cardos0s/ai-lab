from __future__ import annotations

import pytest

from brinco import Conteudo, Dimensoes, Fonte, contorno, gerar_brinco, previa_png
from gerar_brinco import _dimensoes_escaladas, expandir_numeros


@pytest.fixture(scope="module")
def fonte() -> Fonte:
    return Fonte()


@pytest.fixture(scope="module")
def brinco(fonte):
    return gerar_brinco(Dimensoes(), Conteudo(), fonte)


def test_expandir_numeros() -> None:
    assert expandir_numeros("7", 4) == ["0007"]
    assert expandir_numeros("1-3", 3) == ["001", "002", "003"]
    assert expandir_numeros("5, 12,A7", 2) == ["05", "12", "A7"]
    with pytest.raises(ValueError):
        expandir_numeros("9-1", 4)


def test_malhas_fechadas(brinco) -> None:
    assert brinco.base.is_watertight
    assert brinco.detalhes.is_watertight
    assert brinco.peca_unica().is_watertight


def test_detalhes_em_cima_da_placa(brinco) -> None:
    d = brinco.dimensoes
    zmin, zmax = brinco.detalhes.bounds[:, 2]
    assert zmin == pytest.approx(d.espessura)
    assert zmax == pytest.approx(d.espessura + d.relevo)
    # Pegada dos detalhes dentro da pegada da placa.
    (bx0, by0, _), (bx1, by1, _) = brinco.base.bounds
    (dx0, dy0, _), (dx1, dy1, _) = brinco.detalhes.bounds
    assert bx0 < dx0 and dx1 < bx1 and by0 < dy0 and dy1 < by1


def test_tamanho_do_brinco(brinco) -> None:
    (x0, y0, z0), (x1, y1, z1) = brinco.base.bounds
    assert x1 - x0 == pytest.approx(72.0, abs=0.01)
    assert y1 - y0 == pytest.approx(108.0, abs=0.01)
    assert z0 == pytest.approx(0.0)


def test_modulo_do_qr_imprimivel(brinco) -> None:
    # Bico 0,4 mm: módulos abaixo de ~0,8 mm começam a borrar.
    assert brinco.layout.qr_modulo_mm >= 1.0


def test_nome_longo_cabe(fonte) -> None:
    c = Conteudo(produtor="Maria Aparecida dos Santos Oliveira", numero="12345")
    gerar_brinco(Dimensoes(), c, fonte)  # levanta ValueError se sair da borda


def test_brinco_menor(fonte) -> None:
    d = _dimensoes_escaladas(60)
    b = gerar_brinco(d, Conteudo(), fonte)
    assert b.base.is_watertight
    assert contorno(d).bounds[2] - contorno(d).bounds[0] == pytest.approx(60.0, abs=0.01)


def test_qr_legivel_na_previa(brinco, tmp_path) -> None:
    cv2 = pytest.importorskip("cv2")
    caminho = tmp_path / "previa.png"
    previa_png(brinco, caminho)
    texto, *_ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(caminho)))
    assert texto == "REBANHO\nProdutor: Davi Cardoso\nVaca: 0001"


def test_qr_com_modelo_de_url(fonte, tmp_path) -> None:
    cv2 = pytest.importorskip("cv2")
    c = Conteudo(numero="0042", qr_dados="https://exemplo.com/vaca/{numero}")
    b = gerar_brinco(Dimensoes(), c, fonte)
    caminho = tmp_path / "previa.png"
    previa_png(b, caminho)
    texto, *_ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(caminho)))
    assert texto == "https://exemplo.com/vaca/0042"
