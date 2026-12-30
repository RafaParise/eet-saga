#!/usr/bin/env python3
"""itens_historia.py - P330: os itens que a punga em combate nunca tira, porque a historia ou a propria criatura conta com eles onde estao. So le o jogo.

Entra na lista o item de verdade que o jogo cita pelo nome:
  chave     abre porta ou bau de alguma area
  equipe    roteiro ou conversa pergunta se a equipe o tem, ou o tira dela (PartyHasItem, TakePartyItem...)
  criatura  roteiro ou conversa o procura, move, troca ou apaga pelo nome em alguem (HasItem, DestroyItem, GiveItem...)
Fica fora, menos chave:
  - o que so se gasta (pocao, municao, pergaminho, gema) e so o cerebro de luta cita: classe 'criatura' e tipo em GASTAVEL;
  - o comum, que mais de COMUM criaturas deixam cair (adaga, pocao de cura, armadura de placas): nao e a peca de ninguem, e quem mata uma delas ja o leva.
O que nenhuma ficha carrega continua na lista: roteiro pode por na mao de alguem durante o jogo.
Uso: python3 ferramentas/itens_historia.py JOGO [--montar ARQUIVO] [--ver]     ARQUIVO: um nome por linha, o override/uvhistor.txt do componente 2150
"""
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402
from unicos_repetidos import itens_cre  # noqa: E402

NOME = "uvhistor.txt"
EQUIPE = {"PartyHasItem", "PartyHasItemIdentified", "NumItemsParty", "NumItemsPartyGT", "NumItemsPartyLT", "TakePartyItem", "TakePartyItemAll", "TakePartyItemRange", "TakePartyItemNum",
          "TakeItemListParty", "TakeItemListPartyNum"}
CRIATURA = {"HasItem", "NumItems", "NumItemsGT", "NumItemsLT", "HasItemEquiped", "HasItemEquipedReal", "CheckItemSlot", "DropItem", "GiveItem", "GetItem", "DestroyItem", "PickUpItem",
            "TakeItemReplace", "TransformItem", "SetItemFlags"}
GASTAVEL = {5, 9, 11, 14, 31, 34}  # flecha, pocao, pergaminho, bala, virote, gema
COMUM = 10
PORTA, BAU = (0xA8, 0xA4, "I", 0xC8, 0x78), (0x70, 0x74, "H", 0xC0, 0x78)  # onde, quantos, formato, tamanho, chave


def numeros(ids, nomes):
    """{numero: nome} das funcoes pedidas; o motor chama por numero e duas podem dividir o mesmo"""
    out = {}
    for x in ids.splitlines():
        if (m := re.match(r"\s*(0x[0-9a-fA-F]+|\d+)\s+(\w+)\(", x)) and m[2] in nomes:
            out[int(m[1], 0)] = m[2]
    return out


def citados_bcs(b, gat, aco):
    """{(funcao, texto)} de um roteiro compilado: gatilhos TR ... TR e acoes AC ... AC"""
    out = set()
    for marca, mapa in ((b"TR", gat), (b"AC", aco)):
        for n, resto in re.findall(marca + rb"\n(\d+)(?=[ O])(.*?)" + marca + rb"\n", b, re.S):
            if f := mapa.get(int(n)):
                out |= {(f, x.decode("latin1").lower()) for x in re.findall(rb'"([^"]*)"', resto) if x}
    return out


def citados_dlg(textos):
    out = set()
    for t in textos:
        for f, args in re.findall(r"(\w+)\s*\(([^()]*(?:\([^()]*\)[^()]*)*)\)", t):
            if f in EQUIPE or f in CRIATURA:
                out |= {(f, x.lower()) for x in re.findall(r'"([^"]*)"', args) if x}
    return out


def textos_dlg(d):
    """[texto] das tres tabelas do .dlg: gatilhos de estado, gatilhos de resposta e acoes. A do unicos_repetidos so da as acoes, num texto corrido: aqui ele era lido letra a letra, e nenhuma
    conversa contava (univo-core, 30/12/2026: faltavam 432 itens na lista, como a cabeca de mangual que o Cespenar pede)"""
    if d[:8] != b"DLG V1.0" or len(d) < 0x30:
        return []
    out = []
    for campo in (0x18, 0x20, 0x28):
        o, n = struct.unpack_from("<II", d, campo)
        for i in range(n):
            p, t = struct.unpack_from("<II", d, o + 8 * i)
            out.append(d[p:p + t].decode("latin-1"))
    return out


def chaves(d):
    if d[:8] != b"AREAV1.0":
        return
    for o, n, f, tam, k in (PORTA, BAU):
        ini, q = struct.unpack_from("<I", d, o)[0], struct.unpack_from("<" + f, d, n)[0]
        for i in range(q):
            if r := res(d[ini + i * tam + k:ini + i * tam + k + 8]):
                yield r


def levantar(l):
    """{item: (motivos, tipo, quem deixa cair)}"""
    gat, aco = (numeros(l.ler(f, "ids").decode("latin1"), EQUIPE | CRIATURA) for f in ("trigger", "action"))
    porque = collections.defaultdict(set)
    for n in l.nomes("bcs"):
        for f, x in citados_bcs(l.ler(n, "bcs"), gat, aco):
            porque[x].add("equipe" if f in EQUIPE else "criatura")
    for n in l.nomes("dlg"):
        for f, x in citados_dlg(textos_dlg(l.ler(n, "dlg"))):
            porque[x].add("equipe" if f in EQUIPE else "criatura")
    for n in l.nomes("are"):
        for x in chaves(l.ler(n, "are")):
            porque[x].add("chave")
    leva = collections.defaultdict(set)
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0":
            for i, cai in itens_cre(d)[0]:
                if i and cai:
                    leva[i].add(n)
    out = {}
    for i, m in porque.items():
        d = l.ler(i, "itm") if len(i) <= 8 else b""
        if len(d) < 0x72 or not struct.unpack_from("<I", d, 0x18)[0] & 4:  # o que nao se move o motor ja nao entrega
            continue
        tipo = struct.unpack_from("<H", d, 0x1C)[0]
        if "chave" not in m and (m == {"criatura"} and tipo in GASTAVEL or len(leva.get(i, ())) > COMUM):
            continue
        out[i] = (m, tipo, leva.get(i, set()))
    return out


def main(a):
    if not a or not (Path(a[0]) / "chitin.key").is_file():
        print(__doc__)
        return 2
    l = Leitor(Path(a[0]))
    v = levantar(l)
    print(len(v), "itens de historia:", dict(collections.Counter("+".join(sorted(m)) for m, *_ in v.values())))
    if "--ver" in a:
        for i, (m, t, q) in sorted(v.items()):
            print(i, "+".join(sorted(m)), t, l.txt(struct.unpack_from("<i", l.ler(i, "itm"), 0xC)[0]) or l.txt(struct.unpack_from("<i", l.ler(i, "itm"), 8)[0]), len(q), *sorted(q)[:3], sep="\t")
    if "--montar" in a:
        d = Path(a[a.index("--montar") + 1])
        d.parent.mkdir(parents=True, exist_ok=True)
        d.write_text("".join(i + "\n" for i in sorted(v)), encoding="ascii")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
