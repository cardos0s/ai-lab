"""
Gera brincos bovinos com QR code prontos para impressão 3D.

Exemplos:
    python gerar_brinco.py --numero 0001
    python gerar_brinco.py --numero 1-20 --digitos 4
    python gerar_brinco.py --numero 37 --qr "https://meusite.com/vaca/{numero}"

Para cada número são gerados, na pasta de saída:
    brinco_<n>_base.stl       placa + colar      (cor 1, ex.: amarelo)
    brinco_<n>_detalhes.stl   textos + QR        (cor 2, ex.: preto)
    brinco_<n>_peca_unica.stl tudo junto         (1 cor + troca de filamento)
    brinco_<n>_previa.png     vista de cima
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from brinco import Conteudo, Dimensoes, Fonte, gerar_brinco, previa_png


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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Gerador de brinco bovino com QR code (STL).")
    ap.add_argument("--numero", default="0001",
                    help="número da vaca, faixa (1-20) ou lista (3,7,12). Padrão: 0001")
    ap.add_argument("--digitos", type=int, default=4,
                    help="completa com zeros à esquerda (padrão: 4 -> 0007)")
    ap.add_argument("--produtor", default="Davi Cardoso")
    ap.add_argument("--marca", default="REBANHO")
    ap.add_argument("--qr", default=None,
                    help="conteúdo do QR; aceita {numero}, {produtor} e {marca}. "
                         "Padrão: marca + produtor + número em texto")
    ap.add_argument("--ecc", default="M", choices=["L", "M", "Q", "H"],
                    help="correção de erro do QR (padrão: M)")
    ap.add_argument("--fonte", default=None, help="arquivo .ttf/.otf em negrito")
    ap.add_argument("--largura", type=float, default=Dimensoes.largura,
                    help=f"largura do brinco em mm (padrão: {Dimensoes.largura:g}); "
                         "as demais medidas acompanham na mesma proporção")
    ap.add_argument("--furo", type=float, default=None,
                    help="diâmetro do furo em mm (padrão: 11 no brinco de 72 mm)")
    ap.add_argument("--espessura", type=float, default=Dimensoes.espessura,
                    help=f"espessura da placa em mm (padrão: {Dimensoes.espessura:g})")
    ap.add_argument("--relevo", type=float, default=Dimensoes.relevo,
                    help=f"altura do texto/QR em mm (padrão: {Dimensoes.relevo:g})")
    ap.add_argument("--saida", default="saida", help="pasta de saída (padrão: ./saida)")
    ap.add_argument("--sem-previa", action="store_true", help="não gera o PNG de prévia")
    args = ap.parse_args(argv)

    dim = _dimensoes_escaladas(args.largura)
    dim.espessura = args.espessura
    if args.furo is not None:
        dim.diametro_colar += args.furo - dim.diametro_furo  # mantém a parede do colar
        dim.diametro_furo = args.furo
    dim.relevo = args.relevo
    fonte = Fonte(args.fonte)
    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)

    numeros = expandir_numeros(args.numero, args.digitos)
    print(f"Fonte: {fonte.caminho}")
    print(f"Brinco: {dim.largura:g} x {_comprimento(dim):g} mm, placa {dim.espessura:g} mm "
          f"+ relevo {dim.relevo:g} mm")

    for numero in numeros:
        conteudo = Conteudo(numero=numero, produtor=args.produtor, marca=args.marca,
                            qr_dados=args.qr, qr_ecc=args.ecc)
        brinco = gerar_brinco(dim, conteudo, fonte)
        nome = "brinco_" + re.sub(r"[^\w-]", "_", numero)

        brinco.base.export(saida / f"{nome}_base.stl")
        brinco.detalhes.export(saida / f"{nome}_detalhes.stl")
        brinco.peca_unica().export(saida / f"{nome}_peca_unica.stl")
        if not args.sem_previa:
            previa_png(brinco, saida / f"{nome}_previa.png")

        lay = brinco.layout
        aviso = "  <- módulo pequeno, aumente --largura ou use --ecc L" if lay.qr_modulo_mm < 0.8 else ""
        print(f"  {numero}: QR {lay.qr_modulos}x{lay.qr_modulos} módulos de "
              f"{lay.qr_modulo_mm:.2f} mm{aviso}")

    print(f"\n{len(numeros)} brinco(s) em {saida.resolve()}")
    print(f"Troca de cor (peça única): na camada que começa em Z = {dim.espessura:g} mm")
    return 0


def _dimensoes_escaladas(largura: float) -> Dimensoes:
    """Escala todas as medidas do padrão (72 mm) proporcionalmente."""
    padrao = Dimensoes()
    k = largura / padrao.largura
    if abs(k - 1) < 1e-9:
        return padrao
    nao_escalar = {"espessura", "relevo", "altura_colar"}
    valores = {campo: (v if campo in nao_escalar else v * k) for campo, v in vars(padrao).items()}
    return Dimensoes(**valores)


def _comprimento(d: Dimensoes) -> float:
    return round(d.y_furo + d.largura_pescoco / 2 + d.aba_altura, 1)


if __name__ == "__main__":
    sys.exit(main())
