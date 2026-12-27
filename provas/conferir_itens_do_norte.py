#!/usr/bin/env python3
"""conferir_itens_do_norte.py - P289, a metade que so le: o componente dos itens do Norte fez o que o Rafael aprovou em docs/ITENS-DO-NORTE.md? (univo-core, 27/12/2026)
  - a lista e a APROVADA: o programa da EET, no jogo SEM o componente, da os mesmos itens, lojas e encomendas do documento;
  - cada item a venda ganha a frase dele no FIM da descricao, com o texto original letra por letra antes dela; o resto do item (nome, preco, poderes) igual;
  - encomenda e item fora da lista: descricao igual a de antes, e loja nenhuma da saga passa a vender encomenda.
A venda em si (so depois da volta, so o que nao veio) e em partida: provar_itens_do_norte.py, quando o .tph existir.
Uso: python3 conferir_itens_do_norte.py SEM COM [--so-lista]      SEM = copia sem o componente; COM = com ele. --so-lista confere so o primeiro ponto
Saida 0 = tudo certo; 1 = lista os defeitos
"""
import argparse
import re
import struct
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
sys.path.insert(0, str(EET / "ferramentas"))
import itens_do_norte as norte  # noqa: E402
from lojas_itens import Leitor, ler_sto  # noqa: E402

DOC = EET / "docs/ITENS-DO-NORTE.md"
DESC = 0x54  # descricao do item identificado, no ITM
LINHA = re.compile(r"^\| .*?\(`([a-z0-9_#!-]+)`\) \| [^|]+ \| [^|]+ \| ([^|]+) \|", re.M | re.I)


def aprovado(texto):
    """({item: nome da loja}, {encomendas}) do documento"""
    fora = texto.split("## Fora: feitos por encomenda")[1].split("\n## ")[0]
    casas = dict(re.findall(r"^\| (?:BG1|SoD|BG2|ToB) \| (.+?) \(`(\w+)`\) \|", texto, re.M))
    vende = {i.lower(): casas.get(loja.strip(), loja.strip()) for i, loja in LINHA.findall(texto.split("## Fora: feitos por encomenda")[1])}
    return vende, set(re.findall(r"\(`(\w+)`\)", fora))


def lista(out, doc):
    """defeitos: o programa e o documento aprovado nao dizem o mesmo"""
    vende, fora = doc
    agora = {x["arquivo"]: x["loja"] for x in out if x["loja"]}
    r = [f"{i}: aprovado e fora da lista de agora" for i in sorted(vende.keys() - agora.keys())] + [f"{i}: na lista de agora e nao aprovado" for i in sorted(agora.keys() - vende.keys())]
    r += [f"{i}: aprovado em {vende[i]}, agora em {agora[i]}" for i in sorted(vende.keys() & agora.keys()) if vende[i] != agora[i]]
    e = {x["arquivo"] for x in out if x["encomenda"]}
    return r + [f"{i}: encomenda no documento ou no programa, nao nos dois" for i in sorted(fora ^ e)]


def descricao(l, d):
    return l.txt(struct.unpack_from("<i", d, DESC)[0])


def itens(out, sem, com):
    r = []
    for x in out:
        a, d = sem.ler(x["arquivo"], "itm"), com.ler(x["arquivo"], "itm")
        ta, td = descricao(sem, a), descricao(com, d)
        if a[:DESC] + a[DESC + 4:] != d[:DESC] + d[DESC + 4:]:
            r.append(f"{x['arquivo']}: mudou alem da descricao")
        if not x["loja"]:
            if ta != td:
                r.append(f"{x['arquivo']}: fora da venda e com a descricao mudada")
        elif not td.startswith(ta):
            r.append(f"{x['arquivo']}: o texto original mudou")
        elif td[len(ta):].strip() != x["frase"]:
            r.append(f"{x['arquivo']}: no fim da descricao esta {td[len(ta):].strip()[:90]!r}, esperava a frase de {x['lugar']}")
    return r


def lojas(encomendas, sem, com):
    """encomenda que uma loja passou a vender"""
    r, havia = [], set(sem.nomes("sto"))
    for n in com.nomes("sto"):
        d = com.ler(n, "sto")
        if d[:8] == b"STORV1.0":
            antes = sem.ler(n, "sto") if n in havia else b""
            novos = {i for i, *_ in ler_sto(d)[2]} - ({i for i, *_ in ler_sto(antes)[2]} if antes[:8] == b"STORV1.0" else set())
            r += [f"{n}: vende a encomenda {i}" for i in sorted(novos & encomendas)]
    return r


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sem", type=Path)
    ap.add_argument("com", type=Path, nargs="?")
    ap.add_argument("--so-lista", action="store_true")
    a = ap.parse_args(argv)
    if not a.com and not a.so_lista:
        ap.error("falta a copia COM o componente")
    sem = Leitor(a.sem)
    out, _ = norte.levantar(sem)
    ruim = lista(out, aprovado(DOC.read_text(encoding="utf-8")))
    if not a.so_lista:
        com = Leitor(a.com)
        ruim += itens(out, sem, com) + lojas({x["arquivo"] for x in out if x["encomenda"]}, sem, com)
    print(*ruim[:60] or [f"{sum(bool(x['loja']) for x in out)} itens a venda e {sum(x['encomenda'] for x in out)} encomendas, como o Rafael aprovou"], sep="\n")
    if len(ruim) > 60:
        print(f"... e mais {len(ruim) - 60}")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
