#!/usr/bin/env python3
"""conferir_ca_texto.py - P340/P138: a Classe de Armadura que o texto do item promete e a que o efeito da (so le; pc-linux, 29/12/2026)

O auditar_itens_texto.py da EET confere peso, dano, acerto, atributo e resistencia; CA, nao. Aqui, item por item alcancavel de vestir ou empunhar:
  DEFLEXAO = o texto diz "Bonus de Deflexao +N" e o efeito 0 so vale contra um tipo de golpe. No Icewind Dale 2 o tipo 1 do efeito 0 e armadura, 2 e deflexao e 3 e escudo; no motor do BG2 sao esmagamento, projetil e os dois.
  NUMERO   = o texto diz "Classe de Armadura: N" sem "contra ..." e o efeito da outro numero
  CALADO   = o efeito muda a CA e o texto nao fala dela
Linha com "contra ..." nao e julgada, so contada.
Uso: python3 conferir_ca_texto.py JOGO [--json ARQ]     saida 0 = tudo igual; 1 = ha diferenca; 2 = falta dado
"""
import argparse
import json
import re
import struct
import sys
from collections import Counter
from pathlib import Path

import itens_vestidos as v
from armas_de_longe import Leitor, alcance, sem_luth

MENOS = "-\u2013\u2212"
DEFLEXAO = re.compile(r"\+\s*(\d+)\s+de bônus de deflexão|bônus de deflexão[^:\n]*:\s*\+?\s*(\d+)", re.I)
CA = re.compile(r"classe de armadura[^:\n]*:\s*([+" + MENOS + r"]?)\s*(\d+)(.*)", re.I)


def julgar(desc, x):
    """(caso, o que o texto promete, o que o efeito da) ou None se confere. x = item lido por itens_vestidos"""
    if "ESTAT" not in desc:
        return "SEM FICHA", None, None
    ficha = desc.split("ESTAT", 1)[1]
    tipos = {k: n for k, n in x["ca_tipo"].items() if n}
    da = {"ca": x["ca"], "base": x["ca_base"], **tipos}
    if d := DEFLEXAO.search(ficha):
        n = int(d[1] or d[2])
        return None if x["ca"] == n else ("DEFLEXAO", f"+{n}", da)
    m = CA.search(ficha)
    if not m:
        return ("CALADO", "", da) if "classe de armadura" not in ficha.lower() and (x["ca"] or tipos or x["ca_base"] != 10) else None
    if "contra" in m[3].lower() and not x["ca"] and x["ca_base"] == 10:
        return "SO CONTRA", m[0], da
    n = int(m[2]) * (-1 if m[1] and m[1] in MENOS else 1)
    if x["ca_base"] != 10:
        certo = n in (x["ca_base"], x["ca_base"] - x["ca"])
    else:
        certo = n == x["ca"]
    return None if certo else ("NUMERO", m[0].strip(), da)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--json", type=Path)
    a = a.parse_args(argv)
    l = Leitor(a.jogo.expanduser())
    sem_luth(set(l.nomes("cre")))
    todos = set().union(*(j["itm"] for j in alcance(l).values()))
    conta, fora = Counter(), []
    for n in sorted(todos):
        d = l.ler(n, "itm")
        x = v.ler_item(l, n, d)
        if not x:
            continue
        r = julgar(l.txt(struct.unpack_from("<i", d, 0x54)[0]) or "", x)
        conta[r[0] if r else "CONFERE"] += 1
        if r and r[0] in ("DEFLEXAO", "NUMERO", "CALADO"):
            fora.append({"caso": r[0], "arq": n, "nome": x["nome"], "lugar": x["lugar"], "texto": r[1], "da": r[2]})
    if not conta["CONFERE"]:
        raise SystemExit("SEM PROVA: nenhum item conferido")
    for x in sorted(fora, key=lambda x: (x["caso"], x["nome"], x["arq"])):
        print(f"{x['caso']:9}{x['arq']:9}{x['lugar'][:17]:18}{x['nome'][:38]:39}texto: {x['texto'][:45]:46}da: {x['da']}")
    print(dict(conta))
    if a.json:
        a.json.write_text(json.dumps(fora, ensure_ascii=False))
    return int(bool(fora))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr)
            sys.exit(2)
        raise
