#!/usr/bin/env python3
"""provar_recrutas_do_livro.py - P319/P322, em partida, numa COPIA com o 2190: quem entra na equipe ja no nivel recebe os poderes dos niveis passados.

Fichas nuas ja no nivel (sem poder nenhum), com nome de roteiro de companheiro, em partidas de cinco. O save tirado depois de entrar tem de trazer os usos e os
efeitos que a tabela daria ate aquele nivel, uma vez so (salva de novo um minuto depois). Controles: o guerreiro/mago nao recebe nada, e quem se chama None (criado pelo jogador) tambem nao.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_recrutas_do_livro.py COPIA DESTINO --equipe SAVE [--so-comparar] [--partidas 0,1,2]     (~2 min por partida)
Saida 0 = certo; 1 = faltou, sobrou ou dobrou; 2 = sem prova
"""
import argparse
import os
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import classes_do_livro as cl  # noqa: E402
import convidados  # noqa: E402
import pericias  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_classes_do_livro as pl  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = pn.E
NENHUM = "nenhum"
# (kit das fichas ou NENHUM, classe, niveis da ficha, nivel que conta, nome de roteiro None?)
CASOS = (("FIGHTER", 2, (17, 0), 17, False), ("CLERIC", 3, (10, 0), 10, False), ("THIEF", 4, (26, 0), 26, False), ("BARBARIAN", 2, (12, 0), 12, False), (NENHUM, 7, (12, 12), 0, False),
         ("PALADIN", 6, (20, 0), 20, False), ("SHAPESHIFTER", 11, (13, 0), 13, False), ("ILLUSIONIST", 14, (3, 11), 11, False), ("SORCERER", 19, (12, 0), 12, False), (NENHUM, 2, (17, 0), 0, True),
         ("DRAGON_DISCIPLE", 19, (15, 0), 15, False), ("OHTYR", 3, (17, 0), 17, False), ("BEASTMASTER", 12, (11, 0), 11, False), ("MONK", 20, (19, 0), 19, False), ("BOUNTY_HUNTER", 4, (13, 0), 13, False))
PARTIDAS = tuple(tuple(range(i, i + 5)) for i in range(0, len(CASOS), 5))


def valor_do_kit(l, kit):
    """o campo 0x244 da ficha: a palavra alta do kit vem primeiro"""
    k = 0x4000
    for w in (x.split() for x in l.ler("kitlist", "2da").decode("latin1").splitlines()[3:]):
        if len(w) > 9 and w[1] == kit:
            k = int(w[9], 0)
            k = 0x4000 | int(w[0]) if 0x4000 < k < 0x8000 else k
    return (k & 0xFFFF) << 16 | k >> 16


def pessoa(l, reg, molde, caso):
    kit, classe, niveis, _, _ = caso
    b = bytearray(pn.ficha(molde, classe, niveis))
    struct.pack_into("<I", b, 0x244, valor_do_kit(l, kit))
    return reg, bytes(b)


def fases():
    return [(1500, "uvLog('comeca')"), (12000, E("SaveGame(1)")), (15000, "uvLog('meio')"), (3500, E("SaveGame(2)")), (500, "uvLog('fim')")]


def julgar(m, caso, fichas, troca=None):
    """[defeitos] de uma pessoa nas duas paradas; troca = {nome de antes: nome que o 2750 e o 2870 deixaram}"""
    kit, _, _, nivel, _ = caso
    out = []
    for quando, f in zip(("ao entrar", "depois"), fichas):
        if kit == NENHUM:
            x = pl.c.ler_cre(f)
            tem = {rec.upper() for (_, _, rec) in x["efeitos"]} | {k.upper() for k in x["memo"]}
            out += [f"{quando}: ficou com {k}" for k in sorted(tem & {n.upper() for n in m.spl} - {cl.RECRUTAS.upper()})]  # a marca de quem ja recebeu fica em todos
        else:
            out += [f"{quando}: {e}" for e in pl.erros(f, m, kit, nivel, troca) if not e.startswith(cl.RECRUTAS.upper())]
    return out


def fichas_do(save, quantas):
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    vagas = {struct.unpack_from("<H", g, o + 352 * i + 2)[0]: g[slice(*(lambda c, t: (c, c + t))(*struct.unpack_from("<II", g, o + 352 * i + 4)))] for i in range(n)}
    return [vagas.get(i + 1) for i in range(quantas)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--partidas", type=lambda x: [int(n) for n in x.split(",")], default=list(range(len(PARTIDAS))))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    a.destino.mkdir(parents=True, exist_ok=True)
    l = Leitor(a.copia)
    m, troca = cl.montar(l), cl.DepoisDoEnxuga(a.copia).troca  # 01/01/2027: sem isto, o poder juntado a outro igual era cobrado pelo nome velho
    if not a.so_comparar:
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        os.environ["UVABRIU_SO"] = f"{convidados.compilar()} {pericias.compilar()}"
        for k in a.partidas:
            base = a.destino / f"base-{k}"
            shutil.rmtree(base, ignore_errors=True)
            shutil.copytree(p.BASE, base)
            gam = v.gam_de(base)
            g = bytearray(pn.forte(v.montar(gam.read_bytes(), [pessoa(l, reg, molde, CASOS[i]) for i in PARTIDAS[k]])))
            o, n = struct.unpack_from("<II", g, 0x20)
            for j in range(n):
                vaga, cre = struct.unpack_from("<H", g, o + 352 * j + 2)[0], struct.unpack_from("<I", g, o + 352 * j + 4)[0]
                if vaga and CASOS[PARTIDAS[k][vaga - 1]][4]:
                    g[cre + 0x280:cre + 0x2A0] = b"None".ljust(32, b"\0")
            gam.write_bytes(g)
            res = p.rodar(a.copia, a.destino, {f"r{k}": fases()}, {f"r{k}": "log:UVREF.comeca log:UVREF.meio log:UVREF.meio foto:recrutas log:UVREF.fim saves:s0,0"}, base={f"r{k}": base}, juntos=1)
            print(*(x for x in res[f"r{k}"] if x.startswith(("ERRO", "nao"))), sep="\n")
    s = 0
    for k in a.partidas:
        saves = [next(iter(sorted((a.destino / f"r{k}/s0").glob(f"00000000{q}-*"))), None) for q in (1, 2)]
        if not all(saves):
            print(f"SEM PROVA: partida {k}: falta save")
            s = s or 2
            continue
        lidas = [fichas_do(x, 5) for x in saves]
        for j, i in enumerate(PARTIDAS[k]):
            ruim = julgar(m, CASOS[i], [q[j] for q in lidas], troca)
            print(f"{'ERRADO' if ruim else 'certo '} {CASOS[i][0]} classe {CASOS[i][1]} nivel {CASOS[i][2]}{' (None)' if CASOS[i][4] else ''}")
            print(*("    " + x for x in ruim[:8]), sep="\n", end="\n" if ruim else "")
            s = 1 if ruim else s
    return s


if __name__ == "__main__":
    sys.exit(main())
