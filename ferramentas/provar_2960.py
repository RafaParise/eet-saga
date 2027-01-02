#!/usr/bin/env python3
"""provar_2960.py - instala o componente 2960 (anotacao_esquecida.tph e copias_da_conversa.tph) sobre TODAS as conversas de um JOGO, numa pasta a parte, e diz o que mudou (P82, 02/01/2027).

O JOGO so e lido, sem WeiDU nele. Uns 100 MB em DESTINO, que e apagado e refeito, e cerca de 1 min. Nao prova nada em partida.
Uso: python3 provar_2960.py JOGO DESTINO [--lista]     DESTINO = pasta que nao existe, ou uma que este programa criou; --lista mostra cada resposta mudada
Saida 0 = instalou, a segunda vez da no mesmo, nada fora da lista mudou e nenhuma copia de companheiro ficou velha; 1 = algum nao.
"""
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import copias_da_conversa as cc  # noqa: E402
import jogo_virtual as jv  # noqa: E402
import respostas_gemeas as g  # noqa: E402
import test_anotacao_esquecida as ta  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
ESPECIAIS = {("dnym", 6), ("dnym", 23), ("63newzam", 10), ("63newzam", 11), ("63newzam", 37), ("bdsafana", 127), ("dkutowng", 40), ("dflozem", 2), ("cddaen", 9), ("63roga", 39)}


def liso(f):
    junto = lambda s: re.sub(r"\s", "", s)  # noqa: E731
    return f[0], junto(f[1]), [(r["texto"], r["fim"], r["dlg"], r["fala"], junto(r["cond"]), junto(r["acao"])) for r in f[2]]


def main(arg):
    jogo, t = Path(arg[0]), Path(arg[1])
    if t.exists():
        if not (t / "x2960.tph").exists():
            sys.exit(f"{t} existe e nao e deste programa: nao mexo")
        shutil.rmtree(t)
    t.mkdir(parents=True)
    l = Leitor(jogo)
    arq = {f"{n.lower()}.{x}": l.ler(n, x) for x in ("dlg", "ids") for n in l.nomes(x)}
    arq["bgee.lua"] = next(p for p in (jogo / "override").iterdir() if p.name.lower() == "bgee.lua").read_bytes()
    (t / "x2960.tph").write_text(f"INCLUDE ~{LIB}/anotacao_esquecida.tph~\nINCLUDE ~{LIB}/copias_da_conversa.tph~\n")
    jv.pasta_minima(t, arq, t / "x2960.tph")
    fotos = jv.instala(t)
    if isinstance(fotos, str):
        print(fotos)
        return 1
    um, dois = fotos
    antes, depois = ({k[:-4]: v for k in arq if k.endswith(".dlg") and (v := g.conversa(x.get(k, arq[k])))} for x in (arq, um))
    pode = {(d, e) for d, e, *_ in ta.LISTA} | ESPECIAIS | {(q, k) for d, e in cc.donos() for q, k in cc.cadeia(depois, d, e)}
    pode |= {("dplanar", e) for e, f in enumerate(antes.get("dplanar", [])) if any("lxbowbm" in r["acao"].lower() for r in f[2])}
    mexidas = [(d, e) for d, c in antes.items() for e, f in enumerate(c) if liso(f) != liso(depois[d][e])]
    fora = [x for x in mexidas if x not in pode] + [(d, "numero de falas") for d, c in antes.items() if len(c) != len(depois[d])]
    velhas = cc.velhas(depois, cc.donos())
    if "--lista" in arg:
        for d, e in mexidas:
            a, b = antes[d][e][2], depois[d][e][2]
            for k, r in enumerate(b):
                if k >= len(a) or a[k] != r:
                    print(f"{d} {e}.{k}", "NOVA" if k >= len(a) else "", *(f"| {c}: {' '.join(str(r[c]).split())}" for c in ("cond", "acao", "fala") if k >= len(a) or a[k][c] != r[c]))
    print(f"{len(mexidas)} falas mudadas em {len({d for d, _ in mexidas})} conversas; segunda vez {'igual' if um == dois else 'DIFERENTE'}; fora da lista: {fora or 0}; copias velhas: {len(velhas)}")
    return int(not mexidas or um != dois or bool(fora) or bool(velhas))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
