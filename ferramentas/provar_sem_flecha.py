#!/usr/bin/env python3
"""provar_sem_flecha.py - P154, numa COPIA: o hobgoblin e o kobold chamados pelo mago param de bater quando a flecha acaba? (01/01/2027)

A ficha dos dois diz 0 ataques por rodada; o arco empunhado poe 2, mas sao 20 flechas (10 rodadas) e a Invocacao de Monstro III dura 13 ou mais. Cada um, com UMA flecha, bate num ogro inerte de CA 20;
ao lado, o mesmo com 1 ataque na ficha (controle). Um save passada a flecha, outro 40 s depois: conta a vida que o ogro perdeu nesse meio tempo.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_sem_flecha.py COPIA DESTINO [--so-ler]     ~1,5 min
Saida 0 = os dois batem sem flecha; 1 = algum para, e o controle dele bate: defeito; 2 = sem prova (falta save, ou o controle nao bateu).
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lugar_aberto as la  # noqa: E402
import provar_invocados as pi  # noqa: E402
import saves_rapidos as sr  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

q, E = pi.q, pi.E
VIDA = 1000
PARTE = 4  # quem bate mesmo tira pelo menos 1/PARTE do que o controle tira; menos que isso e a ultima flecha ainda no ar (01/01: 6 contra 86)
CASOS = {"hob": ("hobgobsu", None, 330, 250), "hobc": ("hobgobsu", 1, 620, 250), "kob": ("koboldsu", None, 330, 480), "kobc": ("koboldsu", 1, 620, 480)}  # {caso: (ficha, ataques trocados, x, y)}


def atirador(d, nome, ataques):
    """a ficha do jogo com uma flecha so, sem roteiro (a ordem e da prova) e, no controle, com ataque proprio"""
    b = bytearray(d)
    b[0x270] = 128
    b[0x248:0x270] = bytes(40)
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    b[0x2CC:0x2D4] = bytes(8)
    if ataques is not None:
        b[0x53] = ataques
    o, n = struct.unpack_from("<II", b, 0x2BC)
    flechas = [z for z in range(o, o + 20 * n, 20) if b[z:z + 4].upper() == b"AROW"]
    if not flechas:
        raise ValueError("ficha sem flecha: a prova nao serve para ela")
    for z in flechas:
        struct.pack_into("<H", b, z + 10, 1)
    return bytes(b)


def fichas(l):
    out = {}
    for c, (arq, ataques, *_) in CASOS.items():
        out[f"uvq{c}.cre"] = atirador(l.ler(arq, "cre"), f"uvq{c}", ataques)
        a = bytearray(q.mm.alvo(l, "a"))
        a[0x280:0x2A0] = f"uvqa{c}".encode().ljust(32, b"\0")
        a[0x270] = 128
        struct.pack_into("<HH", a, 0x24, VIDA, VIDA)
        struct.pack_into("<6h", a, 0x46, 20, 20, 0, 0, 0, 0)
        a[0x53] = 0
        out[f"uvqa{c}.cre"] = bytes(a)
    return out


def fases():
    nasce = " ".join(E(f'ActionOverride(Player1,CreateCreature("{n}",[{x + dx}.{y}],0))') for c, (_, _, x, y) in CASOS.items() for n, dx in ((f"uvq{c}", 0), (f"uvqa{c}", 45)))
    bate, s = " ".join(E(f'ActionOverride("uvq{c}",Attack("uvqa{c}"))') for c in CASOS), E("SaveGame(1)")
    return [*la.fases(nasce), (1500, bate), (14000, s), (2500, bate + " uvLog('meio')")] + [(10000, f"uvLog('bate{k}')") for k in range(4)] + [(500, s), (2500, "uvLog('salvo.')"), (500, "uvLog('fim')")]


def vidas(save):
    g = pi.gente(save)[0]
    return {c: struct.unpack_from("<H", g[f"uvqa{c}"][2], 0x24)[0] if f"uvqa{c}" in g else None for c in CASOS}


def julgar(meio, fim):
    """(saida, linhas): o controle prova que a cena permite bater"""
    saida, linhas = 0, []
    for c in ("hob", "kob"):
        tirou = {k: None if None in (meio[k], fim[k]) else meio[k] - fim[k] for k in (c, c + "c")}
        if not tirou[c + "c"] or tirou[c] is None:
            saida, diz = 2, "SEM PROVA"
        else:
            diz = "certo" if tirou[c] * PARTE >= tirou[c + "c"] else "ERRADO, para de bater"
            saida = saida or int(tirou[c] * PARTE < tirou[c + "c"])
        linhas.append(f"{CASOS[c][0]}: {diz}; sem flecha tirou {tirou[c]}, com 1 ataque na ficha {tirou[c + 'c']}")
    return saida, linhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-ler", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    if not a.so_ler:
        l, base = Leitor(a.copia), a.destino / "base"
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        arq = {pi.AREA: pi.area_da_prova(l)} | fichas(l)
        vigia = la.VAZIA + " log:UVREF.meio foto:meio log:UVREF.bate1 log:UVREF.bate3 log:UVREF.salvo[.] foto:fim saves:s,0 log:UVREF.fim"
        for y in q.p.rodar(a.copia, a.destino, {"f": fases()}, {"f": vigia}, base=base, juntos=1, postos={a.copia / "override" / n: b for n, b in arq.items()})["f"]:
            if y.startswith(("ERRO", "nao")):
                print(y)
    ss = sr.da_partida(a.destino / "f")
    if len(ss) != 2:
        print(f"SEM PROVA: {len(ss)} saves de 2")
        return 2
    saida, linhas = julgar(*(vidas(s) for s in ss))
    print(*linhas, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
