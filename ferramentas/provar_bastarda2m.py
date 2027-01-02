#!/usr/bin/env python3
"""provar_bastarda2m.py - P308, componente 2100, em partida, numa COPIA: a bastarda troca de empunhadura pela habilidade dela, ida e volta, quantas vezes se quiser, e volta a ser o item verdadeiro.

A primeira pessoa da equipe recebe uma bastarda, usa a habilidade (vira a de duas maos), segura, usa outra vez (volta a original) e mais uma (de novo a de duas maos). Um save depois de cada passo diz o que ha na mochila.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_bastarda2m.py COPIA DESTINO --base SAVE_DO_EET [--arma sw1h62] [--so-comparar]     (~2 min)
Saida 0 = um e so um item em cada passo, o certo, e identificado; 1 = diferente; 2 = a partida nao acabou. Fotos: duas-maos, inventario.
"""
import argparse
import json
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import auditar_fichas as af  # noqa: E402
import bastarda2m as b2  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

PASSOS = ("recebeu", "duas", "uma", "outra")


def fases(arma, irma):
    def eu(*acoes):
        return " ".join(r.eval_(f"ActionOverride(Player1,{a})") for a in acoes)

    def pega(x):
        return (3500, eu("ClearActions(Myself)", f'XEquipItem("{x}",Myself,SLOT_WEAPON0,EQUIP)', "SelectWeaponAbility(SLOT_WEAPON0,0)"))
    usa = (4500, eu("UseItemSlotAbility(Myself,SLOT_WEAPON0,1)"))
    salva = (6000, r.eval_("SaveGame(1)"))
    return [(2500, eu(f'CreateItem("{arma}",0,0,0)', f'SetItemFlags("{arma}",IDENTIFIED,TRUE)')), salva, pega(arma), usa, salva, pega(irma), (5000, "uvLog('segura')"), usa, salva, pega(arma), usa, salva, (1000, "uvLog('fim')")]


def itens(save, quais):
    """[(item, identificado?)] da primeira pessoa, so os de `quais`"""
    g = v.gam_de(save).read_bytes()
    o, = struct.unpack_from("<I", g, 0x20)
    co, ct = struct.unpack_from("<II", g, o + 4)
    c = g[co:co + ct]
    io, q = struct.unpack_from("<II", c, 0x2BC)
    tem = [(af.res(c[io + 20 * k:io + 20 * k + 8]).lower(), struct.unpack_from("<I", c, io + 20 * k + 16)[0] & 1) for k in range(q)]
    return [(i, bool(f)) for i, f in tem if i in quais]


def julgar(vistos, arma, irma):
    ruim = []
    for passo, certo in zip(PASSOS, (arma, irma, arma, irma)):
        x = vistos[passo]
        if [i for i, _ in x] != [certo]:
            ruim.append(f"{passo}: ha {x}, o certo e so {certo}")
        elif not x[0][1]:
            ruim.append(f"{passo}: {certo} veio sem identificar")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=Path.home() / ".cache/eet-prova-volta/base", help="partida do EET de onde a prova parte")
    ap.add_argument("--arma", default="sw1h62")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar and not (a.base / "BALDUR.gam").exists():
        ap.error(f"--base {a.base}: nao e uma partida do EET (falta BALDUR.gam)")
    irma = json.loads(b2.NOMES.read_text())[a.arma]
    if not a.so_comparar:
        from provar_corpos import livre  # noqa: PLC0415
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        ov = a.copia / "override"
        menu, alvo, l = ov / "ui.menu", ov / r.LUA, Leitor(a.copia)
        if alvo.exists():
            print("outra prova esta usando esta copia")
            return 2
        if not l.ler(irma, "itm"):
            print("o componente 2100 nao esta nesta copia")
            return 2
        shutil.rmtree(a.destino, ignore_errors=True)
        velho = {x: lembra(x) for x in (l.over[f"{i}.itm"] for i in (a.arma, irma))}
        original, fs = lembra(menu), fases(a.arma, irma)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        quando = [i for i, (_, x) in enumerate(fs, 1) if "SaveGame" in x]
        roteiro = v.ABRE + "".join(f"log:UVREF.fase.{n}[.] " + ("log:UVREF.segura foto:duas-maos tecla:i espera:1.5 foto:inventario tecla:i " if p == "uma" else "") + f"saves:{p},{k} "
                                   for k, (n, p) in enumerate(zip(quando, PASSOS), 1)) + "foto:fim"
        try:
            for f, b in velho.items():
                f.write_bytes(livre(b))
            alvo.write_text(r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fs) + "}\n", encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), r.GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.base, "uvN=1", roteiro.split())
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
            for f, b in velho.items():
                devolve(f, b)
    saves = {p: v.ultimo(a.destino / "partida" / p) for p in PASSOS}
    if not all(saves.values()):
        print("SEM PROVA: a partida nao chegou ao fim:", [p for p, s in saves.items() if not s])
        return 2
    vistos = {p: itens(s, (a.arma, irma)) for p, s in saves.items()}
    ruim = julgar(vistos, a.arma, irma)
    print(*(f"{p}: {x}" for p, x in vistos.items()), *ruim, sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
