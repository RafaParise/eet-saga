#!/usr/bin/env python3
"""provar_aura.py - P199, numa COPIA com o componente 1390: a Aura de Protecao do paladino pega so quem o livro diz?

Um paladino 10 invisivel, com a aura posta DUAS vezes. A volta: inimigo mau perto, inimigo bom perto, inimigo mau longe (~8 m), invocado inimigo perto e o protagonista, mau e da equipe.
Certo: um unico -1 no acerto, so no mau e no invocado de perto; o paladino segue invisivel; quando ele se afasta, acaba.
Uso: python3 ferramentas/provar_aura.py COPIA DESTINO --base SAVE --equipe SAVE [--so-comparar]   (~1 min)   Saida 0 = certo; 1 = defeito; 2 = sem prova
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_volta as v  # noqa: E402
import saves_rapidos as sr  # noqa: E402

E = p.r.eval_
BOM, MAU, INVOCADO = 0x11, 0x33, 6
# nome na ficha: (o que e, alinhamento, genero, inimigo, distancia, sofre)
GENTE = {f"{v.MARCA}1": ("inimigo mau perto", MAU, 1, True, (70, 0), True), f"{v.MARCA}2": ("inimigo bom perto", BOM, 1, True, (-70, 0), False),
         f"{v.MARCA}3": ("inimigo mau longe", MAU, 1, True, (520, 0), False), f"{v.MARCA}4": ("invocado bom perto", BOM, INVOCADO, True, (0, 60), True)}
PALADINO = f"{v.MARCA}0"


def efeitos(ficha, op):
    """[p1] de cada efeito `op` gravado na ficha"""
    o, n = struct.unpack_from("<II", ficha, 0x2C4)
    passo, onde, p1 = (264, 8, 0x14) if ficha[0x33] else (48, 0, 4)
    return [struct.unpack_from("<i", ficha, i + p1)[0] for i in range(o, o + n * passo, passo) if struct.unpack_from("<H", ficha, i + onde)[0] == op]


def medir(save):
    """{nome: penalidades no acerto} e se o paladino esta invisivel"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    fichas = {}
    for i in range(n):
        a, t = struct.unpack_from("<II", g, o + 352 * i + 4)
        f = g[a:a + t]
        fichas[f[0x280:0x2A0].split(b"\0")[0].decode("latin1") if i else "protagonista"] = f
    # so o negativo: o guerreiro do molde tem +2 da classe (UVFI02B), que nao e da aura (02/01/2027)
    return {k: [z for z in efeitos(f, 278) if z < 0] for k, f in fichas.items()}, bool(efeitos(fichas.get(PALADINO, bytes(0x2D4)), 20))


def julgar(perto, longe):
    """perto e longe = medir() com o paladino ao lado e depois de ele sair"""
    out = []
    quem = {**{k: (x[0], x[5]) for k, x in GENTE.items()}, PALADINO: ("o paladino", False), "protagonista": ("mau da equipe, perto", False)}
    for k, (nome, sofre) in quem.items():
        if k not in perto[0] or k not in longe[0]:
            out.append(f"{nome}: sumiu do save")
            continue
        if perto[0][k] != ([-1] if sofre else []):
            out.append(f"{nome}: penalidades {perto[0][k]}, esperava {[-1] if sofre else []}")
        if longe[0][k]:
            out.append(f"{nome}: a penalidade ficou depois que ele saiu: {longe[0][k]}")
    if not perto[1]:
        out.append("a aura tirou a invisibilidade do paladino")
    return out


def preparar(base, equipe):
    """o save com o paladino, os quatro da volta e o protagonista mau; devolve tambem o lugar do protagonista"""
    molde = v.criados(equipe)[0]
    gente = [(molde[0], pc.nua(molde[1], 6, 0, (10, 1)))]
    for _, alinha, genero, *_ in GENTE.values():
        f = bytearray(pc.nua(molde[1], 2, 0, (10, 1)))
        f[0x27B], f[0x237], f[0x275] = alinha, genero, genero
        gente.append((molde[0], bytes(f)))
    g = bytearray(v.montar(base, gente))
    o = struct.unpack_from("<I", g, 0x20)[0]
    g[struct.unpack_from("<I", g, o + 4)[0] + 0x27B] = MAU
    return bytes(g), struct.unpack_from("<HH", g, o + 0x20)


def fases(x, y):
    a = lambda quem, acao: E(f'ActionOverride("{quem}",{acao})')  # noqa: E731
    lugar = [a(PALADINO, f"JumpToPoint([{x}.{y}])")] + [a(k, f"JumpToPoint([{x + d[4][0]}.{y + d[4][1]}])") for k, d in GENTE.items()]
    return [(1500, " ".join(lugar)), (1500, " ".join(a(k, "ChangeEnemyAlly(Myself,ENEMY)") for k in GENTE)), (2500, a(PALADINO, 'ReallyForceSpellRES("SPWI206",Myself)')),
            (1000, a(PALADINO, 'ReallyForceSpellRES("UVPLAUR",Myself)')), (9000, a(PALADINO, 'ReallyForceSpellRES("UVPLAUR",Myself)')),
            (3000, "uvLog('perto') " + E("SaveGame(1)")), (10000, a(PALADINO, f"JumpToPoint([{x - 900}.{y}])")), (3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        pasta = a.destino / "base"
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(a.base, pasta)
        gam = v.gam_de(pasta)
        novo, (x, y) = preparar(gam.read_bytes(), v.gam_de(a.equipe).read_bytes())
        gam.write_bytes(novo)
        p.rodar(a.copia, a.destino, {"aura": fases(x, y)}, {"aura": "log:UVREF.perto foto:perto log:UVREF.fim saves:fim,2 foto:fim"}, base={"aura": pasta})
    saves = sr.em_ordem((a.destino / "aura/fim").glob("000000001-*"))
    if len(saves) < 2:
        print(f"SEM PROVA: {len(saves)} save(s)")
        return 2
    perto, longe = medir(saves[0]), medir(saves[-1])
    print("ao lado:", perto, "\ndepois:", longe)
    ruim = julgar(perto, longe)
    print(*ruim or ["a aura pega so o inimigo mau e o invocado a 3 m, uma vez, e acaba quando ele sai"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
