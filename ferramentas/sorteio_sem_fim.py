#!/usr/bin/env python3
"""sorteio_sem_fim.py - P240: acha ponto de surgimento e encontro de descanso que CONGELAM o jogo (lido no executavel em 26/12/2026; docs/ENCONTROS-FORMULA.md)

  python3 sorteio_sem_fim.py JOGO [--montado PASTA]     ~3 s, so le

Com o modo 0x40 o motor sorteia de novo a cada criatura. Se a PRIMEIRA sorteada nao cabe na verba, ele sorteia outra vez ate sair a primeira da lista. Com pesos (0x20) e peso 0 na
primeira, ela nunca sai: o sorteio nao acaba. Pesos todos em 0 dao sempre a ultima da lista: o mesmo defeito.
--montado: areas e fichas que vao por cima das do jogo (o que ainda nao foi instalado).
Saida 0 = nenhum; 1 = achou; 2 = a pasta nao e um jogo.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

PESOS, DE_NOVO = 0x20, 0x40


def nomes(d, o, n):
    return [d[o + 8 * i:o + 8 * i + 8].split(b"\0")[0].decode("latin-1").lower() for i in range(min(n, 10))]


def sorteios(area, d):
    """(onde, menor verba, modo, [criatura], [peso]) de cada ponto ligado e do descanso; a menor verba e a de uma pessoa de nivel 1"""
    if d[:4] != b"AREA":
        return
    o, n = struct.unpack_from("<II", d, 0x60)
    for k in range(n):
        a = o + 200 * k
        q, base, _, modo = struct.unpack_from("<HHHH", d, a + 0x74)
        yield f"{area} ponto {k}", base // 100, modo, nomes(d, a + 0x24, q), list(d[a + 0x98:a + 0x98 + min(q, 10)])
    o = struct.unpack_from("<I", d, 0xC0)[0]
    if o and o + 0xE4 <= len(d) and struct.unpack_from("<H", d, o + 0xA6)[0]:
        q, verba = struct.unpack_from("<HH", d, o + 0x98)
        yield f"{area} descanso", verba, struct.unpack_from("<H", d, o + 0xAC)[0], nomes(d, o + 0x48, q), list(d[o + 0xAE:o + 0xAE + min(q, 10)])


def congela(onde, verba, modo, lista, pesos, poder):
    """[criaturas] que, sorteadas primeiro, prendem o motor; poder(nome) -> campo 0x18 da ficha, ou None para o grupo RD e para quem nao existe"""
    if len(lista) < 2 or modo & (PESOS | DE_NOVO) != PESOS | DE_NOVO or pesos[0]:
        return []
    saem = [c for c, p in zip(lista, pesos) if p] or lista[-1:]
    if onde.endswith("descanso"):
        saem = [c for c in saem if not c.startswith("rd")]  # no descanso o primeiro grupo nasce sempre
    return [c for c in saem if poder(c) is None or poder(c) > verba]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--montado", type=Path)
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        print("isto nao e a pasta de um jogo:", a.jogo)
        return 2
    l = Leitor(a.jogo)
    novo = {p.name.lower(): p for p in a.montado.rglob("*") if p.is_file()} if a.montado else {}
    fichas = {n.lower() for n in l.nomes("cre")}
    areas = {n.lower() for n in l.nomes("are")} | {n[:-4] for n in novo if n.endswith(".are")}

    def ler(n, ext):
        return novo[f"{n}.{ext}"].read_bytes() if f"{n}.{ext}" in novo else l.ler(n, ext)

    def poder(c):
        return struct.unpack_from("<I", ler(c, "cre"), 0x18)[0] if c in fichas or f"{c}.cre" in novo else None

    vistos, ruim = 0, 0
    for n in sorted(areas):
        for x in sorteios(n, ler(n, "are")):
            vistos += 1
            if quem := congela(*x, poder):
                ruim += 1
                print(f"{x[0]}: congela se sair {quem} primeiro (lista {x[3]}, pesos {x[4]}): peso 1 ou mais na primeira")
    print(f"{vistos} sorteios, {ruim} que congelam")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
