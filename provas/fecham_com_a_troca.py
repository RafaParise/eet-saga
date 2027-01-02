#!/usr/bin/env python3
"""fecham_com_a_troca.py [PEDIDOS.json] [--lista GRUPO]: dos pedidos abertos da EET que citam a versão final, o que cada um ainda pede depois da troca (pedido da EET, 02/01/2027). SO LE.

Grupos, pelo texto do critério ("pronto"), do mais caro para o mais barato:
  rafael   o critério pede que ele veja, ouça, jogue, escolha ou aprove
  partida  pede jogo aberto: partida, foto, luta, em jogo
  leitura  o resto: programa que lê a versão final e sai 0. São os que fecham só com a troca e a bateria de leituras
É triagem por palavra, não veredito: antes de marcar pronto, ler o pedido. Saída 0 = leu; 2 = arquivo que não existe; 3 = uso errado."""
import json
import re
import sys
from pathlib import Path

PADRAO = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/memoria/PEDIDOS.json"
ABERTOS = {"fazendo", "copia", "aberto", "espera"}
FINAL = re.compile(r"vers[aã]o final|na final\b|final da EET", re.I)
RAFAEL = re.compile(r"\bRafael\b|\b(?:ele|dele)\b[^.;:,]{0,25}\b(?:diz|diga|ouv\w*|jog\w*|v[eê]|viu|aprov\w*|escolh\w*|gost\w*|confirm\w*)\b|\b(?:sim|aprova[cç][aã]o|escolha) dele\b", re.I)
PARTIDA = re.compile(r"\bpartidas?\b|\bfotos?\b|\b(?:em|no) jogo\b|\blutas?\b|\bjogad[oa]s?\b|\bjogar\b|\btelas?\b|\bao vivo\b", re.I)


def grupo(p):
    """None = fechado ou não espera a versão final"""
    if p.get("estado") not in ABERTOS or not FINAL.search(f"{p.get('pronto') or ''} {p.get('nota') or ''}"):
        return None
    c = p.get("pronto") or ""
    return "rafael" if RAFAEL.search(c) else "partida" if PARTIDA.search(c) else "leitura"


def ler(arq):
    d = json.loads(Path(arq).read_text(encoding="utf-8"))
    d = d if isinstance(d, list) else d.get("pedidos") or d.get("itens") or []
    return list(d.values()) if isinstance(d, dict) else d


def main(a):
    so = a[a.index("--lista") + 1:][:1] if "--lista" in a else []
    resto = [x for x in a if x != "--lista" and x not in so]
    if len(resto) > 1 or "--lista" in a and so not in (["rafael"], ["partida"], ["leitura"]):
        print(__doc__)
        return 3
    arq = Path(resto[0]) if resto else PADRAO
    if not arq.is_file():
        print(f"não existe: {arq}")
        return 2
    g = {"leitura": [], "partida": [], "rafael": []}
    for p in ler(arq):
        if k := grupo(p):
            g[k].append(p)
    print(f"{sum(map(len, g.values()))} abertos esperam a versão final")
    for k, ps in g.items():
        print(f"  {k}: {len(ps)}  {' '.join(p['id'] for p in ps)}")
    for p in g[so[0]] if so else []:
        print(f"{p['id']} {p['pedido'][:90]}\n   {(p.get('pronto') or '')[:260]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
