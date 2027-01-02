#!/usr/bin/env python3
"""dois_sentidos.py - P19: palavra inglesa de dois sentidos que o tradutor automatico leu no sentido errado (so le).

"cell door" virou "porta do celular"; "plane", aviao; "lone chest", peito solitario. Cruza o ingles (uma foto em que o Icewind Dale 2 ainda estava
em ingles) com o texto de hoje e mostra cada par suspeito. O conserto vai em traducao/correcoes_tlk.json, lido um a um.
Uso: python3 ferramentas/dois_sentidos.py JOGO --ingles FOTO
Saida 1 = sobrou par suspeito; 2 = a foto nao tem ingles que baste.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eet_ptbr import ler_tlk  # noqa: E402

# (ingles, portugues errado para ele). So par que nao tem leitura certa: "chest" e tambem peito, entao so entra com a palavra ao lado
PARES = [(r"cells?", r"celular\w*"), (r"planes?", r"avi(?:ão|ões)"), (r"aboard", r"avião"), (r"carts?|\w*wagons?", r"carros?"), (r"watch commander", r"relógios?"),
         (r"lone chest|your chest open|opened your chest|trap on the chest", r"peitos?"), (r"plate mail|chain mail", r"correio|correspondência"),
         (r"your staff", r"equipe|funcionários?"), (r"the party", r"festa|partido"), (r"war party", r"partido de|festa"), (r"main quarters", r"bairros?"),
         (r"(?:adventuring|collar) company", r"empresas?"), (r"arms and armou?r", r"braços"), (r"strike", r"greves?"), (r"these letters|those letters|the letters we|replacement letters", r"letras"),
         (r"post", r"correio"), (r"in the court of", r"tribunal"), (r"pick a few pockets", r"escolha"), (r"stocked bar", r"barra"), (r"drivers?", r"motoristas?"),
         (r"rangers?", r"guardas?-floresta\w+"), (r"bolts?", r"parafusos?"), (r"bats?", r"tacos?"), (r"spell\w*", r"soletr\w+"), (r"match\w*", r"fósforos?"),
         (r"drow", r"desenh\w+"), (r"crane", r"garças?"), (r"deck", r"baralhos?"), (r"file", r"arquivos?"), (r"fall", r"outono"), (r"lighter", r"isqueiros?")]


def suspeitos(ingles, hoje):
    """[(posicao, ingles, portugues)] de cada par em que as duas palavras aparecem"""
    regras = [(re.compile(rf"\b(?:{a})\b", re.I), re.compile(rf"\b(?:{b})\b", re.I)) for a, b in PARES]
    errada = re.compile("|".join(rf"\b(?:{b})\b" for _, b in PARES), re.I)  # a peneira: quase todo texto para aqui
    out = []
    for i, (a, b) in enumerate(zip(ingles, hoje)):
        if a and a != b and errada.search(b):
            out += [(i, k[0], m[0]) for x, y in regras if (k := x.search(a)) and (m := y.search(b))]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--ingles", type=Path, required=True)
    a = ap.parse_args(argv)
    x, y = (ler_tlk(p / "lang" / "pt_BR" / "dialog.tlk") for p in (a.ingles, a.jogo))
    lidos = sum(bool(re.search(r"\b(?:the|you|and)\b", t)) for t in x)
    ruim = suspeitos(x, y)
    for i, k, m in ruim:
        print(f"{i}: {k} -> {m}: {' '.join(y[i].split())[:160]}")
    print(f"{lidos} textos em ingles na foto; {len(ruim)} par(es) suspeito(s)")
    return 2 if lidos < 1000 else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
