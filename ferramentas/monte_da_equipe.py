#!/usr/bin/env python3
"""monte_da_equipe.py - P381: o que aparece no chao do Black Pits 1 quando a equipe e a dele (so le, nunca escreve no jogo).

O monte sai dos dados, nao de uma lista a mao: todos os itens dos seis (docs/objetos/itens.json) mais a municao que as armas deles pedem, em pilha cheia.
Confere: toda pericia de arma das 6 fichas tem a sua arma, e e de uma pessoa que a usa; toda arma de tiro tem a pilha cheia da municao dela; quem tem pericia de martelo tem os de arremesso (a biografia da Bodil os cita);
cada um dos seis tem capacete, botas e bracais; 0 armadura; 0 item fora da lista.
Uso: python3 ferramentas/monte_da_equipe.py JOGO [--json docs/objetos/monte.json] [--instalado]
  --instalado  le o monte dos seis (UVSEISMO, componente 2660) da area oh9310 da copia ja montada e compara com esta conta, pelo nome e pela carga
Saida 0 = certo; 1 = o que falta
"""
import argparse
import collections
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import objetos_das_biografias as o  # noqa: E402

ARMADURA, CAPACETE, BOTAS, BRACAIS, ARREMESSO = 2, 7, 4, 6, "bdhamm03"
MUNICAO = {15: "arow01", 18: "bull01"}  # categoria da arma de tiro -> municao comum
MARTELO, ARMAS = 97, range(89, 116)
ESTILOS = {111, 112, 113, 114}
MOTIVO_COMUM = "municao comum: a obra-prima da flecha nao soma com a do arco (SRD 3.5, https://www.d20srd.org/srd/equipment/weapons.htm)"


def categoria(d):
    return struct.unpack_from("<H", d, 0x1C)[0]


def pilha(d):
    return struct.unpack_from("<H", d, 0x38)[0]


def montar(jogo, itens, gente):
    """[(item, carga, dono)]: os itens dos seis e uma pilha cheia por arma de tiro; martelos de arremesso para quem tem a pericia"""
    monte = [(k, 0, x["dono"]) for k, x in itens.items()]
    for x in itens.values():
        if m := MUNICAO.get(categoria(jogo.ler(x["base"], "itm"))):
            monte.append((m, pilha(jogo.ler(m, "itm")), x["dono"]))
    return monte + [(ARREMESSO, pilha(jogo.ler(ARREMESSO, "itm")), n) for n, p in gente.items() if MARTELO in p[3]]


def faltas(jogo, itens, gente, monte):
    ler = lambda k: jogo.ler(itens[k]["base"] if k in itens else k, "itm")  # noqa: E731
    dele = collections.defaultdict(list)
    for k, carga, dono in monte:
        d = ler(k)
        if not d or k not in itens and k not in {ARREMESSO, *MUNICAO.values()}:
            yield f"{k}: fora da lista"
            continue
        if k in itens and itens[k]["dono"] != dono:
            yield f"{k}: nao e de {o.QUEM[dono]}"
        if categoria(d) == ARMADURA:
            yield f"{k}: armadura"
        if pilha(d) > 1 and carga != pilha(d):
            yield f"{k}: pilha de {carga}, cheia sao {pilha(d)}"
        if q := o.barrado(d, gente[dono]):
            yield f"{k}: {o.QUEM[dono]} nao pode usar ({q})"
        dele[dono].append((k, d))
    yield from (f"{k}: falta no monte" for k in itens if k not in {m[0] for m in monte})
    yield from (f"{k}: repetido" for k, n in collections.Counter(m[0] for m in monte).items() if k in itens and n > 1)
    for n, pessoa in gente.items():
        tem = {d[0x31] for k, d in dele[n] if k in itens and struct.unpack_from("<H", d, 0x68)[0]}
        yield from (f"{o.QUEM[n]}: sem arma propria para a pericia {p}" for p in pessoa[3] if p in ARMAS and p not in ESTILOS and p not in tem)
        cats, nomes = collections.Counter(categoria(d) for _, d in dele[n]), collections.Counter(k for k, _ in dele[n])
        yield from (f"{o.QUEM[n]}: sem {nome}" for c, nome in ((CAPACETE, "capacete"), (BOTAS, "botas"), (BRACAIS, "bracais")) if not cats[c])
        yield from (f"{o.QUEM[n]}: {nomes[m]} pilha(s) de {m} para {cats[c]} arma(s)" for c, m in MUNICAO.items() if nomes[m] != cats[c])
        if MARTELO in pessoa[3] and not nomes[ARREMESSO]:
            yield f"{o.QUEM[n]}: sem os martelos de arremesso"


def do_jogo(jogo, itens, monte):
    """o que a area montada tem de diferente desta conta"""
    from conferir_arsenal import monte as ler_monte
    nome = lambda k: itens[k]["nome"] if k in itens else jogo.txt(struct.unpack_from("<i", jogo.ler(k, "itm"), 12)[0])  # noqa: E731
    certo = collections.Counter((nome(k), carga) for k, carga, _ in monte)
    tem = collections.Counter((nome(k), carga) for k, carga in ler_monte(jogo.ler("oh9310", "are"), "UVSEISMO") or [])
    yield from (f"falta no chao: {n} x{c}, carga {g}" for (n, g), c in sorted((certo - tem).items()))
    yield from (f"a mais no chao: {n} x{c}, carga {g}" for (n, g), c in sorted((tem - certo).items()))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--instalado", action="store_true")
    a = ap.parse_args(argv)
    from lojas_itens import Leitor
    jogo, itens = Leitor(a.jogo), o.ler()[4]
    gente = o.da_pasta(jogo, a.jogo)
    if set(gente) != set(o.QUEM):
        print("faltam fichas:", *(set(o.QUEM) - set(gente)))
        return 1
    gente = {n: gente[n] for n in o.QUEM}
    monte = montar(jogo, itens, gente)
    r = list(faltas(jogo, itens, gente, monte)) + (list(do_jogo(jogo, itens, monte)) if a.instalado else [])
    if a.json:
        a.json.write_text(json.dumps({"motivo_da_municao": MOTIVO_COMUM, "monte": monte}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for n, q in o.QUEM.items():
        print(f"{q}: " + "; ".join((itens[k]["nome"] if k in itens else k) + (f" x{c}" if c else "") for k, c, dono in monte if dono == n))
    print(*r, f"{len(monte)} itens no chao; {len(r)} falta(s)", sep="\n")
    return int(bool(r))


if __name__ == "__main__":
    sys.exit(main())
