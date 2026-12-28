#!/usr/bin/env python3
"""conferir_escolas.py - as magias de uma criatura, e as que os itens dela lançam, respeitam as escolas proibidas do especialista? (P288; pc-linux, 26/12/2026)

Transmutador: Abjuração e Necromancia são proibidas (Player's Handbook, tabela 22), também nos itens (pedido do Rafael). A escola é a do arquivo da magia no jogo.
Magia que chama outra magia (contingência, sequenciador) entra na conta até o fim: por conhecida, memorizada, por item, e pelos efeitos 146, 147, 148, 171 e 326 de cada uma.
Uso: python3 conferir_escolas.py JOGO FICHA... [--proibidas 1,7]      FICHA = nome no jogo ou arquivo .cre
     python3 conferir_escolas.py JOGO --lista      magias de mago por círculo, com a escola
Saída 0 = nenhuma proibida; 1 = há; 2 = ficha que não existe
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
ESCOLAS = {0: "nenhuma", 1: "Abjuração", 2: "Conjuração", 3: "Adivinhação", 4: "Encantamento", 5: "Ilusão", 6: "Invocação", 7: "Necromancia", 8: "Transmutação", 9: "geral"}
CHAMA = (146, 147, 148, 171, 326)  # lançar magia, lançar em ponto, dar habilidade, aplicar magia


def nome(b):
    return b.split(b"\0")[0].decode("latin-1").lower()


def efeitos(b):
    """[magia chamada] pelos efeitos de um SPL ou ITM, os de uso e os de vestir ou de lançar"""
    cab, n, base, de, q = struct.unpack_from("<IHIHH", b, 0x64)
    tam = 0x28 if b[:3] == b"SPL" else 0x38
    faixas = [(de, q)] + [struct.unpack_from("<HH", b, cab + tam * i + 0x1E)[::-1] for i in range(n)]
    quais = sorted({k for ini, qt in faixas for k in range(ini, ini + qt)})
    return [nome(b[base + 48 * k + 0x14:base + 48 * k + 0x1C]) for k in quais if struct.unpack_from("<H", b, base + 48 * k)[0] in CHAMA]


def escola(spl):
    return spl[0x25]


def da_ficha(cre):
    """(magias conhecidas e memorizadas, itens)"""
    ko, kn, _mo, _mn, so, sn = struct.unpack_from("<6I", cre, 0x2A0)
    io, qn = struct.unpack_from("<2I", cre, 0x2BC)
    return {nome(cre[ko + 12 * i:ko + 12 * i + 8]) for i in range(kn)} | {nome(cre[so + 12 * i:so + 12 * i + 8]) for i in range(sn)}, [nome(cre[io + 20 * i:io + 20 * i + 8]) for i in range(qn)]


def proibidas(cre, ler, vedadas=(1, 7)):
    """[(caminho até a magia, escola)] das que não podia ter"""
    magias, itens = da_ficha(cre)
    fila, visto, ruim = [(m, m) for m in sorted(magias)], set(), []
    for i in itens:
        b = ler(i, "itm")
        fila += [(m, f"{i} > {m}") for m in efeitos(b)] if b else []
    while fila:
        m, via = fila.pop(0)
        b = ler(m, "spl") if m and m not in visto else None
        visto.add(m)
        if not b:
            continue
        if escola(b) in vedadas:
            ruim.append((via, ESCOLAS.get(escola(b), escola(b))))
        fila += [(x, f"{via} > {x}") for x in efeitos(b)]
    return ruim


def main(argv=None):
    from lojas_itens import Leitor
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("fichas", nargs="*")
    ap.add_argument("--proibidas", default="1,7")
    ap.add_argument("--lista", action="store_true")
    o = ap.parse_args(argv)
    x, vedadas = Leitor(o.jogo), tuple(map(int, o.proibidas.split(",")))
    if o.lista:
        from conferir_colchetes import textos
        txt = textos(o.jogo / "lang/pt_BR/dialog.tlk")
        for c in range(1, 10):
            print(f"== {c}º círculo")
            for i in range(1, 51):
                b = x.ler(f"spwi{c}{i:02d}", "spl")
                if b and (t := txt(struct.unpack_from("<i", b, 8)[0])):
                    print(f"  spwi{c}{i:02d}", "PROIBIDA" if escola(b) in vedadas else "        ", ESCOLAS.get(escola(b), escola(b)), "|", t)
        return 0
    if not o.fichas:
        print("nenhuma ficha pedida: nada foi conferido")
        return 2
    ruim = 0
    for f in o.fichas:
        cre = Path(f).read_bytes() if f.lower().endswith(".cre") else x.ler(f.lower(), "cre")
        if not cre:
            print(f, "não existe neste jogo")
            return 2
        z = proibidas(cre, x.ler, vedadas)
        ruim += len(z)
        print(f, "certo" if not z else "", *(f"  {a}: {b}" for a, b in z), sep="\n" if z else " ")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
