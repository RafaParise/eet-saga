#!/usr/bin/env python3
"""itens_inacabados.py - P109: todo item que o original deixou por terminar esta terminado e se consegue, ou tem o motivo escrito? So le o jogo.

As decisoes moram em docs/itens-inacabados.json: "motivos" (por que fica fora) e "terminados" (o que faltava). O lugar onde se acha cada terminado sai do jogo, nunca do que alguem escreveu.
Problema: item sem fonte e sem motivo; terminado que ninguem entrega, sem nome, sem descricao ou com icone que nao existe. Motivo que nao serve mais a item nenhum so avisa.
Uso: python3 ferramentas/itens_inacabados.py JOGO [--md docs/ITENS-INACABADOS.md]   (~15 s)
Saida 0 = tudo decidido e no lugar; 1 = ha problema.
"""
import argparse
import collections
import fnmatch
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_orfaos as io_  # noqa: E402
import lojas_itens as li  # noqa: E402

DECISOES = Path(__file__).resolve().parent.parent / "docs/itens-inacabados.json"
PRESO = "fica no corpo do bicho ou na mão enquanto a magia dura: o jogo não a deixa cair"
BAM = 1000


def motivo(codigo, motivos):
    return next((m for m, v in motivos.items() if any(fnmatch.fnmatchcase(codigo, p) for p in v)), None)


def lugares(l, onde):
    """nomes de quem entrega: ['loja Fulano', 'Beltrano']"""
    out = []
    for x in onde:
        tipo, n = x.split(":", 1)
        if tipo == "sto":
            nome = l.txt(li.ler_sto(l.ler(n, "sto"))[1])
        elif tipo == "cre":
            nome = l.txt(struct.unpack_from("<i", l.ler(n, "cre"), 8)[0])
        else:
            nome = ""
        out.append(f"{ {'sto': 'loja', 'cre': 'com'}.get(tipo, 'chão ou baú')} {nome or n}")
    return sorted(set(out))


def conferir(orfaos, d, itens, icones):
    """([problema], [aviso]). orfaos = classificar(); itens = {codigo: (nome, descricao, icone)}"""
    ruim, sem = [], {n for c, n, *_ in orfaos}
    for c, n, nome, *_ in orfaos:
        if n not in d["terminados"] and c != "PRESO" and not motivo(n, d["motivos"]):
            ruim.append(f"sem decisao: {n} ({nome})")
    for n in d["terminados"]:
        if motivo(n, d["motivos"]):
            ruim.append(f"terminado e fora ao mesmo tempo: {n}")
        if n not in itens:
            ruim.append(f"nao existe no jogo: {n}")
            continue
        nome, desc, icone = itens[n]
        faltas = [q for q, falta in (("nome", not nome), ("descricao", not desc or "provis" in desc.lower()), (f"desenho {icone}", icone.upper() not in icones), ("quem o entregue", n in sem)) if falta]
        if faltas:
            ruim.append(f"{n} ({nome}): falta {', '.join(faltas)}")
    usados = [p for v in d["motivos"].values() for p in v]
    return ruim, [f"motivo sem item: {p}" for p in usados if not any(fnmatch.fnmatchcase(n, p) for n in sem)]


def lista(v):
    """os nomes; de um grupo enorme (as tintas), os tres primeiros"""
    return ", ".join(v if len(v) <= 60 else [*v[:3], f"e mais {len(v) - 3} iguais"])


def tabela(orfaos, d, itens, onde):
    t = ["# Itens que os jogos originais deixaram por terminar (P109)", "",
         "Gerado por `ferramentas/itens_inacabados.py JOGO --md`; as decisões moram em `docs/itens-inacabados.json`. Não editar à mão.",
         "Nada foi removido: o que fica fora continua no jogo como estava.", "", f"## Terminados: {len(d['terminados'])}", "",
         "| Código | Nome | O que faltava | Ícone | Onde se acha |", "|---|---|---|---|---|"]
    for n, faltava in d["terminados"].items():
        nome, _, icone = itens.get(n, ("?", "", "?"))
        t.append(f"| {n} | {nome} | {faltava} | {icone} | {'; '.join(onde.get(n, [])) or 'criado por outro item'} |")
    grupos = collections.defaultdict(list)
    for c, n, nome, *_ in orfaos:
        if n not in d["terminados"]:
            grupos[motivo(n, d["motivos"]) or (PRESO if c == "PRESO" else "SEM DECISÃO")].append(f"{nome.replace('|', '/')} (`{n}`)")
    t += ["", f"## Ficam fora, com o motivo: {sum(map(len, grupos.values()))}", "", "| Motivo | Itens |", "|---|---|"]
    t += [f"| {m[0].upper() + m[1:]} | {len(v)}: {lista(v)} |" for m, v in sorted(grupos.items(), key=lambda x: -len(x[1]))]
    return "\n".join(t) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    d, l = json.loads(DECISOES.read_text(encoding="utf-8")), li.Leitor(a.jogo)
    orfaos, itens = io_.classificar(l), {}
    for n in d["terminados"]:
        b = l.ler(n, "itm") if n in l.nomes("itm") else b""
        if len(b) >= 0x72:
            geral, ident, _, _ = struct.unpack_from("<iiii", b, 8)
            desc0, desc = struct.unpack_from("<ii", b, 0x50)
            itens[n] = (l.txt(ident) or l.txt(geral), l.txt(desc) or l.txt(desc0), li.res(b[0x3A:0x42]))
    onde = {n: lugares(l, x) for n, x in li.levantar(l)[2].items() if n in d["terminados"]}
    icones = {n.upper() for n, t in l.jogo.recursos if t == BAM} | {x[:-4].upper() for x in l.over if x.endswith(".bam")}
    ruim, avisos = conferir(orfaos, d, itens, icones)
    print(f"{len(orfaos)} itens sem fonte, {len(d['terminados'])} terminados; {len(ruim)} problema(s), {len(avisos)} aviso(s)", *ruim, *avisos, sep="\n")
    if a.md:
        a.md.write_text(tabela(orfaos, d, itens, onde), encoding="utf-8")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
