#!/usr/bin/env python3
"""provar_magia_iwd.py - P17, numa COPIA: magias do Icewind Dale lancadas de verdade e o machado de duas maos na mao, com foto.

O protagonista equipa o Machado de Duas Maos e lanca Bolas de Neve de Snilloc (SPWI204) e Redemoinho (SPPR616) no chao.
Confere no save que o machado esta equipado; o efeito das magias se confere a olho nas fotos.
Uso: python3 ferramentas/provar_magia_iwd.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~1 min)
Saida 0 = tudo certo; 1 = nao; 2 = a partida nao acabou.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_familiar as p  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

PONTO = "1230.720"  # chao vazio ao lado: ninguem morre pela prova
MACHADO = "CDAX2H2"
MAGIAS = (("neve", "SPWI204"), ("redemoinho", "SPPR616"))


def lua():
    ev = r.eval_
    fases = [(2500, f"C:CreateItem('{MACHADO.lower()}') C:CreateItem('{MACHADO.lower()}')"), (2500, ev(f'ActionOverride(Player1,XEquipItem("{MACHADO}",Player1,SLOT_WEAPON0,EQUIP))')),
             (6000, p.OLHA + ev("SaveGame(1)"))]
    for nome, spl in MAGIAS:
        # o golpe da foto: a magia sai na hora e a foto vem 1,5 s depois
        fases += [(2500, ev(f'ActionOverride(Player1,ReallyForceSpellPointRES("{spl}",[{PONTO}]))') + f" uvLog('magia {nome}.')"), (3000, "uvLog('passou')")]
    fases += [(1000, "uvLog('fim')")]
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases) + "}\n"


def na_mao(save):
    """o que o protagonista tem na 1a vaga de arma"""
    g = v.gam_de(save).read_bytes()
    o, = struct.unpack_from("<I", g, 0x20)
    co, ct = struct.unpack_from("<II", g, o + 4)
    cre = g[co:co + ct]
    vagas, itens = struct.unpack_from("<II", cre, 0x2B8)
    i, = struct.unpack_from("<h", cre, vagas + 2 * 9)
    return cre[itens + 20 * i:itens + 20 * i + 8].split(b"\0")[0].decode("latin-1").upper() if i >= 0 else ""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        p.jogar(a, lua(), (v.ABRE + "log:UVREF.fase.3[.] espera:3 foto:machado saves:depois,0 " + "".join(f"log:UVREF.magia.{n}[.] espera:0.6 foto:{n} espera:1 foto:{n}-2 " for n, _ in MAGIAS)
                           + "log:UVREF.fim espera:1 foto:fim").split(), 0)
    s, pasta = v.ultimo(a.destino / "partida" / "depois"), a.destino / "partida"
    if not s or not (pasta / "fim.png").is_file():
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    arma = na_mao(s)
    print("na mao:", arma, "| itens:", sum(pas.ler(s)["itens"].values()))
    return int(arma != MACHADO)


if __name__ == "__main__":
    sys.exit(main())
