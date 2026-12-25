#!/usr/bin/env python3
"""provar_porta.py - P155, numa COPIA: a Porta Dimensional contra porta trancada, lancada pela acao comum (a forcada pularia a conferencia de visao).

Na AR1202, com os lugares achados pelo porta_dimensional.py: atraves de uma GRADE de chave o lancador passa (o motor deixa, porque se ve do outro lado);
atraves de uma porta MACICA de chave ele fica do lado de ca.
Uso: python3 ferramentas/provar_porta.py COPIA DESTINO --base SAVE --equipe SAVE [--so-comparar]     (~1 min)
Saida 0 = grade passa e macica segura; 1 = diferente; 2 = a partida nao acabou.
"""
import argparse
import os
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import porta_dimensional as pd  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_ocultos as po  # noqa: E402
import provar_volta as v  # noqa: E402
from posicoes_livres import LX, LY, ler_busca  # noqa: E402

AREA, E = "ar1202", pn.E


def cenas(copia):
    """(mapa de lugares, {"grade"|"macica": (porta, de, para)}) em pontos do jogo"""
    l = pd.Leitor(copia)
    d = l.ler(AREA, "are")
    portas = pd.ler_portas(d)
    anda, ve = pd.grades(ler_busca(l.ler(f"{pd.res(d[8:16])}sr", "bmp")), portas)
    de, tam = pd.lugares(anda)
    out = {}
    for q in portas:
        if not q["presa"]:
            continue
        perto = {(x + i, y + j) for x, y in q["fechada"] for i in range(-7, 8) for j in range(-7, 8) if 0 <= y + j < len(de) and 0 <= x + i < len(de[0]) and de[y + j][x + i]}
        cx, cy = (sum(c[i] for c in q["fechada"]) / max(1, len(q["fechada"])) for i in (0, 1))
        folga = [c for c in perto if tam[de[c[1]][c[0]]] >= 200 and all(0 <= c[1] + j < len(de) and 0 <= c[0] + i < len(de[0]) and de[c[1] + j][c[0] + i] for i in (-1, 0, 1) for j in (-1, 0, 1))]
        folga.sort(key=lambda c: (c[0] - cx) ** 2 + (c[1] - cy) ** 2)
        pares = [(a, b) for a in folga for b in folga if de[a[1]][a[0]] != de[b[1]][b[0]] and tam[de[a[1]][a[0]]] >= tam[de[b[1]][b[0]]]]
        tipo = "grade" if q["marca"] & pd.GRADE else "macica"
        ks = {(de[a[1]][a[0]], de[b[1]][b[0]]) for a, b in pares}
        ve_se = {(k0, k) for k0 in {x for x, _ in ks} for k in pd.atalhos(de, tam, ve, {k0})}
        for a, b in pares:
            par = de[a[1]][a[0]], de[b[1]][b[0]]
            if tipo not in out and (pd.enxerga(ve, a, b) if tipo == "grade" else par not in ve_se):
                out[tipo] = (q["nome"], *((x * LX + 8, y * LY + 6) for x, y in (a, b)))
    return de, out


def vazia(d):
    """a mesma area sem criaturas e sem script: na 1a rodada os golens dali interrompiam a magia e a prova nao dizia nada"""
    b = bytearray(d)
    struct.pack_into("<H", b, 0x58, 0)
    b[0x94:0x9C] = bytes(8)
    return bytes(b)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    de, quais = cenas(a.copia)
    print(quais)
    if set(quais) != {"grade", "macica"}:
        print("ERRO: a area nao tem os dois tipos de porta")
        return 1
    if not a.so_comparar:
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        pasta = a.destino / "base"
        shutil.rmtree(pasta, ignore_errors=True)
        shutil.copytree(a.base, pasta)
        gam = v.gam_de(pasta)
        gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, pn.ficha(molde, 14, (20, 20))), (reg, pn.ficha(molde, 2, (20, 0)))])))
        fases, passos = [(800, "uvLog('comeca')"), (7000, f"game:SelectAll() C:MoveToArea('{AREA.upper()}')")], ""
        for t, (_, x, y) in quais.items():
            fases += [(2500, E(f'ActionOverride("{pn.LANCA}",JumpToPoint([{x[0]}.{x[1]}]))')), (2500, E("SaveGame(1)")),
                      (9000, E(f'ActionOverride("{pn.LANCA}",SpellPointNoDecRES("SPWI402",[{y[0]}.{y[1]}]))')), (900, f"game:SelectAll() uvLog('foto {t}.')"), (2500, E("SaveGame(1)"))]
            passos += f"log:UVREF.foto.{t}[.] foto:{t} "
        fases += [(1500, "uvLog('salvo.')"), (500, "uvLog('fim')")]
        posto = next((x for x in (a.copia / "override").iterdir() if x.name.lower() == f"{AREA}.are"), a.copia / f"override/{AREA}.are")
        tinha = posto.read_bytes() if posto.exists() else None
        data = posto.stat() if tinha is not None else None
        try:
            posto.write_bytes(vazia(pd.Leitor(a.copia).ler(AREA, "are")))
            for n, x in p.rodar(a.copia, a.destino, {"porta": fases}, {"porta": passos + "log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}, base=pasta).items():
                print(*(f"{n}: {y}" for y in x if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            posto.unlink() if tinha is None else posto.write_bytes(tinha)
            if data:  # a data tambem volta: a impressao digital do provar_final.sh a conta, e a prova seguinte deixava de valer (25/12)
                os.utime(posto, ns=(data.st_atime_ns, data.st_mtime_ns))
    onde = [x[pn.LANCA] for _, x in sorted(po.lugares(a.destino / "porta").items())]
    if len(onde) != 4:
        print(f"SEM PROVA: {len(onde)} saves de 4")
        return 2
    k, ruim = lambda c: pd.lugar_de(de, (c[0] // LX, c[1] // LY)), 0  # noqa: E731
    for i, (t, (nome, x, y)) in enumerate(quais.items()):
        antes, depois = onde[2 * i:2 * i + 2]
        passou = k(depois) == k(y)
        ok = k(antes) == k(x) and passou == (t == "grade")
        ruim += not ok
        print(f"{'ok' if ok else 'ERRO':5} {t} {nome}: de {antes} para {depois}, pedido {y}: {'passou' if passou else 'ficou do lado de ca'}")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
