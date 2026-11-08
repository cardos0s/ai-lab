"""
Gera brincos bovinos para impressão 3D e as etiquetas de QR code para colar neles.

Exemplos:
    python gerar_brinco.py --numero 0001
    python gerar_brinco.py --numero 1-30
    python gerar_brinco.py --numero 37 --qr "https://meusite.com/vaca/{numero}"

Para cada número, na pasta de saída:
    brinco_<n>_base.stl        placa com o rebaixo da etiqueta  (cor 1, ex.: amarelo)
    brinco_<n>_detalhes.stl    moldura, ícone, textos e número  (cor 2, ex.: preto)
    brinco_<n>_peca_unica.stl  tudo junto, para 1 cor + troca de filamento
    brinco_<n>_previa.png      como fica, com a etiqueta colada
E uma folha só para o lote:
    etiquetas_qr.pdf           etiquetas no tamanho exato do rebaixo (imprimir em papel)
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import fields
from pathlib import Path

from brinco import Conteudo, Dimensoes, Fontes, gerar_brinco
from etiquetas import Etiqueta, folha_pdf, modulo_mm, texto_qr
from previa import previa_png


def expandir_numeros(spec: str, digitos: int) -> list[str]:
    """'7' -> ['0007'];  '1-3' -> ['0001','0002','0003'];  '5,9' -> ['0005','0009'].

    Números que não são só dígitos (ex.: 'A12') passam como estão.
    """
    numeros: list[str] = []
    for parte in (p.strip() for p in spec.split(",")):
        if not parte:
            continue
        faixa = re.fullmatch(r"(\d+)\s*-\s*(\d+)", parte)
        if faixa:
            ini, fim = int(faixa.group(1)), int(faixa.group(2))
            if fim < ini:
                raise ValueError(f"Faixa invertida: {parte}")
            numeros += [str(n).zfill(digitos) for n in range(ini, fim + 1)]
        elif parte.isdigit():
            numeros.append(parte.zfill(digitos))
        else:
            numeros.append(parte)
    return numeros


def dimensoes_escaladas(largura: float) -> Dimensoes:
    """Escala as medidas do padrão (72 mm) proporcionalmente.

    Espessuras e alturas não mudam: dependem da impressora, não do tamanho.
    """
    padrao = Dimensoes()
    k = largura / padrao.largura
    fixos = {"espessura", "relevo", "altura_colar", "bolso_profundidade", "folga_etiqueta",
             "moldura_largura", "aro"}
    return Dimensoes(**{f.name: getattr(padrao, f.name) * (1 if f.name in fixos else k)
                        for f in fields(Dimensoes)})


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Gerador de brinco bovino (STL) + etiquetas de QR (PDF).")
    ap.add_argument("--numero", default="0001",
                    help="número da vaca, faixa (1-30) ou lista (3,7,12). Padrão: 0001")
    ap.add_argument("--digitos", type=int, default=4,
                    help="completa com zeros à esquerda (padrão: 4 -> 0007)")
    ap.add_argument("--produtor", default="Davi Cardoso")
    ap.add_argument("--marca", default="REBANHO")
    ap.add_argument("--rotulo", default="Nº",
                    help='texto pequeno acima do número (padrão: "Nº"; "" para tirar)')
    ap.add_argument("--qr", default=None,
                    help="conteúdo do QR; aceita {numero}, {produtor} e {marca}. "
                         "Padrão: marca + produtor + número em texto")
    ap.add_argument("--ecc", default="M", choices=["L", "M", "Q", "H"],
                    help="correção de erro do QR (padrão: M)")
    ap.add_argument("--sem-moldura", action="store_true", help="tira a linha que acompanha a borda")
    ap.add_argument("--sem-icone", action="store_true", help="tira o ícone de vaca")
    ap.add_argument("--largura", type=float, default=Dimensoes.largura,
                    help=f"largura do brinco em mm (padrão: {Dimensoes.largura:g}); "
                         "o resto acompanha na mesma proporção")
    ap.add_argument("--furo", type=float, default=None,
                    help="diâmetro do furo em mm (padrão: 11 no brinco de 72 mm)")
    ap.add_argument("--espessura", type=float, default=Dimensoes.espessura,
                    help=f"espessura da placa em mm (padrão: {Dimensoes.espessura:g})")
    ap.add_argument("--relevo", type=float, default=Dimensoes.relevo,
                    help=f"altura dos detalhes em mm (padrão: {Dimensoes.relevo:g})")
    ap.add_argument("--saida", default="saida", help="pasta de saída (padrão: ./saida)")
    ap.add_argument("--sem-previa", action="store_true", help="não gera os PNG de prévia")
    args = ap.parse_args(argv)

    dim = dimensoes_escaladas(args.largura)
    dim.espessura = args.espessura
    dim.relevo = args.relevo
    if args.furo is not None:
        dim.diametro_colar += args.furo - dim.diametro_furo   # mantém a parede do colar
        dim.diametro_furo = args.furo

    fontes = Fontes()
    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)
    numeros = expandir_numeros(args.numero, args.digitos)

    print(f"Brinco: {dim.largura:g} x {dim.comprimento:g} mm, placa {dim.espessura:g} mm "
          f"+ relevo {dim.relevo:g} mm")
    print(f"Etiqueta do QR: {dim.etiqueta_lado:g} x {dim.etiqueta_lado:g} mm "
          f"(rebaixo de {dim.bolso_lado:g} mm, {dim.bolso_profundidade:g} mm de fundo)")

    etiquetas = []
    for numero in numeros:
        conteudo = Conteudo(numero=numero, produtor=args.produtor, marca=args.marca,
                            rotulo_numero=args.rotulo, moldura=not args.sem_moldura,
                            icone=not args.sem_icone)
        dados = texto_qr(args.qr, numero, args.produtor, args.marca)
        etiquetas.append(Etiqueta(numero, dados))

        brinco = gerar_brinco(dim, conteudo, fontes)
        nome = "brinco_" + re.sub(r"[^\w-]", "_", numero)
        brinco.base.export(saida / f"{nome}_base.stl")
        brinco.detalhes.export(saida / f"{nome}_detalhes.stl")
        brinco.peca_unica().export(saida / f"{nome}_peca_unica.stl")
        if not args.sem_previa:
            previa_png(brinco, dados, saida / f"{nome}_previa.png", ecc=args.ecc)

        m = modulo_mm(dados, dim.etiqueta_lado, args.ecc)
        aviso = "  <- pequeno; use um QR mais curto (ex.: um link)" if m < 0.5 else ""
        print(f"  {numero}: ok (QR com módulos de {m:.2f} mm){aviso}")

    paginas = folha_pdf(etiquetas, saida / "etiquetas_qr.pdf", dim.etiqueta_lado,
                        dim.etiqueta_raio, args.ecc, titulo=f"Etiquetas QR - {args.marca}")
    print(f"\n{len(numeros)} brinco(s) e etiquetas_qr.pdf ({paginas} página(s)) em {saida.resolve()}")
    print(f"Troca de cor (peça única): na camada que começa em Z = {dim.espessura:g} mm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
