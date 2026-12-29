#!/usr/bin/env python3
"""sondar_arma_de_longe.py - P341 (EET): o gatilho IsWeaponRanged distingue as duas habilidades da MESMA arma de arremesso, ou so olha o item? Em partida, numa COPIA _prova-*. (parise-linux, 29/12/2026)

Cada heroi responde por si (Myself) e uma criatura responde pelo Player1. No meio, as armas de arremesso trocam de habilidade sem trocar de arma, e depois voltam. Uma leitura por segundo diz em quanto tempo o gatilho vira.
Controles: adaga comum (perto) e arco (longe).
Uso: ~/.cache/eet-vaga.sh python3 sondar_arma_de_longe.py COPIA DESTINO [--so-comparar]      ~1 min
Saida 0 = distingue; 1 = nao distingue; 2 = sem prova (falta leitura ou controle errado)
"""
import argparse
import re
import sys
from pathlib import Path

import medir_arma_vigiada as g
import medir_ataques_arco as m
import provar_poderes_lancados as t
from provar_chamados import fases as cena_de

# (o que e, arma, habilidade no comeco, na troca, resposta certa em cada uma). Habilidade 0 = longe e 1 = perto nas armas de arremesso
CASOS = (("adaga comum", "DAGG01", 0, 0, (1, 1)), ("arco", "BOW01", 0, 0, (2, 2)), ("adaga de arremesso, de perto para longe", "UVDAGG2", 1, 0, (1, 2)), ("adaga de arremesso, de longe para perto", "UVDAGG2", 0, 1, (2, 1)),
         ("martelo de arremesso, de perto para longe", "Z0HAMT05", 1, 0, (1, 2)), ("martelo de arremesso, de longe para perto", "Z0HAMT05", 0, 1, (2, 1)),
         ("machadinha, de perto para longe", "AX1H04", 1, 0, (1, 2)), ("machadinha, de longe para perto", "AX1H04", 0, 1, (2, 1)), ("Player1, adaga de arremesso, de perto para longe", "UVDAGG2", 1, 0, (1, 2)))
CONTROLES, JOGADOR, LEITURAS = 2, len(CASOS) - 1, 6
PERTO_LONGE = {1: "perto", 2: "longe", None: "nao leu"}


def roteiro():
    return "".join(f"""IF
  {nao}IsWeaponRanged({quem})
  !Global("UVN{g_}XX","GLOBAL",{v})
THEN
  RESPONSE #100
    SetGlobal("UVN{g_}XX","GLOBAL",{v})
    Continue()
END
""" for g_, quem in (("R", "Myself"), ("P", "Player1")) for nao, v in (("", 2), ("!", 1)))


def fases(E, cria):
    quem = [f'"uvza{i:02}"' for i in range(JOGADOR)] + ["Player1"]
    junto = lambda xs: [(100, " ".join(E(x) for x in xs))]  # noqa: E731
    poe = lambda k: junto([f"ActionOverride({q},SelectWeaponAbility(SLOT_WEAPON0,{c[k]}))" for q, c in zip(quem, CASOS)])  # noqa: E731
    var = [f"UVNR{i:02}" for i in range(JOGADOR)] + ["UVNP00"]
    le = lambda k: [(1000, f"uvLog('le {k} '" + "".join(f"..Infinity_GetScriptVarInt('{x}')..' '" for x in var) + ")")]  # noqa: E731
    *antes, fim = cena_de(E, cria, [])
    veste = [(1500, E('GiveItemCreate("UVDAGG2",Player1,40,0,0)')), (3000, E('ActionOverride(Player1,XEquipItem("UVDAGG2",Myself,SLOT_WEAPON0,EQUIP))'))]
    return [*antes, *veste, *poe(2), (4000, "uvLog('armados')"), *le(0), *poe(3), *(y for k in range(LEITURAS) for y in le(10 + k)), *poe(2), *(y for k in range(LEITURAS) for y in le(20 + k)), (500, "uvLog('fotografa')"), fim]


def leituras(linhas):
    """{leitura: [1 perto, 2 longe, None nao leu]}"""
    out = {}
    for x in linhas:
        if z := re.match(r"le (\d+) ([\d. ]+)$", x):
            v = [int(float(y)) for y in z[2].split()]
            if len(v) == len(CASOS):
                out[int(z[1])] = [y or None for y in v]
    return out


def virou(por, i, de, certo):
    """em quantas leituras (1 por segundo) ficou no certo e nao saiu mais; None = nao ficou"""
    v = [por.get(de + k, [None] * len(CASOS))[i] for k in range(LEITURAS)]
    if v[-1] != certo:
        return None
    k = LEITURAS
    while k and v[k - 1] == certo:
        k -= 1
    return k + 1


def julgar(por):
    """(linhas, saida)"""
    out, bons, lidos = [], [], []
    for i, (que, arma, *_, (a, b)) in enumerate(CASOS):
        ini, vai, vem = por.get(0, [None] * len(CASOS))[i], virou(por, i, 10, b), virou(por, i, 20, a)
        fim = por.get(10 + LEITURAS - 1, [None] * len(CASOS))[i]
        bons.append(ini == a and bool(vai) and bool(vem))
        lidos.append(ini is not None and fim is not None)
        out.append(f"{'SEM MEDIDA' if not lidos[-1] else 'certo     ' if bons[-1] else 'DIFERENTE '} {que} ({arma.lower()}): comeca {PERTO_LONGE[ini]} (certo {PERTO_LONGE[a]}); na troca fica {PERTO_LONGE[fim]} (certo {PERTO_LONGE[b]}), leitura {vai}; na volta, leitura {vem}")
    if not all(lidos) or not all(bons[:CONTROLES]):
        return [*out, "SEM PROVA: falta leitura ou o controle esta errado"], 2
    return [*out, "DISTINGUE a habilidade em uso" if all(bons) else "NAO distingue em todos os casos"], 0 if all(bons) else 1


def pessoas(d, l, bcs):
    arq, cria, molde = {}, [], d.mm.alvo(l, "a")
    for i, (_, arma, *_) in enumerate(CASOS[:JOGADOR]):
        ficha = {**d.FICHA, 0x234: 1, 0x235: 0, 0x236: 0, 0x238: 16, 0x239: 0, 0x23C: 10, 0x271: 1, 0x272: 1, 0x273: 2, 0x275: 1}
        itens = [(d.pt.ARMA1, arma)] + ([(m.ALJAVAS[0], m.FLECHA)] if arma == "BOW01" else [])
        f = bytearray(g.com_pilha(d.pt.bicho(molde, f"uvza{i:02}", [], ficha=ficha, itens=itens), arma, 0 if i < CONTROLES else 40))
        f[0x248:0x250] = f"UVNA{i:02}".encode().ljust(8, b"\0")
        arq |= {f"uvza{i:02}.cre": bytes(f), f"uvna{i:02}.bcs": bcs.replace(b"UVNRXX", f"UVNR{i:02}".encode()).replace(b"UVNPXX", f"UVNP{i:02}".encode())}
        cria.append((f"uvza{i:02}", m.LUGARES[i]))
    return arq, cria


def partida(d, copia, destino, nome, arq, cena, passos, extra=""):
    """poe os arquivos, joga e devolve os que estavam"""
    over, base = copia / "override", destino / "base"
    t.por_base(d, base)
    existe = {z.name.lower(): z for z in over.iterdir()}
    guarda = {existe.get(n, over / n): existe[n].read_bytes() if n in existe else None for n in arq}
    try:
        for n, z in arq.items():
            existe.get(n, over / n).write_bytes(z)
        linhas = d.p.rodar(copia, destino, {nome: cena}, {nome: passos}, base=base, juntos=1, extra=extra)[nome]
    finally:
        for z, b in guarda.items():
            z.write_bytes(b) if b is not None else z.unlink(missing_ok=True)
    (destino / nome / "linhas.txt").write_text("\n".join(linhas), encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    if not a.so_comparar:
        import provar_talentos_dados as d
        a.destino.mkdir(parents=True, exist_ok=True)
        arq, cria = pessoas(d, d.mm.gm.Leitor(a.copia), d.compilar(a.copia, roteiro))
        partida(d, a.copia, a.destino, "olha", arq, fases(d.E, cria), "log:UVREF.fotografa foto:gente log:UVREF.fim")
    arq = a.destino / "olha/linhas.txt"
    linhas, saida = julgar(leituras(arq.read_text(encoding="utf-8").splitlines() if arq.is_file() else []))
    print(*linhas, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
