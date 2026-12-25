#!/usr/bin/env python3
"""provar_inacabados.py - P109, em jogo, numa COPIA com o 1180: as quatro Pocoes de Poder de classe e a Pedra Fria fazem o que a ficha diz?

Recruta a Aerie (maga e clériga) e o Haer'Dalis (bardo); cada um bebe a pocao da sua classe, o protagonista a do guerreiro e usa a Pedra Fria. Grava antes e depois e le os efeitos
que o motor deixou em cada ficha. Depois abre a mochila do protagonista e poe a Pedra Fria num espaco rapido: OLHAR a foto `rapido` (cliques da interface do IWD2, 1280x720).
Uso: python3 ferramentas/provar_inacabados.py COPIA DESTINO [--base SAVE] [--so-comparar]   (uma partida, ~70 s)
Saida 0 = certo; 1 = efeito que falta ou sobra, pocao que nao foi bebida, pedra que sumiu; 2 = a partida nao acabou.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_volta as v  # noqa: E402

E = p.r.eval_
VIDA = (18, 120, 2)
LADRAO = {(op, 120, 2) for op in (90, 91, 92, 275)}
ACERTO = (54, 80, 2)
CONJURA = {(191, 2, 0), (191, 2, 1)}  # numero inventado que ja esteve no 1180: se voltar, sobra
NOSSOS = {VIDA, ACERTO} | CONJURA | LADRAO
# item: (quem usa na partida, nome na ficha ou None = protagonista, efeitos esperados)
USOS = {"ption2k": ("Aerie", {VIDA}), "ption2l": ("Aerie", {VIDA}), "ption2m": ("HaerDalis", {VIDA} | LADRAO), "ption2n": (None, {VIDA, ACERTO}),
        "hgstone": (None, {(30, 100, 1), (28, 25, 0)})}
FICHAS = {"Aerie": "AERIE10", "HaerDalis": "HAER10"}


def efeitos(ficha, item):
    """{(efeito, valor, tipo)} que `item` deixou na ficha"""
    o, n = struct.unpack_from("<II", ficha, 0x2C4)
    out = set()
    for i in range(n):
        b = ficha[o + 264 * i:o + 264 * (i + 1)]
        if b[0x8C:0x94].split(b"\0")[0].decode("latin1").upper() == item.upper():
            op, _, _, p1, p2 = struct.unpack_from("<IIIiI", b, 8)
            out.add((op, p1, p2))
    return out


def mochila(ficha):
    """{item: usos que restam da primeira habilidade}"""
    o, n = struct.unpack_from("<II", ficha, 0x2BC)
    return {ficha[o + 20 * i:o + 20 * i + 8].split(b"\0")[0].decode("latin1").lower(): struct.unpack_from("<H", ficha, o + 20 * i + 10)[0] for i in range(n)}


def fases():
    obj = lambda q: f'"{q}"' if q else "Player1"  # noqa: E731
    da = " ".join(E(f'ActionOverride({obj(q)},GiveItemCreate("{i}",Myself,{3 if i == "hgstone" else 1},0,0))') for i, (q, _) in USOS.items())
    usa = " ".join(E(f'ActionOverride({obj(q)},UseItem("{i}",Myself))') for i, (q, _) in USOS.items())
    return [(6000, " ".join(f"C:CreateCreature('{a}') " + E(f'ActionOverride("{n}",JoinParty())') for n, a in FICHAS.items())), (4000, da), (5000, E("SaveGame(1)")),
            (16000, usa), (5000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def conferir(antes, depois):
    """[problema]; antes e depois = ({nome interno: ficha}, ficha do protagonista)"""
    ruim = []
    for item, (quem, quer) in USOS.items():
        a, d = ((x[1] if quem is None else x[0].get(quem.upper())) for x in (antes, depois))
        if not a or not d:
            ruim.append(f"{item}: {quem} nao esta na equipe")
            continue
        if item not in mochila(a):
            ruim.append(f"{item}: nao entrou na mochila")
            continue
        tem = efeitos(d, item)
        if quer - tem:
            ruim.append(f"{item}: falta {sorted(quer - tem)}")
        if sobra := (tem & NOSSOS) - quer:
            ruim.append(f"{item}: sobra {sorted(sobra)}")
        resta = mochila(d).get(item)
        if item == "hgstone" and resta != 2:
            ruim.append(f"hgstone: devia restar com 2 usos, tem {resta}")
        if item != "hgstone" and resta is not None:
            ruim.append(f"{item}: nao foi bebida")
    return ruim


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--base", type=Path, default=can.BASE)
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    if not a.so_comparar:
        r = p.rodar(a.copia, a.destino, {"usa": fases()}, {"usa": "log:UVREF.fim saves:fim,2 clique:LEFT_SIDEBAR/16307 espera:3 foto:mochila clique:479,428 espera:1.5 clique:867,296 espera:1.5 foto:rapido"}, base=a.base)
        print(*(x for x in r["usa"] if x.startswith("ERRO")), sep="\n", end="")
    saves = sorted((a.destino / "usa/fim").glob("000000001-*"), key=lambda x: struct.unpack_from("<I", v.gam_de(x).read_bytes(), 8)[0])
    if len(saves) < 2:
        print(f"SEM PROVA: {len(saves)} save(s)")
        return 2
    antes, depois = can.equipe(saves[0]), can.equipe(saves[-1])
    ruim = conferir(antes, depois)
    for i, (q, _) in USOS.items():
        f = depois[1] if q is None else depois[0].get(q.upper())
        print(f"{i} em {q or 'protagonista'}: {sorted(efeitos(f, i)) if f else '?'}")
    print(*ruim, sep="\n") if ruim else print("tudo certo")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
