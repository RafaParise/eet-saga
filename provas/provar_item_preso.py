#!/usr/bin/env python3
"""provar_item_preso.py - P196, em partida, numa COPIA com o componente 1260: o Escudo Grande comprado da Deirdre se veste, se tira e se larga, com o mouse (univo-core, 29/12/2026)
UVT0 compra o escudo na loja dela (11deird), veste, tira, larga no chao; larga tambem um olho de lince do bau do necromante (zmisc16), que vinha sem icone.
UVT1 e o controle: tem na mochila o escudo antigo (shld18, a copia das criaturas), que NAO pode sair dali: se sair, o mouse da prova nao diz nada sobre item preso.
Uso: ~/.cache/eet-vaga.sh python3 provar_item_preso.py COPIA DESTINO [--equipe SAVE] [--so-comparar]      ~2 min
Saida 0 = certo; 1 = ficou preso, ou o antigo ainda se vende; 2 = sem prova
"""
import argparse
import shutil
import sys
from pathlib import Path

import conferir_itens_do_norte as c  # noqa: F401  poe o caminho da EET
import provar_ida_ao_vale as ida
import foto_jogo  # noqa: E402
import provar_aprender as a  # noqa: E402
import provar_arma_proibida as ap_  # noqa: E402

E, EU, v, cp, p, pn = a.E, a.EU, a.v, a.cp, a.p, a.pn
LOJA, ANTIGO, PEDRA, ESCUDO, MOCHILA = "11deird", "SHLD18", "ZMISC16", 2, ap_.MOCHILA
GRANDES = {"SHLD05", "SHLD15", "SHLD16"}
PARADAS = ("comprou", "vestiu", "tirou", "largou")  # o jogo so guarda 4 saves rapidos: o controle vai no mesmo save do largou


def leva(de, para):
    return f"clique:INVENTORY/{de} espera:0.8 clique:INVENTORY/{para} espera:1 "


def fases(nome):
    salva = E("SaveGame(1)")
    fs = [(1500, "C:CreateCreature('ribald') " + E("GiveGoldForce(400000)")), (900, "Infinity_OnPortraitLClick(1)"), (4500, E(f'ActionOverride("ribald",StartStore("{LOJA}","{EU}"))')),
          (1500, f"uvMarcaCurta([[{nome}]])"), (1500, "uvLog('marcou.')"), (1500, "if store and store.storeItems then storeScreen:OnBuyItemButtonClick() end"), (6000, "uvLog('fechar.')"), (4000, salva)]
    for x in (*PARADAS[1:3], "controle", "largou"):
        fs += [(1000, "e:SelectEngine(inventoryScreen)"), (1500, f"Infinity_OnPortraitLClick({2 if x == 'controle' else 1})"), (9000, f"uvLog('{x}.')"), (1500, "e:SelectEngine(worldScreen)"), *([(4000, salva)] if x != "controle" else [])]
    return fs + [(500, "uvLog('fim.')")]


def passos():
    faz = {"vestiu": leva("group0", "shield"), "tirou": leva("shield", "group0"), "largou": leva("group0", "ground0") + leva("group1", "ground1"), "controle": leva("group0", "ground2")}
    t = f"log:UVREF.marcou[.] foto:loja log:UVREF.fechar[.] foto:comprou clique:{cp.PRONTO} "
    return t + "".join(f"log:UVREF.{x}[.] espera:1 {faz[x]}foto:{x} " for x in (*PARADAS[1:3], "controle", "largou")) + "log:UVREF.fim[.] espera:2 saves:s0,4"


def comparar(lidos, na_loja):
    """lidos = {parada: (itens de UVT0, itens de UVT1, {item no chao})}; na_loja = o que a Deirdre vende"""
    if set(lidos) != set(PARADAS):
        return 2, [f"SEM PROVA: so {sorted(lidos)}"]
    eu = {x: lidos[x][0] for x in PARADAS}
    novo = next((i for i in eu["comprou"].values() if i in GRANDES | {ANTIGO}), None)
    if not novo:
        return 2, ["SEM PROVA: o escudo nao foi comprado"]
    ruim = [f"a Deirdre ainda vende {ANTIGO}"] if ANTIGO.lower() in na_loja or novo == ANTIGO else []
    ruim += [f"{novo} nao se veste"] if eu["vestiu"].get(ESCUDO) != novo else []
    ruim += [f"{novo} nao sai do braco"] if ESCUDO in eu["tirou"] or novo not in eu["tirou"].values() else []
    ruim += [f"{i} nao se larga" for i in (novo, PEDRA) if i in eu["largou"].values()]
    ruim += [f"{i} largado, mas nao esta no chao" for i in (novo, PEDRA) if i not in eu["largou"].values() and i not in lidos["largou"][2]]
    if ANTIGO not in lidos["largou"][1].values():
        return 2, ruim + [f"SEM PROVA: o controle ({ANTIGO}) saiu da mochila; o mouse da prova larga ate item preso"]
    return int(bool(ruim)), ruim or [f"{novo} comprado, vestido, tirado e largado; {PEDRA} largada; o antigo {ANTIGO} ficou preso, como se esperava"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, l = o.copia.resolve(), cp.Leitor(o.copia)
    if not o.so_comparar:
        base = o.destino / "base"
        shutil.rmtree(o.destino, ignore_errors=True)
        shutil.copytree(p.BASE, base)
        reg, molde = next(z for z in v.criados(v.gam_de(o.equipe or ida.equipe()).read_bytes()) if z[1][0x273] == 2)
        b = bytearray(pn.ficha(molde, 2, (10, 0)))
        b[0x238] = 18  # forca do escudo grande
        gam = v.gam_de(base)
        gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, ap_.com_itens(b, i)) for i in ({MOCHILA + 1: PEDRA}, {MOCHILA: ANTIGO})])))
        nome = l.txt(cp.ler_itm(l.ler("shld05", "itm"))["ident"])
        for n, linhas in p.rodar(o.copia, o.destino, {"preso": fases(nome)}, {"preso": passos()}, base={"preso": base}, ganchos=a.GANCHOS, extra=a.d.GASTA + a.t.AJUDA + a.pc.AJUDA + cp.LUA + a.LUA).items():
            print(*(f"{n}: {y}" for y in linhas if not y.startswith(("fase", "console"))), sep="\n")
    saves = sorted((o.destino / "preso/s0").glob("000000001-*"), key=lambda x: v.gam_de(x).stat().st_mtime)
    lidos = {}
    for x, s in zip(PARADAS, saves):
        eles = [ap_.ler_itens(f) for _, f in v.criados(v.gam_de(s).read_bytes())]
        lidos[x] = (eles[0], eles[1], {i for i in GRANDES | {ANTIGO, PEDRA} if ap_.no_chao(s, i)})
    s, linhas = comparar(lidos, {i.lower() for i, *_ in cp.ler_sto(l.ler(LOJA, "sto"))[2]})
    print(*linhas, sep="\n")
    return s


if __name__ == "__main__":
    sys.exit(main())
