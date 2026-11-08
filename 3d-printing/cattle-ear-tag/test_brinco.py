from __future__ import annotations

import numpy as np
import pytest

from brinco import Conteudo, Dimensoes, Fontes, colar, contorno, gerar_brinco, placa
from etiquetas import Etiqueta, folha_pdf, imagem_etiqueta, modulo_mm, texto_qr
from gerar_brinco import dimensoes_escaladas, expandir_numeros, main


@pytest.fixture(scope="module")
def fontes() -> Fontes:
    return Fontes()


@pytest.fixture(scope="module")
def brinco(fontes):
    return gerar_brinco(Dimensoes(), Conteudo(), fontes)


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


def test_tamanho_do_brinco(brinco) -> None:
    (x0, y0, z0), (x1, y1, _) = brinco.base.bounds
    assert x1 - x0 == pytest.approx(72.0, abs=0.01)
    assert y1 - y0 == pytest.approx(108.0, abs=0.01)
    assert z0 == pytest.approx(0.0)


def test_detalhes_em_cima_da_placa(brinco) -> None:
    d = brinco.dimensoes
    zmin, zmax = brinco.detalhes.bounds[:, 2]
    assert zmin == pytest.approx(d.espessura)
    assert zmax == pytest.approx(d.espessura + d.relevo)


def test_rebaixo_da_etiqueta(brinco) -> None:
    """No centro do bolso a placa é mais baixa; fora dele, tem a espessura cheia."""
    d = brinco.dimensoes
    esperado = (placa(d).area * d.espessura + colar(d).area * d.altura_colar
                - brinco.layout.bolso.area * d.bolso_profundidade)
    assert brinco.base.volume == pytest.approx(esperado, rel=1e-4)
    assert np.isclose(brinco.base.vertices[:, 2], d.espessura - d.bolso_profundidade).any()
    # Nada em relevo dentro do bolso: a etiqueta assenta no fundo.
    assert brinco.layout.detalhes().intersection(brinco.layout.bolso).area < 1e-6
    # Etiqueta com folga dentro do bolso.
    assert brinco.layout.bolso.contains(brinco.layout.etiqueta)


def test_nome_longo_cabe(fontes) -> None:
    c = Conteudo(produtor="Maria Aparecida dos Santos Oliveira", numero="12345")
    gerar_brinco(Dimensoes(), c, fontes)  # levanta ValueError se sair da borda


def test_sem_moldura_e_sem_icone(fontes) -> None:
    b = gerar_brinco(Dimensoes(), Conteudo(moldura=False, icone=False, rotulo_numero=""), fontes)
    assert set(b.layout.relevos) == {"marca", "produtor", "aro", "numero"}


@pytest.mark.parametrize("largura", [60.0, 90.0])
def test_outros_tamanhos(fontes, largura) -> None:
    d = dimensoes_escaladas(largura)
    b = gerar_brinco(d, Conteudo(), fontes)
    assert b.base.is_watertight
    x0, _, x1, _ = contorno(d).bounds
    assert x1 - x0 == pytest.approx(largura, abs=0.01)


def test_texto_qr_padrao_e_modelo() -> None:
    assert texto_qr(None, "0001", "Davi Cardoso", "REBANHO") == \
        "REBANHO\nProdutor: Davi Cardoso\nVaca: 0001"
    assert texto_qr("https://x.com/v/{numero}", "12", "A", "B") == "https://x.com/v/12"


def test_modulo_do_qr_na_etiqueta() -> None:
    # Em papel, módulos a partir de ~0,5 mm saem nítidos em impressora comum.
    dados = texto_qr(None, "0001", "Davi Cardoso", "REBANHO")
    assert modulo_mm(dados, Dimensoes().etiqueta_lado) >= 0.7


def test_qr_da_etiqueta_legivel() -> None:
    cv2 = pytest.importorskip("cv2")
    np = pytest.importorskip("numpy")
    dados = texto_qr(None, "0042", "Davi Cardoso", "REBANHO")
    img = np.array(imagem_etiqueta(dados, 400))
    assert cv2.QRCodeDetector().detectAndDecode(img)[0] == dados


def test_folha_pdf(tmp_path) -> None:
    etiquetas = [Etiqueta(f"{n:04d}", f"vaca {n}") for n in range(1, 41)]
    paginas = folha_pdf(etiquetas, tmp_path / "e.pdf", 26.0, 2.0)
    conteudo = (tmp_path / "e.pdf").read_bytes()
    assert conteudo.startswith(b"%PDF-1.4") and conteudo.rstrip().endswith(b"%%EOF")
    assert paginas == 2          # 30 etiquetas por página A4
    assert b"(0040) Tj" in conteudo


def test_cli_gera_tudo(tmp_path) -> None:
    assert main(["--numero", "1-2", "--saida", str(tmp_path)]) == 0
    for n in ("0001", "0002"):
        for sufixo in ("base.stl", "detalhes.stl", "peca_unica.stl", "previa.png"):
            assert (tmp_path / f"brinco_{n}_{sufixo}").is_file()
    assert (tmp_path / "etiquetas_qr.pdf").is_file()
