#!/usr/bin/env python3
"""provar_poderes_vazios.py - 2260, numa COPIA: os tres poderes que nao faziam nada, vistos EM JOGO e lidos no save (29/12/2026).

  Aura de Fogo           a salamandra do Icewind Dale 2 (IWIN996) queima 2d6 por volta quem esta ao lado; nada em quem e imune a fogo, nem em quem esta longe
  Flecha Flamejante      EYEEGLM3 em alvo imune a projetil: o que ele perde e so o fogo, 1d6
  Integridade do Corpo   IWIN274 devolve 2 de vida por nivel de monge
Uso: python3 provar_poderes_vazios.py COPIA DESTINO [--so-comparar]      1 partida, ~1 min. Num jogo SEM o 2260 tem de sair 1.
Saida 0 = os tres funcionam; 1 = algum nao; 2 = falta prova.
"""
import argparse
import math
import struct
import sys
from pathlib import Path

import provar_poderes_classe as pc
import provar_risco as r_risco

t, p, v, mm, r, E = pc.t, pc.p, pc.v, pc.mm, pc.r, pc.E
vida = pc.vida
CHEIA, POUCA, GUERREIRO, MONGE = 400, 40, 2, 20
FOGO, FOGO_MAGICO, PROJETIL = 0x59, 0x5E, 0x63
ARQUEIROS, MONGES = 10, {1: 3, 8: 3, 15: 3}
# a volta da salamandra, em campo aberto (perto da estalagem a parede empurra: 29/12). Raio da aura: 70 pontos (idpro001.pro)
SALAMANDRA, RAIO = (1340, 540), 70
VOLTA = {"uvqp0": (28, 0), "uvqp1": (-28, 0), "uvqp2": (0, 26), "uvqi0": (0, -26)}
LONGE = {f"uvql{i}": (900 + 60 * i, 500) for i in range(3)}
VOLTAS = 4  # a aura volta a cada 6 s de jogo; a espera e de 14 s


def gente(molde):
    """({arquivo: bytes}, [criar], [ordens])"""
    arq, cria, manda = {}, [], []

    def poe(nome, x, y, ficha=None, vida_=(CHEIA, CHEIA), imune=()):
        b = bytearray(t.bicho(molde, nome, (), {0x273: GUERREIRO, 0x234: 1, **(ficha or {})}, (), vida_))
        b[0x54:0x59] = b"\x14" * 5  # so um 20 no dado salva
        b[0x59:0x64] = bytes(11)
        for z in imune:
            b[z] = 100
        arq[nome + ".cre"] = bytes(b)
        cria.append(E(f'ActionOverride(Player1,CreateCreature("{nome}",[{x}.{y}],0))'))
    ordem = lambda quem, magia, alvo="Myself": manda.append(E(f'ActionOverride("{quem}",ForceSpellRES("{magia}",{alvo}))'))  # noqa: E731
    fogo = (FOGO, FOGO_MAGICO)
    poe("uvqs0", *SALAMANDRA, imune=fogo)
    for n, (x, y) in VOLTA.items():
        poe(n, SALAMANDRA[0] + x, SALAMANDRA[1] + y, imune=fogo if n == "uvqi0" else ())
    for n, onde in LONGE.items():
        poe(n, *onde)
    ordem("uvqs0", "IWIN996")
    for i in range(ARQUEIROS):
        poe(f"uvqa{i}", 890 + 60 * i, 640)
        poe(f"uvqb{i}", 890 + 60 * i, 720, imune=(PROJETIL,))
        ordem(f"uvqa{i}", "EYEEGLM3", f'"uvqb{i}"')
    for g, (nivel, n) in enumerate(MONGES.items()):
        for i in range(n):
            poe(f"uvqm{g}{i}", 900 + 60 * (3 * g + i), 800, {0x273: MONGE, 0x234: nivel}, (POUCA, CHEIA))
            ordem(f"uvqm{g}{i}", "IWIN274")
    return arq, cria, manda


def fases(cria, manda):
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    salva = (2500, E("SaveGame(1)"))
    return [(800, "uvLog('comeca')"), *junto(cria, 250), (2500, "uvLog('criados')"), salva, *junto(manda, 200), (14000, "uvLog('agiu')"), salva, (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def lugares(save):
    """{nome: (x, y)} de cada criatura do save, pela area"""
    out = {}
    for nome, ar in r_risco.pi.area(next(z for z in Path(save).iterdir() if z.name.lower() == "baldur.sav").read_bytes()).items():
        if nome.endswith(".ARE"):
            o, n = struct.unpack_from("<IH", ar, 0x54)
            for z in range(o, o + 272 * n, 272):
                c, = struct.unpack_from("<I", ar, z + 0x88)
                out[v.c.txt(ar[c + 0x280:c + 0x2A0]).lower()] = struct.unpack_from("<HH", ar, z + 0x20)
    return out


def julgar(ini, fim, onde):
    """[(certo? ou None, texto)] a partir dos dois saves e de onde cada um estava no segundo"""
    perdeu = lambda nomes: [vida(ini[n]) - vida(fim[n]) for n in nomes if n in ini and n in fim]  # noqa: E731
    dista = lambda n: math.dist(onde[n], onde["uvqs0"]) if n in onde and "uvqs0" in onde else None  # noqa: E731
    out = []

    def diz(nome, d, quantos, certo, esperado):
        out.append((None if len(d) < quantos else certo(d), f"{nome}: {d}; esperado {esperado}" + ("" if len(d) == quantos else f"; so {len(d)} de {quantos} lidos")))
    fora = [n for n in VOLTA if dista(n) is None or dista(n) > 0.8 * RAIO] + [n for n in LONGE if dista(n) is None or dista(n) < 2 * RAIO]
    out.append((None if fora else True, "lugar em volta da salamandra: " + ", ".join(f"{n} a {dista(n) or 0:.0f}" for n in (*VOLTA, *LONGE)) + (f"; fora do lugar: {fora}" if fora else "")))
    ao_lado = [n for n in VOLTA if n[3] == "p"]
    diz("aura, perda de quem esta ao lado", perdeu(ao_lado), len(ao_lado), lambda d: all(2 <= z <= 12 * VOLTAS for z in d), f"2 a {12 * VOLTAS} cada")
    diz("aura, ao lado e imune a fogo", perdeu(["uvqi0"]), 1, lambda d: not any(d), "0")
    diz("aura, longe", perdeu(LONGE), len(LONGE), lambda d: not any(d), "0")
    # com salvaguarda 20, um em vinte escapa: tres ou mais em dez seria 1 em 80
    diz("flecha, fogo em alvo imune a projetil", perdeu(f"uvqb{i}" for i in range(ARQUEIROS)), ARQUEIROS, lambda d: all(0 <= z <= 6 for z in d) and d.count(0) <= 2, "1 a 6 cada, no maximo 2 salvos")
    for g, (nivel, n) in enumerate(MONGES.items()):
        diz(f"monge de nivel {nivel}, vida que voltou", [-z for z in perdeu(f"uvqm{g}{i}" for i in range(n))], n, lambda d, q=2 * nivel: all(z == q for z in d), str(2 * nivel))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if not o.so_comparar:
        arq, cria, manda = gente(mm.alvo(mm.gm.Leitor(o.copia), "a"))
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        try:
            for n, b in arq.items():
                (o.copia / "override" / n).write_bytes(b)
            for z in p.rodar(o.copia, o.destino, {"vazios": fases(cria, manda)}, {"vazios": "log:UVREF.criados foto:antes log:UVREF.agiu foto:depois log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}, base=base, juntos=1).values():
                print(*(y for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for n in arq:
                (o.copia / "override" / n).unlink(missing_ok=True)
    ss = pc.dos_saves(o.destino / "vazios")
    if len(ss) != 2:
        print(f"SEM PROVA: {len(ss)} saves de 2")
        return 2
    ultimo = max((o.destino / "vazios/s0").glob("000000001-*"), key=lambda s: struct.unpack_from("<I", v.gam_de(s).read_bytes(), 8)[0])
    js = julgar(*ss, lugares(ultimo))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
