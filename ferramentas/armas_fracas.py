#!/usr/bin/env python3
"""armas_fracas.py - P309, componente 2930: as armas aprovadas pelo Rafael (01/01/2027, resposta 2) estão à venda no jogo delas (so le)

Comum: uma na prateleira da loja. Uma so no mundo: o roteiro da area a poe e a tira, com a trava do 1970 (UVJnnn: 98 = a equipe a teve).
As duas listas sao lidas do proprio mod (armas_fracas.tph e os tres .baf): nao ha segunda copia para envelhecer. O piso de cada pericia e com balanco_armas.py --piso.
Uso: python3 ferramentas/armas_fracas.py JOGO     saida 0 = tudo no lugar; 1 = falta; 2 = uso
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, ler_sto  # noqa: E402

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"


def comuns(tph):
    """{loja: [itens]} da lista do .tph"""
    bloco = re.search(r"ACTION_FOR_EACH uv_l IN (.*?) BEGIN", tph, re.S).group(1)
    return {v[0]: v[1:] for v in (x.split() for x in re.findall(r"~([^~]+)~", bloco))}


def unicas(baf):
    """[(loja, item, marca)] que o roteiro põe à venda"""
    return [(loja, item, marca) for marca, loja, item in re.findall(r'SetGlobal\("(UVP309_\w+)","GLOBAL",1\)\s+AddStoreItem\("(\w+)","(\w+)",1,1\)', baf)]


def faltas(l, prateleira, roteiros):
    out = []
    for loja, itens in prateleira.items():
        d = l.ler(loja, "sto")
        tem = {i.lower() for i, _, _ in ler_sto(d)[2]} if d else set()
        out += [f"{loja}: falta {i}" for i in itens if i not in tem]
    for area, v in roteiros.items():
        b = (l.ler(area, "bcs") or b"").decode("latin1").lower()
        for loja, item, marca in v:
            if not l.ler(item, "itm"):
                out.append(f"{item}: o arquivo nao existe")
            if marca.lower() not in b or f'"{item}"' not in b or f'"{loja}"' not in b:
                out.append(f"{area}: o roteiro nao vende {item} em {loja}")
    return out


def do_mod():
    return comuns((LIB / "armas_fracas.tph").read_text()), {p.stem.split("_")[-1]: unicas(p.read_text()) for p in sorted(LIB.glob("armas_fracas_*.baf"))}


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if len(a) != 1:
        print(__doc__)
        return 2
    p, r = do_mod()
    ruins = faltas(Leitor(a[0]), p, r)
    print("\n".join(ruins))
    print(f"{sum(map(len, p.values()))} armas comuns em {len(p)} lojas; {sum(map(len, r.values()))} de um exemplar so, por {len(r)} roteiros; faltam {len(ruins)}")
    return int(bool(ruins))


if __name__ == "__main__":
    raise SystemExit(main())
