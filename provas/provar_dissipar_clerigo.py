#!/usr/bin/env python3
"""provar_dissipar_clerigo.py - P179, numa COPIA: o Dissipar Magia do CLERIGO (SPPR303) tira magia, ou relanca a si mesmo ate derrubar o jogo? (univo-core, 25/12/2026)

A forma de nivel 1 do feitico so chama o proprio SPPR303 pelo efeito 146 com nivel 20 escrito; a de nivel 2 em diante dissipa. Em 25/12 o jogo caiu 3 vezes com ele e 647 de 648 efeitos ficaram.
  real      clerigos de nivel 1, 2, 9 e 20 LANCAM de verdade (ReallyForceSpellRES), cada um no seu alvo, longe dos outros; mais um mago com o SPWI302 (controle)
  aplicado  um clerigo de nivel 40 aplica (ApplySpellRES), que era como a prova dos contrafeiticos fazia
O alvo tem Armadura (SPWI102) lancada por ele mesmo, de nivel 1. Mede: a magia saiu? quantos efeitos do SPPR303 ficaram no alvo?
Uso: python3 provar_dissipar_clerigo.py COPIA DESTINO [--casos real,aplicado] [--so-comparar]      ~1 min por caso
Saida 0 = tirou em todos os casos; 1 = nao tirou, ou o jogo caiu; 2 = falta prova.
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_contrafeiticos as c

pr, r, p, v, mm, E = c.pr, c.r, c.p, c.v, c.mm, c.E
CLERIGO, MAGO = 3, 1
CASOS = {"real": [(1, CLERIGO, "SPPR303"), (2, CLERIGO, "SPPR303"), (9, CLERIGO, "SPPR303"), (20, CLERIGO, "SPPR303"), (20, MAGO, "SPWI302")],
         "aplicado": [(40, CLERIGO, "SPPR303"), (40, MAGO, "SPWI302")]}


def quem(molde, nome, nivel, classe):
    b = bytearray(pr.bicho(molde, nome))
    struct.pack_into("<HH", b, 0x24, 900, 900)
    b[0x234:0x237], b[0x273] = bytes([nivel, 1, 1]), classe
    return bytes(b)


def fases(caso):
    lista = CASOS[caso]
    lugar = lambda i: (700 + 500 * (i % 3), 420 + 420 * (i // 3))  # noqa: E731
    cria = [E(f'ActionOverride(Player1,CreateCreature("uvd{l}{i}",[{lugar(i)[0] + dx}.{lugar(i)[1]}],0))') for i in range(len(lista)) for l, dx in (("q", 0), ("a", 70))]
    acao = "ReallyForceSpellRES" if caso == "real" else "ApplySpellRES"
    return [(800, "uvLog('comeca')"), (400, " ".join(cria)), (2500, "uvLog('criados')"),
            (400, " ".join(E(f'ActionOverride("uvda{i}",ApplySpellRES("{c.ALVO}",Myself))') for i in range(len(lista)))), (2000, "uvLog('postos')"), (3000, E("SaveGame(1)")),
            (400, " ".join(E(f'ActionOverride("uvdq{i}",{acao}("{f}","uvda{i}"))') for i, (_, _, f) in enumerate(lista))),
            (6000, "uvLog('lancado')"), (3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def julgar(caso, pasta):
    ss = c.saves(pasta)
    for i, (nivel, classe, f) in enumerate(CASOS[caso]):
        diz = f"{caso}: {'clerigo' if classe == CLERIGO else 'mago'} de nivel {nivel} com {f}"
        if len(ss) != 2 or f"uvda{i}" not in ss[0][1]:
            yield None, f"{diz}: {len(ss)} saves de 2"
            continue
        a, b = (z[1].get(f"uvda{i}") for z in ss)
        if not any(e[10] == c.ALVO for e in c.efeitos(a)):
            yield None, f"{diz}: o alvo nao tinha a magia antes"
            continue
        ficou = b and any(e[10] == c.ALVO for e in c.efeitos(b))
        yield not ficou, f"{diz}: a magia {'FICOU' if ficou else 'saiu'}; {sum(e[10] == f for e in c.efeitos(b)) if b else 0} efeitos do feitico no alvo"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="real,aplicado")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if set(o.casos.split(",")) - set(CASOS):
        ap.error(f"caso que nao existe: {o.casos}. Existem: {','.join(CASOS)}")
    casos, caiu = o.casos.split(","), False
    if not o.so_comparar:
        molde = mm.alvo(mm.gm.Leitor(o.copia), "a")
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        for caso in casos:
            arq = {f"uvdq{i}.cre": quem(molde, f"uvdq{i}", n, k) for i, (n, k, _) in enumerate(CASOS[caso])}
            arq |= {f"uvda{i}.cre": quem(molde, f"uvda{i}", 1, 2) for i in range(len(CASOS[caso]))}
            try:
                for n, b in arq.items():
                    (o.copia / "override" / n).write_bytes(b)
                passos = "log:UVREF.postos log:UVREF.lancado foto:depois log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"
                for y in p.rodar(o.copia, o.destino, {caso: fases(caso)}, {caso: passos}, base=base, juntos=1)[caso]:
                    if y.startswith(("ERRO", "nao")):
                        caiu |= "o jogo morreu" in y
                        print(f"{caso}: {'QUEDA DO JOGO: ' if 'o jogo morreu' in y else ''}{y}", flush=True)
            finally:
                for n in arq:
                    (o.copia / "override" / n).unlink(missing_ok=True)
    js = [z for caso in casos for z in julgar(caso, o.destino / caso)]
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO'} {z}" for ok, z in js), sep="\n")
    return 1 if caiu or any(ok is False for ok, _ in js) else 2 if any(ok is None for ok, _ in js) else 0


if __name__ == "__main__":
    sys.exit(main())
