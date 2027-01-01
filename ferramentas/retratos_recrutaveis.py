#!/usr/bin/env python3
"""retratos_recrutaveis.py - P419 da EET: o retrato pequeno de todo recrutavel na proporcao da barra (univo-core, 01/01/2027)

A barra da equipe estica o arquivo inteiro numa caixa de 47x51. Quase toda ficha de recrutavel (a lista e a PDIALOG) aponta o retrato M (169x266) no campo pequeno: o rosto sai uns 45% mais largo.
Aqui cada um ganha BASE+S feito do proprio BASE+M, com o recorte que a barra devolve certo (largura cheia, a 4% do topo, altura = largura x 51/47; os 51 olhados um a um), e a ficha passa a apontar para ele.
A arte do jogo nao muda: o M e o L ficam como estao, e companheiro ja recrutado num save antigo continua achando o M dele.
Sem BASE+M (Sarevok de armadura, cavaleiro da morte, Aerie e Tiax do comeco) nao se mexe: as telas que trocam S por M (uvRetratoM) nao achariam a imagem. Saem numa lista.
Uso: python3 retratos_recrutaveis.py --ver JOGO        o que mudaria (nao escreve)
     python3 retratos_recrutaveis.py --ligar JOGO      escreve no override; rodar duas vezes da no mesmo. Entra DEPOIS de tudo que grava ficha
     python3 retratos_recrutaveis.py --conferir JOGO [--antes JOGO_DE_ANTES]   com o de antes: em cada ficha so os 8 bytes do campo pequeno (0x34) mudaram, e nenhum M ou L mudou
Saida 0 = certo; 1 = reprovou; 2 = falta dado
"""
import argparse
import io
import sys
from pathlib import Path

from PIL import Image

import retratos_da_equipe as R
from lojas_itens import Leitor

CAMPO = slice(0x34, 0x3C)
TOPO = 0.04


def texto(b):
    return b.split(b"\0")[0].decode("latin-1").strip().upper()


def pequeno(m):
    """o S (54x84) de um M: o que a barra estica volta a proporcao certa"""
    w, h = m.size
    alto = w * R.BARRA[1] / R.BARRA[0]
    y = max(0, min(h * TOPO, h - alto))
    return m.resize(R.TAMANHOS["S"], Image.LANCZOS, box=(0, y, w, min(h, y + alto)))


def planejar(jogo):
    """({ficha: bytes novos}, {BASE: bmp do S}, [(retrato, fichas)] que ficam de fora)"""
    l = Leitor(jogo)
    linhas = l.ler("pdialog", "2da").decode("latin-1").splitlines()[3:]
    nomes = {x.split()[0].upper() for x in linhas if x.split()}
    seis, tem = set(R.ROSTOS), {x.upper() for x in l.nomes("bmp")}
    novas, bases, fora = {}, {}, {}
    for n in l.nomes("cre"):
        b = l.ler(n, "cre")
        if b[:4] != b"CRE " or len(b) < 0x2D4 or texto(b[0x280:0x2A0]) not in nomes:
            continue
        p = texto(b[CAMPO])
        if p in ("", "NONE") or p[:-1] in seis:
            continue
        if p[-1] not in "MS" or p[:-1] + "M" not in tem:
            fora.setdefault(p, []).append(n)
            continue
        base = p[:-1]
        if base not in bases:
            bases[base] = R.bmp(pequeno(Image.open(io.BytesIO(l.ler(base + "M", "bmp"))).convert("RGB")))
        novas[n] = b[:0x34] + f"{base}S".encode("latin-1").ljust(8, b"\0") + b[0x3C:] if p[-1] == "M" else b
    return novas, bases, sorted(fora.items())


def mudancas(jogo):
    """[(arquivo, bytes)] do que falta escrever"""
    novas, bases, _ = planejar(jogo)
    over = Path(jogo) / "override"
    ja = {p.name.upper(): p for p in over.iterdir()}
    l = Leitor(jogo)
    quer = [(f"{n}.cre", b, l.ler(n, "cre")) for n, b in novas.items()] + [(f"{b}S.bmp", x, l.ler(f"{b}S", "bmp")) for b, x in bases.items()]
    return [(ja.get(a.upper(), over / a), b) for a, b, hoje in quer if b != hoje]


def ligar(jogo):
    m = mudancas(jogo)
    for p, b in m:
        tmp = p.with_name(p.name + ".novo")
        tmp.write_bytes(b)
        tmp.replace(p)
    return len(m)


def conferir(jogo, antes=None):
    """[defeitos]"""
    novas, bases, _ = planejar(jogo)
    ruim = [] if novas else ["nenhuma ficha de recrutavel: nao e o jogo montado"]
    ruim += [f"{p.name}: falta ligar" for p, _ in mudancas(jogo)]
    l = Leitor(jogo)
    ruim += [f"{b}S.bmp: {x}" for b in bases for x in R.formato(l.ler(f"{b}S", "bmp"), "S")]
    if antes:
        a = Leitor(antes)
        for n in novas:
            x, y = a.ler(n, "cre"), l.ler(n, "cre")
            if x[:0x34] + x[0x3C:] != y[:0x34] + y[0x3C:]:
                ruim.append(f"{n}.cre: mudou fora do campo do retrato pequeno")
        ruim += [f"{b}{t}.bmp: a arte do jogo mudou" for b in bases for t in "ML" if a.ler(b + t, "bmp") != l.ler(b + t, "bmp")]
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    for x in ("--ver", "--ligar", "--conferir"):
        g.add_argument(x, type=Path, metavar="JOGO")
    ap.add_argument("--antes", type=Path)
    a = ap.parse_args(argv)
    jogo = a.ver or a.ligar or a.conferir
    if not (jogo / "chitin.key").is_file() or not (jogo / "override").is_dir():
        print("nao e uma pasta do jogo", file=sys.stderr)
        return 2
    novas, bases, fora = planejar(jogo)
    print(f"{len(novas)} fichas de recrutavel, {len(bases)} retratos")
    for p, n in fora:
        print(f"fica como esta (sem {p[:-1]}M): {p}, {', '.join(n)}")
    if a.ver:
        print(f"{len(mudancas(jogo))} arquivo(s) a mudar")
        return 0
    if a.ligar:
        print(f"{ligar(jogo)} arquivo(s) mudado(s)")
    ruim = conferir(jogo, a.antes)
    print("\n".join([*ruim[:40], f"{len(ruim)} errado(s)"]))
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
