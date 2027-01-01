#!/usr/bin/env python3
"""provar_norte.py - P289, numa COPIA com o componente 1970: na volta da 1a viagem o jogo conta o que veio e poe o resto a venda, sem perder nem dobrar item.

Em Barba de Ulgoth a equipe tem um item do Norte na mochila, um DENTRO de uma bolsa, um com um convidado e o gemeo de um unico. A volta e marcada (UVVOLTOU1), sem jogar o Icewind Dale:
isso e do provar_viagem.py. Depois visita as lojas do BG1, ganha uma copia, e um convidado outra (como se comprassem; a compra na tela e do provar_compra_norte, univo-core) e vai ao Mercado do Aventureiro.
Confere no save: cada item da lista aprovada na loja certa, uma vez so, menos os quatro que nao podem estar; o comprado nao reaparece; e o que sobrou do BG1 passa ao BG2.
Uso: python3 ferramentas/provar_norte.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~4 min)     Saida 0 = certo; 1 = defeito; 2 = a partida nao acabou.
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as c  # noqa: E402
import gerar_itens_do_norte as gn  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

VEIO = {"mochila": "valiant", "bolsa": "spine", "convidado": "intrces"}
GEMEO = ("cdgond", "beltgon")  # a equipe tem o 1o: o 2o nao pode ir a venda
COMPRADO = "applebn"
DO_CONVIDADO = "amulbar"  # da Cerca Alta, comprado por um convidado
BOLSA = "bag02"
VISITAS = ("bg1001", "bg3301", "bg3202", "ar0702")
PARADAS = ("antes", "volta", *VISITAS[1:])


def fases(copias):
    ev, salva = r.eval_, r.eval_("SaveGame(1)")
    vai = lambda a: (12000, f"game:SelectAll() uvC:MoveToArea('{a.upper()}')")  # noqa: E731
    ganha = [f'ActionOverride(Player1,GiveItemCreate("{i}",Player1,1,0,0))' for i in (VEIO["mochila"], BOLSA, GEMEO[0])]
    # o heroi da prova tem 12 de vida: em 27/12 o golem da Cerca Alta o matou e a partida acabou antes de Athkatla
    imortal = [(1000, ev('ActionOverride(Player1,GiveItemCreate("MINHP1",Myself,1,0,0))')), (1000, ev('ActionOverride(Player1,XEquipItem("MINHP1",Myself,SLOT_RING_LEFT,EQUIP))'))]
    return [(5000, ev('SetGlobal("Chapter","GLOBAL",6)')), vai("bg1001"), *imortal,
            (4000, " ".join(ev(x) for x in [*ganha, f'AddStoreItem("{BOLSA}","{VEIO["bolsa"]}",1,1)', 'ActionOverride(Player1,CreateCreatureObject("kivan6",Player1,0,0,0))'])),
            (4000, " ".join(ev(x) for x in ['ActionOverride("Kivan",ChangeEnemyAlly(Myself,FAMILIAR))', f'ActionOverride("Kivan",GiveItemCreate("{VEIO["convidado"]}",Myself,1,0,0))'])),
            (6000, salva), (40000, ev('SetGlobal("UVVOLTOU1","GLOBAL",1)')), (6000, salva),
            vai("bg3301"), (15000, ev(f'ActionOverride(Player1,GiveItemCreate("{copias[COMPRADO]}",Player1,1,0,0))')), (6000, salva),
            vai("bg3202"), (4000, ev('ActionOverride(Player1,CreateCreatureObject("montar6",Player1,0,0,0))')),
            (15000, " ".join(ev(x) for x in ['ActionOverride("Montaron",ChangeEnemyAlly(Myself,FAMILIAR))', f'ActionOverride("Montaron",GiveItemCreate("{copias[DO_CONVIDADO]}",Myself,1,0,0))'])), (6000, salva), vai("ar0702"), (30000, ""), (6000, salva), (1000, "uvLog('fim')")]


def lua(copias):
    return r.MOTOR + p.FALA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases(copias)) + "}\n"


def passos(copias):
    t, nomes = v.ABRE, iter(PARADAS)
    for i, (_, x) in enumerate(fases(copias), 1):
        t += f"log:UVREF.fase.{i}[.] " * 2
        if "SaveGame" in x:
            nome = next(nomes)
            t += f"espera:3 foto:{nome} saves:{nome},0 "
    return t.split()


def ler(save):
    g = v.gam_de(save).read_bytes()
    s = pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes())
    est = {}
    for n, b in s.items():
        if n.endswith(".STO"):
            o, k = struct.unpack_from("<II", b, 0x34)
            est[n[:-4].lower()] = collections.Counter(c.txt(b[o + 28 * q:o + 28 * q + 8]).lower() for q in range(k))
    return {"var": p.variaveis(g), "lojas": est, "area": pas.ler(save)["area"].lower()}


def comparar(s, itens, onde, copias):
    """[defeitos]; itens = os da 1a viagem; onde = {item: {jogo: loja}}"""
    ruim = []
    a, d = s["antes"], s["volta"]
    if any(k.startswith("uvj0") for k in a["var"]) or a["var"].get("uvnorte1"):
        ruim.append("contou antes da volta")
    if d["var"].get("uvnorte1") != 1:
        ruim.append(f"a conta nao fechou: UVNORTE1 = {d['var'].get('uvnorte1')}")
    veio = {i for i in itens if d["var"].get(copias[i]) == 99}
    ruim += [f"{q}: {i} veio e nao foi contado" for q, i in VEIO.items() if i not in veio]
    ruim += [f"{i} contado como vindo, e nao veio" for i in sorted(veio - set(VEIO.values()) - {GEMEO[1]})]  # o gemeo conta como vindo: e a regra
    fora = veio | {GEMEO[1]}
    fim = s[PARADAS[-1]]
    for x, area in enumerate(VISITAS):
        q = s[("volta", *VISITAS[1:])[x]]
        if q["area"] != area:
            ruim.append(f"{area}: a equipe esta em {q['area']}")
        for i in itens:
            for j, loja in onde[i].items():
                if gn.AREA[loja] != area:
                    continue
                n, quer = q["lojas"].get(loja, {}).get(copias[i], 0), 0 if i in fora or (i in (COMPRADO, DO_CONVIDADO) and area == VISITAS[-1]) else 1
                if n != quer:
                    ruim.append(f"{area} {loja}: {i} ({copias[i]}) aparece {n} vez(es), devia {quer}; UVJ = {q['var'].get(copias[i])}")
    ruim += [f"comprado por {quem} ({i}): ficou em {fim['var'].get(copias[i])}, devia 99" for quem, i in (("gente da equipe", COMPRADO), ("convidado", DO_CONVIDADO)) if fim["var"].get(copias[i]) != 99]
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    copias = {o: n for n, o in re.findall(r"(?m)^  ~(uvj\d{3}) (\S+) \d+~", gn.TPH.read_text(encoding="utf-8"))}
    # o que cada item espera: dos proprios roteiros gerados, {item: {estado: loja}}
    t = gn.TPH.read_text(encoding="utf-8")
    dono, onde = {n: o for o, n in copias.items()}, {}
    # a quantidade vai multiplicada pelas cargas do item (651b50f)
    for loja, n in re.findall(r'AddStoreItem\("(\w+)","(uvj\d{3})",\d+,1\)', t):
        onde.setdefault(dono[n], {})[loja] = loja
    itens = sorted({dono[n.lower()] for n in re.findall(r'Global\("UVNORTE1","GLOBAL",1\)[^\n]*\n(?:[^\n]*\n){0,5}?    SetGlobal\("(UVJ\d{3})"', t)})
    if not a.so_comparar:
        p.jogar(a, lua(copias), passos(copias), 2)
    lidas = {}
    for nome in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        lidas[nome] = ler(s)
        print(nome, lidas[nome]["area"], {q: sum(k.startswith("uvj") for k in x.elements()) for q, x in lidas[nome]["lojas"].items() if any(k.startswith("uvj") for k in x)})
    ruim = comparar(lidas, itens, onde, copias)
    print(len(itens), "itens da 1a viagem;", len(ruim), "defeito(s)", *ruim[:40], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
