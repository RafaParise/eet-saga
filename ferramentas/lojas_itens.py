#!/usr/bin/env python3
"""lojas_itens.py - quem vende arma de arremesso, e onde aparece cada item unico (so le, nunca escreve no jogo).

Pedido do Rafael de 22/12/2026: docs/LOJAS-E-ITENS-UNICOS.md.
Unico (palpite objetivo, a revisar a mao): o nome identificado, sem o "+N", difere do nome nao identificado.
Uso: python3 ferramentas/lojas_itens.py PASTA_DO_JOGO [--json ARQUIVO | --conferir]
  --conferir  saida 1 se alguma loja que vende, ou estalagem e taverna que vende arma, nao tem as quatro armas de arremesso comuns
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eet_ptbr import ler_tlk  # noqa: E402
from origem_override import TIPOS, Jogo  # noqa: E402

TIPOS_LOJA = {0: "loja", 1: "taverna", 2: "estalagem", 3: "templo", 5: "recipiente"}
CATEGORIAS = {0x10: "adaga", 0x15: "martelo", 0x19: "machado", 0x1D: "lanca", 0x1E: "alabarda", 0x18: "dardo"}


# equipamento que se veste ou empunha; fora: pocao, pergaminho, municao, joia, livro, chave, recipiente, varinha
EQUIPAMENTO = {0x01, 0x02, 0x03, 0x04, 0x06, 0x07, 0x0A, 0x0C, 0x0F, 0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17, 0x19, 0x1A, 0x1B,
               0x1D, 0x1E, 0x20, 0x29, 0x2F, 0x31, 0x35, 0x39, 0x3C, 0x3D, 0x3E, 0x3F, 0x40, 0x41, 0x42, 0x43, 0x44, 0x45}


def res(b):
    return b.split(b"\0")[0].decode("latin-1").lower()


def ler_sto(d):
    """(tipo, strref do nome, [(item, estoque, infinito)])"""
    tipo, nome = struct.unpack_from("<Ii", d, 8)
    o, n = struct.unpack_from("<II", d, 0x34)
    itens = []
    for i in range(n):
        p = o + 28 * i
        estoque, infinito = struct.unpack_from("<II", d, p + 20)
        itens.append((res(d[p:p + 8]), estoque, bool(infinito)))
    return tipo, nome, itens


def ler_itm(d):
    """categoria, encantamento, nomes, critico (nao pode cair/vender) e se tem ataque de arremesso."""
    geral, ident = struct.unpack_from("<ii", d, 8)
    flags, cat = struct.unpack_from("<IH", d, 0x18)
    o, n = struct.unpack_from("<IH", d, 0x64)
    ataques = [d[o + 0x38 * i] for i in range(n) if o + 0x38 * i < len(d)]
    return {"geral": geral, "ident": ident, "flags": flags, "cat": cat, "enc": struct.unpack_from("<I", d, 0x60)[0],
            "duas_maos": bool(flags & 2), "arremesso": 2 in ataques, "corpo": 1 in ataques}


def base(nome):
    return re.sub(r"\s*\+\d+", "", nome or "").strip().lower()


def unico(geral, ident):
    return bool(ident) and base(ident) != base(geral)


class Leitor:
    def __init__(self, pasta):
        pasta = Path(pasta)
        self.jogo = Jogo(pasta)
        self.over = {p.name.lower(): p for p in (pasta / "override").glob("*")}
        self.tlk = ler_tlk(pasta / "lang" / "pt_BR" / "dialog.tlk")

    def nomes(self, ext):
        n = {n for n, t in self.jogo.recursos if t == TIPOS[ext]}
        return sorted(n | {x[:-4] for x in self.over if x.endswith("." + ext)})

    def ler(self, nome, ext):
        nome = nome.lower()  # a override esta indexada em minusculas: em maiusculas vinha, calado, o arquivo velho do .bif
        p = self.over.get(f"{nome}.{ext}")
        return (p.read_bytes() if p else self.jogo.conteudo(nome, TIPOS[ext])) or b""

    def txt(self, i):
        return self.tlk[i].strip() if 0 <= i < len(self.tlk) else ""


def levantar(l):
    itens, lojas, onde = {}, {}, collections.defaultdict(list)
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d[:4] == b"ITM " and len(d) >= 0x72:
            i = ler_itm(d)
            i["nome"], i["nome_geral"] = l.txt(i["ident"]) or l.txt(i["geral"]), l.txt(i["geral"])
            i["unico"] = i["cat"] in EQUIPAMENTO and unico(i["nome_geral"], l.txt(i["ident"]))
            itens[n] = i
    for n in l.nomes("sto"):
        d = l.ler(n, "sto")
        if d[:8] == b"STORV1.0":
            tipo, nome, v = ler_sto(d)
            lojas[n] = {"tipo": tipo, "nome": l.txt(nome), "itens": v}
            for i, _, _ in v:
                onde[i].append(f"sto:{n}")
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0":
            o, q = struct.unpack_from("<II", d, 0x2BC)
            for k in range(q):
                onde[res(d[o + 20 * k:o + 20 * k + 8])].append(f"cre:{n}")
    for n in l.nomes("are"):
        d = l.ler(n, "are")
        if d[:8] == b"AREAV1.0":
            q, = struct.unpack_from("<H", d, 0x76)
            o, = struct.unpack_from("<I", d, 0x78)
            for k in range(q):
                onde[res(d[o + 20 * k:o + 20 * k + 8])].append(f"are:{n}")
    return itens, lojas, onde


COMUNS = {"dagg05": "adaga", "ax1h04": "machado", "bdhamm03": "martelo", "sper04": "lanca"}


def sem_arremesso(itens, lojas, vende):
    """[(loja, nome, o que falta)]: loja que vende; taverna (1) e estalagem (2) so se ja vendem arma. `vende(loja)` = opcao de comprar ligada."""
    armas = {n for n, i in itens.items() if 0x0F <= i["cat"] <= 0x1E and i["cat"] != 0x1C or i["cat"] in (0x39, 0x45)} - set(COMUNS)
    out = []
    for n, x in sorted(lojas.items()):
        tem = {i.lower() for i, _, _ in x["itens"]}
        if tem and vende(n) and (x["tipo"] == 0 or x["tipo"] in (1, 2) and tem & armas):
            falta = [v for k, v in COMUNS.items() if k not in tem]
            if falta:
                out.append((n, x["nome"], falta))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("--json")
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    leitor = Leitor(a.pasta)
    itens, lojas, onde = levantar(leitor)
    if a.conferir:
        ruins = sem_arremesso(itens, lojas, lambda n: struct.unpack_from("<I", leitor.ler(n, "sto"), 0x10)[0] & 1)
        for n, nome, falta in ruins:
            print(f"{n} ({nome}): falta {', '.join(falta)}")
        print(f"{len(ruins)} loja(s) ou estalagem(ns) sem as quatro armas de arremesso")
        return int(bool(ruins))
    if a.json:
        Path(a.json).write_text(json.dumps({"itens": itens, "lojas": lojas, "onde": onde}, ensure_ascii=False), encoding="utf-8")
    print("lojas por tipo:", dict(collections.Counter(TIPOS_LOJA.get(x["tipo"], x["tipo"]) for x in lojas.values())))
    arrem = {n for n, i in itens.items() if i["arremesso"] and i["cat"] in CATEGORIAS and i["cat"] != 0x18}
    for c in (0x10, 0x19, 0x15, 0x1D):
        g = sorted(n for n in arrem if itens[n]["cat"] == c)
        v = [s for s, x in lojas.items() if x["tipo"] == 0 and any(i in g for i, _, _ in x["itens"])]
        print(f"{CATEGORIAS[c]} de arremesso: {len(g)} itens; vendido em {len(v)} lojas")
        print("   " + "; ".join(f"{n} {itens[n]['nome']}{' [UNICO]' if itens[n]['unico'] else ''}" for n in g))
    print("machado de duas maos:", [f"{n} {i['nome']}" for n, i in itens.items() if i["cat"] == 0x19 and i["duas_maos"]] or "nenhum")
    return 0


if __name__ == "__main__":
    sys.exit(main())
