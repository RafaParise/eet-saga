#!/usr/bin/env python3
"""provar_criaturas_iwd.py - P149, numa COPIA: as criaturas do Icewind Dale 1 entram na partida com os numeros do original e lutam.

Tres partidas ao mesmo tempo (fraco, medio, chefe): a criatura nasce ao lado da equipe, o jogo salva, ela luta, o jogo salva de novo.
Confere no save: experiencia, vida, CA, TAC0 e ataques da ficha viva; no fraco, tambem a experiencia que a equipe ganhou ao mata-lo.
Uso: python3 ferramentas/provar_criaturas_iwd.py COPIA DESTINO [--base SAVE] [--so-comparar]   (~1 min)
Saida 0 = certo; 1 = numero diferente; 2 = a partida nao acabou.
"""
import argparse
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_volta as v  # noqa: E402

E = p.r.eval_
# experiencia, vida, CA, TAC0, ataques (codigo): original + vida maxima (cdtweaks 3010) + SCS 5900
CASOS = {"GOBLIN": (15, 8, 6, 19, 1), "REMORHA": (10000, 150, -2, 6, 1), "BELHIF": (45000, 350, -12, 3, 3)}
MORRE = "GOBLIN"
CAMPOS = ((0x14, "<i"), (0x26, "<H"), (0x48, "<h"), (0x52, "<b"), (0x53, "<B"))


def fases(cre):
    um = [(700, E('ActionOverride(Player1,GiveItemCreate("MINHP1",Myself,1,0,0))')), (700, E('ActionOverride(Player1,XEquipItem("MINHP1",Myself,SLOT_RING_LEFT,EQUIP))')),
          (300, E(f'ActionOverride(Player1,CreateCreatureObjectOffset("{cre}",Myself,[45.35]))')), (6000, E("SaveGame(1)"))]
    luta = [(300, E("ActionOverride(Player1,AttackReevaluate(NearestEnemyOf(Myself),300))")), (7000, "uvLog('luta')")]
    if cre == MORRE:  # quem mata e a Player1, por magia: 5 misseis, para a experiencia ser da equipe
        luta = [(300, E("ActionOverride(Player1,ReallyForceSpell(NearestEnemyOf(Myself),WIZARD_MAGIC_MISSILE))"))] * 4 + luta  # antes do bordao: em 28/12 um guarda da Fortaleza da Vela o matou na espera
    return um + luta + [(6000, E("SaveGame(1)")), (500, "uvLog('fim')")]


PASSOS = "log:UVREF.luta foto:luta1 espera:2 foto:luta2 espera:2 foto:luta3 log:UVREF.fim saves:fim,2 foto:fim"


def area(sav):
    """{NOME.EXT: conteudo} do BALDUR.SAV"""
    out, q = {}, 8
    while q < len(sav):
        n, = struct.unpack_from("<I", sav, q)
        nome = sav[q + 4:q + 4 + n].rstrip(b"\0").decode("latin1").upper()
        _, tam = struct.unpack_from("<II", sav, q + 4 + n)
        q += 12 + n
        out[nome] = zlib.decompress(sav[q:q + tam])
        q += tam
    return out


def fichas(save, cre):
    """as fichas vivas da criatura em todas as areas do save"""
    sav = next(x for x in Path(save).iterdir() if x.name.lower() == "baldur.sav").read_bytes()
    out = []
    for nome, a in area(sav).items():
        if not nome.endswith(".ARE"):
            continue
        o, n = struct.unpack_from("<IH", a, 0x54)
        for z in range(o, o + 272 * n, 272):
            if a[z + 0x80:z + 0x88].split(b"\0")[0].decode("latin1").upper()[1:] == cre[1:]:  # no save o motor troca a 1a letra por *
                q, t = struct.unpack_from("<II", a, z + 0x88)
                out.append(a[q:q + t])
    return out


def numeros(c):
    return tuple(struct.unpack_from(f, c, o)[0] for o, f in CAMPOS)


def experiencia(save):
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    return [struct.unpack_from("<i", g, struct.unpack_from("<I", g, o + 0x160 * i + 4)[0] + 0x18)[0] for i in range(n)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        for n, x in p.rodar(a.copia, a.destino, {c: fases(c) for c in CASOS}, dict.fromkeys(CASOS, PASSOS), a.base).items():
            print(*(f"{n}: {q}" for q in x if q.startswith(("ERRO", "nao"))), sep="\n", end="")
    ruim = 0
    for cre, quer in CASOS.items():
        saves = sorted((a.destino / cre / "fim").glob("000000001-*"), key=lambda x: struct.unpack_from("<I", v.gam_de(x).read_bytes(), 8)[0])
        if len(saves) < 2:
            print(f"{cre}: SEM PROVA, {len(saves)} save(s)")
            ruim = max(ruim, 2)
            continue
        tem = [numeros(c) for c in fichas(saves[0], cre)]
        print(f"{cre}: no save {tem}, original {quer}")
        if tem != [quer]:
            ruim = 1
        if cre == MORRE:
            x, y = experiencia(saves[0]), experiencia(saves[-1])
            print(f"{cre}: experiencia da equipe {x} -> {y}; corpos no mapa {len(fichas(saves[-1], cre))}")
            if sum(y) - sum(x) != quer[0] // len(x) * len(x):
                ruim = 1
    return ruim


if __name__ == "__main__":
    sys.exit(main())
