#!/usr/bin/env python3
"""provar_familiar_comprado.py - P172, em partida, numa COPIA com o componente 1230: o pergaminho de Encontrar Familiar (scrl6d) se compra numa loja de cada jogo e a magia se aprende (univo-core, 29/12/2026)
Um mago compra um pergaminho em cada uma das oito lojas, pela tela, com foto antes e depois; depois copia um para o livro, pela mochila. A loja e aberta por StartStore, sem ir ate a area dela: o estoque e o do arquivo.
Uso: ~/.cache/eet-vaga.sh python3 provar_familiar_comprado.py COPIA DESTINO [--equipe SAVE] [--so-comparar]      ~3 min
Saida 0 = 8 comprados e a magia no livro; 1 = faltou; 2 = sem prova
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

import conferir_itens_do_norte as c  # noqa: F401  poe o caminho da EET
import provar_ida_ao_vale as ida
import foto_jogo  # noqa: E402
import provar_aprender as a  # noqa: E402

E, EU, v, cp, p, pn = a.E, a.EU, a.v, a.cp, a.p, a.pn
LOJAS = {"highhedg": "BG1", "bdsorcsc": "SoD", "ribald": "BG2", "25spell": "ToB", "kuork1": "IWD1", "50nym2": "IWD2", "bpding01": "BP1", "ohbmhsm": "BP2"}
ITEM = "scrl6d"


def magia(itm):
    """a magia que o pergaminho ensina (efeito 147)"""
    fx = struct.unpack_from("<I", itm, 0x6A)[0]
    return next(itm[k + 0x14:k + 0x1C].split(b"\0")[0].decode().lower() for k in range(fx, len(itm) - 47, 48) if struct.unpack_from("<H", itm, k)[0] == 147)


def fases(nome):
    fs = [(1500, "C:CreateCreature('ribald') " + E("GiveGoldForce(400000)")), (900, "Infinity_OnPortraitLClick(1)"), (3000, E("SaveGame(1)"))]
    for s in LOJAS:
        fs += [(4500, E(f'ActionOverride("ribald",StartStore("{s}","{EU}"))')), (1200, f"uvMarcaCurta([[{nome}]])"), (1500, f"uvLog('marcou.{s}.')"), (1500, "if store and store.storeItems then storeScreen:OnBuyItemButtonClick() end"),
               (6000, f"uvLog('comprou.{s}.')")]
    return fs + [(3000, E("SaveGame(1)")), (12000, "uvLog('mochila.')"), (4000, E("SaveGame(1)")), (500, "uvLog('fim.')")]


def passos():
    t = "".join(f"log:UVREF.marcou.{s}[.] foto:{s} log:UVREF.comprou.{s}[.] foto:{s}-comprou clique:{cp.PRONTO} " for s in LOJAS)
    return t + f"log:UVREF.mochila[.] {foto_jogo.MOCHILA} espera:3 foto:mochila direito:INVENTORY/group0 espera:1.5 foto:pergaminho clique:ITEM_DESCRIPTION/itemDescRightButtonAction espera:1.5 foto:copiou clique:POPUP_INFO/DONE_BUTTON espera:1 tecla:Escape log:UVREF.fim[.] espera:2 saves:s0,3"


def comparar(saves, spl):
    """saves = [(ouro, quantos pergaminhos, magias do livro)] no comeco, depois das compras e depois de copiar"""
    if len(saves) != 3:
        return 2, [f"SEM PROVA: {len(saves)} saves de 3"]
    (o0, n0, m0), (o1, n1, _), (_, n2, m2) = saves
    if spl in m0:
        return 2, ["SEM PROVA: o mago ja sabia a magia"]
    ruim = [f"{n1 - n0} pergaminhos comprados, e nao {len(LOJAS)}"] if n1 - n0 != len(LOJAS) else []
    ruim += ["o ouro nao baixou"] if o1 >= o0 else []
    ruim += [f"a magia {spl} nao entrou no livro"] if spl not in m2 else []
    ruim += [f"copiar gastou {n1 - n2} pergaminhos, e nao 1"] if n1 - n2 != 1 else []
    return int(bool(ruim)), ruim or [f"{len(LOJAS)} pergaminhos comprados por {o0 - o1} moedas; {spl} no livro, um pergaminho gasto"]


def ler(save):
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    quantos, sabe = 0, set()
    for i in range(n):
        co, ct = struct.unpack_from("<II", g, o + 352 * i + 4)
        f = g[co:co + ct]
        io, q = struct.unpack_from("<II", f, 0x2BC)
        quantos += sum(max(1, struct.unpack_from("<H", f, k + 10)[0]) for k in range(io, io + 20 * q, 20) if f[k:k + 8].split(b"\0")[0].lower() == ITEM.encode())
        if v.c.txt(f[0x280:0x2A0]) == EU:
            sabe = a.conhece(f)
    return struct.unpack_from("<I", g, 0x18)[0], quantos, sabe


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, l = o.copia.resolve(), cp.Leitor(o.copia)
    itm = l.ler(ITEM, "itm")
    if not o.so_comparar:
        base = o.destino / "base"
        shutil.rmtree(o.destino, ignore_errors=True)
        shutil.copytree(p.BASE, base)
        reg, molde = next(z for z in v.criados(v.gam_de(o.equipe or ida.equipe()).read_bytes()) if z[1][0x273] == 2)
        gam = v.gam_de(base)
        gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, a.ficha(molde, "compra"))])))
        for n, linhas in p.rodar(o.copia, o.destino, {"familiar": fases(l.txt(cp.ler_itm(itm)["ident"]))}, {"familiar": passos()}, base={"familiar": base}, ganchos=a.GANCHOS, extra=a.d.GASTA + a.t.AJUDA + a.pc.AJUDA + cp.LUA + a.LUA).items():
            print(*(f"{n}: {y}" for y in linhas if not y.startswith(("fase", "console"))), sep="\n")
    s, linhas = comparar([ler(x) for x in sorted((o.destino / "familiar/s0").glob("000000001-*"), key=lambda x: v.gam_de(x).stat().st_mtime)], magia(itm))
    print(*linhas, sep="\n")
    return s


if __name__ == "__main__":
    sys.exit(main())
