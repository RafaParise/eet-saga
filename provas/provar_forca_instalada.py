#!/usr/bin/env python3
"""provar_forca_instalada.py - P342 e P340 (EET): o componente 2280 em partida, com os itens da propria copia (nada de item de prova). Numa COPIA _prova-*. (univo-core, 29/12/2026)

Doze herois batem 30 s num alvo que nao morre. De cada golpe o registro do motor diz quanto veio da Forca (Strength) e quanto do bonus de longe (Missile).
De longe a Forca nao entra no dano, e o bonus para no limite: dardo 3; adaga, funda e arco 4. Na mao a adaga segue com a Forca toda e SEM o bonus de longe.
As fundas com bonus proprio (encanto, tiro sem municao) mostram as outras parcelas, para ver que nada se perdeu.
Uso: ~/.cache/eet-vaga.sh python3 provar_forca_instalada.py COPIA DESTINO [--so-comparar]      ~1 min e meio
Saida 0 = tudo certo; 1 = diferente (e o que se espera numa copia sem o 2280); 2 = falta golpe
"""
import argparse
import struct
import sys
from pathlib import Path

import medir_arma_vigiada as w
import medir_ataques_arco as m
import provar_poderes_lancados as t
from provar_chamados import fases as cena_de

LONGE, MAO = 0, 1
# (o que e, arma, habilidade, Forca, municao, Missile certo, Strength certo)
CASOS = (("adaga de arremesso +2, longe", "UVDAGG2", LONGE, 25, "", 4, 0), ("adaga de arremesso +2, na mao", "UVDAGG2", MAO, 25, "", 0, 14), ("adaga de arremesso +2, longe", "UVDAGG2", LONGE, 18, "", 2, 0),
         ("adaga de arremesso +2, na mao", "UVDAGG2", MAO, 18, "", 0, 2), ("adaga de arremesso +2, longe", "UVDAGG2", LONGE, 10, "", 0, 0), ("adaga bumerangue, longe", "DAGG11", LONGE, 19, "", 4, 0),
         ("adaga bumerangue, na mao", "DAGG11", MAO, 19, "", 0, 7), ("dardo", "DART01", LONGE, 25, "", 3, 0), ("funda +1", "SLNG02", LONGE, 25, w.BALA, 4, 0), ("funda +3 da Perdicao do Dragao", "SLNG05", LONGE, 18, w.BALA, 2, 0),
         ("Funda do Caminho, que atira sem municao", "SLNG07", LONGE, 19, "", 4, 0), ("arco", "BOW01", LONGE, 19, m.FLECHA, 4, 0))
PONTOS = (96, w.P_FUNDA, w.P_DARDO, m.P_ARCO)
PASSOS = "log:UVREF.atiram foto:luta log:UVREF.lutou log:UVREF.fim"
MINIMO = 4


def pessoas(d, l):
    arq, cria, molde = {}, [], d.mm.alvo(l, "a")
    for i, (_, arma, _, forca, tiro, *_) in enumerate(CASOS):
        x, y = m.LUGARES[i]
        ficha = {**d.FICHA, 0x234: 1, 0x235: 0, 0x236: 0, 0x238: forca, 0x239: 0, 0x23C: 10, 0x271: 1, 0x272: 1, 0x273: 2, 0x275: 1}
        itens = [(d.pt.ARMA1, arma)] + [(z, tiro) for z in m.ALJAVAS if tiro]
        f = d.pt.bicho(molde, f"uvza{i:02}", [(54, 40, 0), *((233, 1, p) for p in PONTOS)], ficha=ficha, itens=itens)
        if tiro or arma in ("UVDAGG2", "DART01"):
            f = w.com_pilha(f, tiro or arma, m.PILHA)
        f = bytearray(f)
        struct.pack_into("<II", f, 8, *[w.NOMES[i]] * 2)
        arq |= {f"uvza{i:02}.cre": bytes(f), f"uvzc{i:02}.cre": d.pt.bicho(molde, f"uvzc{i:02}", d.pt.IMORTAL)}
        cria += [(f"uvza{i:02}", (x, y)), (f"uvzc{i:02}", (x, y + 45))]
    return arq, cria


def fases(E, cria):
    *antes, fim = cena_de(E, cria, [])
    todos = lambda f: (100, " ".join(E(f'ActionOverride("uvza{i:02}",{f(i, c)})') for i, c in enumerate(CASOS)))  # noqa: E731
    return [*antes, todos(lambda i, c: f"SelectWeaponAbility(SLOT_WEAPON0,{c[2]})"), (5000, "uvLog('armados')"), todos(lambda i, c: f'Attack("uvzc{i:02}")'), (4000, "uvLog('atiram')"), (30000, "uvLog('lutou')"), fim]


def relata(vistos):
    """(linhas, falta, erro); vistos = [golpes de cada caso], cada golpe {parcela: valor}"""
    out, falta, erro = [], 0, 0
    for (que, arma, hab, forca, _, longe, mao), g in zip(CASOS, vistos):
        sem = len(g) < MINIMO
        parte = lambda k: sorted({x.get(k) or 0 for x in g})  # noqa: E731, B023
        bom = parte("Missile") == [longe] and parte("Strength") == [mao]
        falta, erro = falta + sem, erro + (not sem and not bom)
        outras = {k: v for k in sorted({k for x in g for k in x} - {"Roll", "Missile", "Strength"}) if (v := parte(k)) != [0]}
        out.append(f"{'SEM MEDIDA' if sem else 'certo     ' if bom else 'DIFERENTE '} {que} ({arma.lower()}), Forca {forca}: {len(g)} golpes, de longe {parte('Missile')} (certo {longe}), Forca {parte('Strength')} (certo {mao}), dado {parte('Roll')}, outras {outras}")
    return out, falta, erro


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import medir_regras_combate as mc
    import provar_talentos_dados as d
    over = a.copia / "override"
    if not a.so_comparar:
        a.destino.mkdir(parents=True, exist_ok=True)
        arq, cria = pessoas(d, d.mm.gm.Leitor(a.copia))
        base = a.destino / "base"
        t.por_base(d, base)
        existe = {z.name.lower(): z for z in over.iterdir()}
        guarda = {existe.get(n, over / n): existe[n].read_bytes() if n in existe else None for n in arq}
        try:
            for n, z in arq.items():
                existe.get(n, over / n).write_bytes(z)
            d.p.rodar(a.copia, a.destino, {"forca": fases(d.E, cria)}, {"forca": PASSOS}, base=base, juntos=1, extra=mc.OUVE)
        finally:
            for z, b in guarda.items():
                z.write_bytes(b) if b is not None else z.unlink(missing_ok=True)
        d.r.shutil.rmtree(base, ignore_errors=True)
    nomes = [w.nome_na_tela(a.copia, z) for z in w.NOMES]
    g = w.golpes((a.destino / "forca" / "jogo.log").read_text(encoding="utf-8", errors="replace"), set(nomes))
    linhas, falta, erro = relata([g.get(n, []) for n in nomes])
    print(*linhas, sep="\n")
    return 2 if falta else 1 if erro else 0


if __name__ == "__main__":
    sys.exit(main())
