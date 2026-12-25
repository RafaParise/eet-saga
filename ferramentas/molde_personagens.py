#!/usr/bin/env python3
"""molde_personagens.py - o que cada recrutavel do BG1 veste, empunha e sabe usar (so le, nunca escreve no jogo).

Le os .cre do override do jogo (ou do .bif, se nao houver no override) e mostra, por versao de nivel: itens por
posicao, encantamento das armas, proficiencias (efeito 233) e se o arquivo difere do original do .bif.
Pedido do Rafael de 22/12/2026: docs/PERSONAGENS-NA-ESTALAGEM.md.

Uso:
  python3 ferramentas/molde_personagens.py PASTA_DO_JOGO [--so NOME ...] [--json ARQUIVO] [--resumo]
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eet_ptbr import ler_tlk  # noqa: E402
from origem_override import TIPOS, Jogo  # noqa: E402

# prefixo do arquivo -> nome; o numero no fim do arquivo e a versao por nivel, o D e a versao "morto"/de dialogo.
RECRUTAVEIS = {
    "ajanti": "Ajantis", "alora": "Alora", "baeloth": "Baeloth", "branwe": "Branwen", "coran": "Coran",
    "corwin": "Corwin", "dorn": "Dorn", "dynahe": "Dynaheir", "edwin": "Edwin", "eldoth": "Eldoth",
    "faldor": "Faldorn", "garric": "Garrick", "glint": "Glint", "imoen": "Imoen", "jaheir": "Jaheira",
    "kagain": "Kagain", "khalid": "Khalid", "kivan": "Kivan", "minsc": "Minsc", "bdmkhi": "M'Khiin",
    "montar": "Montaron", "neera": "Neera", "quayle": "Quayle", "rasaad": "Rasaad", "safana": "Safana",
    "sharte": "Shar-Teel", "skie": "Skie", "tiax": "Tiax", "viconi": "Viconia", "voghil": "Voghiln",
    "xan": "Xan", "xzar": "Xzar", "yeslic": "Yeslick",
}
POSICOES = ["elmo", "armadura", "escudo", "luvas", "anel1", "anel2", "amuleto", "cinto", "botas",
            "arma1", "arma2", "arma3", "arma4", "aljava1", "aljava2", "aljava3", "aljava4", "manto",
            "rapido1", "rapido2", "rapido3"] + [f"mochila{i}" for i in range(1, 17)]
PROFICIENCIAS = {
    89: "espada bastarda", 90: "espada longa", 91: "espada curta", 92: "machado", 93: "espada de duas mãos",
    94: "katana", 95: "cimitarra/wakizashi", 96: "adaga", 97: "martelo de guerra", 98: "lança", 99: "alabarda",
    100: "mangual/maça-estrela", 101: "maça", 102: "bordão", 103: "besta", 104: "arco longo", 105: "arco curto",
    106: "dardo", 107: "funda", 111: "estilo duas mãos", 112: "estilo arma e escudo", 113: "estilo arma única",
    114: "estilo duas armas", 115: "clava",
}


def texto8(b):
    return b.split(b"\0")[0].decode("latin-1").lower()


def ler_cre(d):
    """dict com nivel, classe, itens {posicao: (item, quantidade)} e proficiencias {tipo: pontos}."""
    if d[:8] != b"CRE V1.0":
        raise ValueError("nao e CRE V1.0")
    oslot, oitem, nitem, oefe, nefe = struct.unpack_from("<5I", d, 0x2B8)
    brutos = []
    for i in range(nitem):
        p = oitem + 20 * i
        brutos.append((texto8(d[p:p + 8]), struct.unpack_from("<H", d, p + 10)[0]))
    itens = {}
    for i, pos in enumerate(POSICOES):
        n = struct.unpack_from("<h", d, oslot + 2 * i)[0]
        if 0 <= n < len(brutos):
            itens[pos] = brutos[n]
    prof = {}
    v2 = d[0x33] == 1
    for i in range(nefe):
        if v2:
            p = oefe + 264 * i
            op, = struct.unpack_from("<I", d, p + 0x08)
            p1, p2 = struct.unpack_from("<iI", d, p + 0x14)
        else:
            p = oefe + 48 * i
            op, = struct.unpack_from("<H", d, p)
            p1, p2 = struct.unpack_from("<iI", d, p + 4)
        if op == 233:
            prof[p2 & 0xFFFF] = max(prof.get(p2 & 0xFFFF, 0), p1 & 7)
    return {"nivel": list(d[0x234:0x237]), "classe": d[0x273], "itens": itens, "prof": prof}


class Leitor:
    def __init__(self, pasta):
        self.pasta = Path(pasta)
        self.jogo = Jogo(pasta)
        self.over = {p.name.lower(): p for p in (self.pasta / "override").iterdir()}
        self.tlk = ler_tlk(self.pasta / "lang" / "pt_BR" / "dialog.tlk")
        self._itens = {}

    def recurso(self, nome, ext):
        p = self.over.get(f"{nome}.{ext}")
        return p.read_bytes() if p else self.jogo.conteudo(nome, TIPOS[ext])

    def item(self, nome):
        """(nome em pt-BR, encantamento) ou (None, 0) se o item nao existe."""
        if nome not in self._itens:
            d = self.recurso(nome, "itm")
            if not d or d[:4] != b"ITM ":
                self._itens[nome] = (None, 0)
            else:
                geral, ident = struct.unpack_from("<ii", d, 8)
                ref = ident if 0 <= ident < len(self.tlk) else geral
                rotulo = self.tlk[ref] if 0 <= ref < len(self.tlk) else "?"
                if isinstance(rotulo, tuple):
                    rotulo = rotulo[0]
                self._itens[nome] = (rotulo, struct.unpack_from("<I", d, 0x60)[0])
        return self._itens[nome]

    def nomes(self):
        cre = {n for n, t in self.jogo.recursos if t == TIPOS["cre"]}
        cre |= {n[:-4] for n in self.over if n.endswith(".cre")}
        return cre

    def molde(self, so=None):
        todos = self.nomes()
        saida = {}
        for prefixo, nome in RECRUTAVEIS.items():
            if so and nome.lower() not in so and prefixo not in so:
                continue
            for arq in sorted(n for n in todos if re.fullmatch(re.escape(prefixo[:6]) + r"[a-z]?[0-9]*_?", n)
                              or (prefixo == "baeloth" and n == "baelot7")):
                d = self.recurso(arq, "cre")
                if not d or d[:8] != b"CRE V1.0":
                    continue
                r = ler_cre(d)
                original = self.jogo.conteudo(arq, TIPOS["cre"])
                r["mudado"] = arq + ".cre" in self.over and original != d
                r["original"] = ler_cre(original) if original and original[:8] == b"CRE V1.0" else None
                saida.setdefault(nome, {})[arq] = r
        return saida


def linhas(molde, leitor, resumo=False):
    for nome, versoes in molde.items():
        yield f"\n## {nome}"
        for arq, r in versoes.items():
            nivel = "/".join(str(n) for n in r["nivel"] if n) or "0"
            prof = ", ".join(f"{PROFICIENCIAS.get(t, t)} {p}" for t, p in sorted(r["prof"].items()) if p)
            antes = r["original"]["prof"] if r["original"] else None
            marca = "" if antes is None else (" (prof. MUDADA)" if antes != r["prof"] else " (prof. original)")
            yield f"- {arq} nv {nivel} {'MUDADO' if r['mudado'] else 'original'}: {len(r['itens'])} itens | {prof or 'sem prof.'}{marca}"
            if resumo:
                continue
            for pos, (item, qtd) in r["itens"].items():
                rotulo, enc = leitor.item(item)
                yield f"    {pos}: {item} {rotulo or 'ITEM NAO EXISTE'}{f' [+{enc}]' if enc else ''}{f' x{qtd}' if qtd > 1 else ''}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("--so", nargs="+", type=str.lower)
    ap.add_argument("--json")
    ap.add_argument("--resumo", action="store_true")
    a = ap.parse_args(argv)
    leitor = Leitor(a.pasta)
    molde = leitor.molde(a.so)
    if a.json:
        Path(a.json).write_text(json.dumps(molde, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(linhas(molde, leitor, a.resumo)))
    faltam = [] if a.so else [n for n in RECRUTAVEIS.values() if n not in molde]
    if faltam:
        print("\nSEM .cre encontrado:", ", ".join(faltam))
    return 0


if __name__ == "__main__":
    sys.exit(main())
