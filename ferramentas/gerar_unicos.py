#!/usr/bin/env python3
"""gerar_unicos.py - componente 830: unico que a equipe ja tem sai das lojas, para os que a tabela a mao do 300 nao cobre (P28, 24/12/2026)

Entra na tabela o unico (unicos_repetidos.py) vendido numa loja da saga e que tambem existe em outro lugar. Ficam fora: os que o 300 ja trata e o
generico com nome bonito (GENERICO: +N sem historia, bracais de defesa, joia simples, arma que se gasta), que pode repetir. So lojas de verdade (recipiente nao).
Os blocos so correm de 20 em 20 segundos de jogo (UVUNICOS): 100 perguntas por ciclo no roteiro do mundo pesariam.
Uso: python3 ferramentas/gerar_unicos.py JOGO [--gerar mods/univo_eet/lib/unicos2.baf] [--gerar-depois mods/univo_eet/lib/bestas_unicas.baf] [--conferir]
  --conferir: saida 1 se algum unico de loja repetido nao esta nem no 300 nem no 830
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gemeas  # noqa: E402
from lojas_itens import Leitor, ler_sto  # noqa: E402
from unicos_repetidos import agrupar, levantar  # noqa: E402

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
# decididos em docs/LOJAS-E-ITENS-UNICOS.md (o jogo escreve "Braçais da Defesa": o filtro com "de" deixava passar ate 27/12), joia sem historia, arma que se gasta e o que o proprio texto diz que e comum ou sao varios
GENERICO = re.compile(r"Cajado de Golpe|Traje do Arquimago|^Anel do Druida$|^(Colar|Anel|Amuleto) de (Ouro|Prata|Pérolas|Jade|Heliotrópio)$|^Elmo$|^(Adagas?|Martelos?|Machados?) de Arremesso (Envenenada|\+\d)$|^Throwing Daggers|"
                      r"^Amuleto de Proteção \+|^Cajado-(maça|lança) \+|^Traje de Magos de Resistência|^Anel de Proteção contra o Mal$|"
                      r"Bra[çc]ais d[ae] Defesa|Cajado Marcial|Anel para Abrir|Amuleto de \d+%|Anel de Proteção \+|Capa de Proteção \+|"
                      r"^(Bastard Sword|Greatsword|Greataxe|Scimitar|Warhammer|Throwing Hammer|Heavy Crossbow|Light Crossbow|Longsword|Short Sword|Dagger|Spear|"
                      r"Halberd|Mace|Morningstar|Flail|Club|Quarterstaff|Longbow|Shortbow|Composite \w+|Ninja-to|Espada Longa Melhorada) ?(\+\d)?$")

DOIS = {"sw1h18", "wa2s1h"}  # Espada de Balduran: dois itens diferentes com o mesmo nome, um deles critico; nao mexer


def repetidos(l):
    """[(nome, [arquivos], {loja: [arquivos que ela vende]})]"""
    vende = collections.defaultdict(lambda: collections.defaultdict(list))
    for s in l.nomes("sto"):
        d = l.ler(s, "sto")
        if d[:8] == b"STORV1.0" and struct.unpack_from("<I", d, 8)[0] != 5:
            for i, _q, _f in ler_sto(d)[2]:
                vende[i][s].append(i)
    out = []
    itens, fontes = levantar(l)
    # a copia do Norte (uvj*) so vende se o original nao veio: a trava dela e a do 1970. uvr* = a linha de arremesso do 2000, a venda sempre
    for x in agrupar({n: i for n, i in itens.items() if n.lower() not in gemeas.DE and not n.lower().startswith("uvr")}, fontes).values():
        if len(x["saga"]) < 2 or not any(f.startswith("loja:") for f in x["saga"]) or GENERICO.search(x["nome"]) or DOIS & set(x["arquivos"]):
            continue
        lojas = collections.defaultdict(list)
        for a in x["arquivos"]:
            for s in vende.get(a, ()):
                lojas[s].append(a)
        if lojas:
            out.append((x["nome"], sorted(a for a, onde in x["arquivos"].items() if onde), dict(lojas)))
    return out


def tratados(texto):
    return {m.lower() for m in re.findall(r'RemoveStoreItem\("[^"]+","([^"]+)"', texto)}


def baf(lista, freio=True):
    """freio=False: para o componente que entra por cima do 830, cujo freio tem de ser o ultimo a correr"""
    t = ["// Gerado por ferramentas/gerar_unicos.py; nao editar a mao. Unico repetido que a equipe ja tem sai das lojas."]
    for nome, arqs, lojas in lista:
        for a in arqs:
            var = "uv_ja_" + re.sub(r"\W", "_", a)
            tira = "\n".join(f'    RemoveStoreItem("{s}","{i}",1)' for s, itens in sorted(lojas.items()) for i in itens)
            t.append(f'\nIF // {nome}\n  !GlobalTimerNotExpired("UVUNICOS","GLOBAL")\n  Global("{var}","GLOBAL",0)\n  PartyHasItem("{a}")\nTHEN\n  RESPONSE #100\n{tira}\n'
                     f'    SetGlobal("{var}","GLOBAL",1)\n    Continue()\nEND')
    if freio:
        t.append('\nIF // o freio, depois de todos\n  !GlobalTimerNotExpired("UVUNICOS","GLOBAL")\nTHEN\n  RESPONSE #100\n    SetGlobalTimer("UVUNICOS","GLOBAL",20)\n    Continue()\nEND')
    return "\n".join(t) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--gerar", type=Path)
    ap.add_argument("--gerar-depois", type=Path, help="so os que faltam no 830: o unico que um componente posterior pos a venda (o 2310)")
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    ja = tratados((LIB / "unicos.baf").read_text(encoding="utf-8"))
    todos = repetidos(Leitor(a.jogo))
    novos = [x for x in todos if not ja & set(x[1])]
    print(f"{len(todos)} unicos repetidos com loja; {len(todos) - len(novos)} no 300; {len(novos)} para o 830")
    if a.gerar:
        a.gerar.write_text(baf(novos), encoding="utf-8")
    def faltam(arquivos):
        com = set().union(*(tratados((LIB / x).read_text(encoding="utf-8")) for x in arquivos if (LIB / x).exists()))
        return [x for x in novos if not com & {i for v in x[2].values() for i in v}]
    if a.gerar_depois:
        a.gerar_depois.write_text(baf(faltam(["unicos2.baf"]), freio=False), encoding="utf-8")
    if a.conferir:
        from armas_fracas import do_mod  # P309, 2930: as comuns sao de tipo, pode haver mais de uma no mundo; as de um exemplar so tem a trava no roteiro da loja
        comuns, unicas = do_mod()
        daqui = {(s, i) for s, v in comuns.items() for i in v} | {(s, i) for v in unicas.values() for s, i, _ in v}
        daqui |= {("60sheemi", "z0club98"), ("ldd_nym", "sw1id51")}  # a prateleira de origem no Icewind Dale: a clava e de tipo; o Dever Solene de la entra na conta do UVJ176
        # so a prateleira do 2930 esta dispensada: o mesmo item em outra loja, sem trava, continua a reprovar
        fora = [x[0] for x in faltam(["unicos2.baf", "bestas_unicas.baf", "vender_o_resto.baf"]) if any((s, i) not in daqui for s, v in x[2].items() for i in v)]
        print("sem trava:", ", ".join(fora) or "nenhum")
        return int(bool(fora))
    return 0


if __name__ == "__main__":
    sys.exit(main())
