#!/usr/bin/env python3
"""so_uma_classe.py - P320 e P341: cada obstaculo da saga, e quem o resolve: magia de que classes, poder de classe, e item que QUALQUER um usa e uma loja vende (so le).

Obstaculo = um efeito que so outro efeito desfaz ou evita. Certo quando nenhuma classe e obrigatoria: ha loja que vende um item para qualquer classe, ou pelo menos tres familias de classe tem a magia ou o poder.
Magia de mago conta para mago, feiticeiro e bardo; de sacerdote, para quem a faixa dela aceita (clerigo, druida, xama, paladino, patrulheiro); poder de classe vem das tabelas clab*.
Uso: python3 so_uma_classe.py JOGO [--md ARQ]     (~30 s)     saida 0 = nenhum obstaculo depende de uma familia so; 1 = ha
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402

# obstaculo: (o que e, teste do efeito)
OBSTACULOS = {
    "derrubar proteção contra armas ou contra magia": lambda op, p1, p2: op in (221, 229, 230, 231),
    "dissipar magia do inimigo ou da equipe": lambda op, p1, p2: op == 58,
    "achar quem está invisível ou em ilusão": lambda op, p1, p2: op == 116,
    "devolver nível drenado": lambda op, p1, p2: op == 224,
    "não perder nível (vampiros)": lambda op, p1, p2: op == 101 and p2 == 216,
    "trazer morto de volta": lambda op, p1, p2: op == 32,
    "libertar quem foi aprisionado": lambda op, p1, p2: op == 212,
    "desfazer petrificação": lambda op, p1, p2: op == 43,
    "não virar pedra": lambda op, p1, p2: op == 101 and p2 == 134,
    "não ficar com medo": lambda op, p1, p2: op == 101 and p2 == 24 or op == 161,
    "não ser encantado ou dominado": lambda op, p1, p2: op == 101 and p2 == 5,
    "não ficar confuso": lambda op, p1, p2: op == 101 and p2 == 128,
    "não ser imobilizado": lambda op, p1, p2: op == 101 and p2 in (109, 175) or op == 163 or op == 162,
    "não morrer de magia de morte": lambda op, p1, p2: op == 101 and p2 in (13, 55),
    "curar veneno": lambda op, p1, p2: op == 11,
    "curar doença": lambda op, p1, p2: op == 79,
    "curar ferimentos": lambda op, p1, p2: op == 17 and p1 >= 0,
    "andar e bater mais depressa": lambda op, p1, p2: op == 16,
    "abrir fechadura sem ladrão": lambda op, p1, p2: op == 125,
    "resistir a fogo": lambda op, p1, p2: op == 30 and p1 > 0 or op == 84 and p1 > 0,
    "resistir a frio": lambda op, p1, p2: op == 28 and p1 > 0 or op == 85 and p1 > 0,
}
ARCANAS = ("mago", "feiticeiro", "bardo")
# marcas de quem NAO usa um item (0x1E): classes puras
CLASSES_ITEM = {"bardo": 1 << 6, "clérigo": 1 << 7, "guerreiro": 1 << 11, "mago": 1 << 18, "monge": 1 << 29, "ladrão": 1 << 22, "paladino": 1 << 20, "patrulheiro": 1 << 21, "druida": 1 << 30}
CLAB = {"clabfi": "guerreiro", "clabpa": "paladino", "clabrn": "patrulheiro", "clabth": "ladrão", "clabba": "bardo", "clabma": "mago", "clabso": "feiticeiro", "clabcl": "clérigo", "clabpr": "clérigo", "clabdr": "druida", "clabmo": "monge", "clabsh": "xamã",
        "clabbb": "bárbaro"}


def efeitos(d, tipo):
    """[(op, p1, p2, recurso)] do .spl ou .itm; do item, so os das habilidades e os de vestir, tudo junto"""
    fx, = struct.unpack_from("<I", d, 0x6A)
    return [(*struct.unpack_from("<H", d, o), *struct.unpack_from("<ii", d, o + 4), res(d[o + 0x14:o + 0x1C])) for o in range(fx, len(d) - 47, 48)]


class Conta:
    def __init__(self, jogo):
        self.l = Leitor(jogo)
        self.memo = {}

    def resolve(self, n, fundo=0):
        """obstaculos que o .spl resolve, contando os que ele lanca"""
        if n in self.memo:
            return self.memo[n]
        self.memo[n] = set()
        d = self.l.ler(n, "spl")
        if d and d[:4] == b"SPL " and len(d) > 0x72:
            self.memo[n] = self.de(efeitos(d, "spl"), fundo)
        return self.memo[n]

    def de(self, efs, fundo=0):
        out = set()
        for op, p1, p2, r in efs:
            out |= {o for o, f in OBSTACULOS.items() if f(op, p1, p2)}
            if op in (146, 147, 148, 326, 214, 333, 232) and r and fundo < 3:
                out |= self.resolve(r, fundo + 1)
        return out

    def magias(self):
        quem = collections.defaultdict(lambda: collections.defaultdict(set))
        for n in self.l.nomes("spl"):
            if not re.fullmatch(r"sp(wi|pr)[1-9]\d\d", n):
                continue
            d = self.l.ler(n, "spl")
            if not d or d[:4] != b"SPL " or not (nome := (self.l.txt(struct.unpack_from("<i", d, 8)[0]) or "").strip()):
                continue
            if n.startswith("spwi"):
                cl = ARCANAS
            else:
                m = d[0x21]  # faixa de sacerdote: 0x40 nao e de clerigo, 0x80 nao e de druida
                cl = (*(("clérigo", "paladino") if not m & 0x40 else ()), *(("druida", "patrulheiro", "xamã") if not m & 0x80 else ()))
            for o in self.resolve(n):
                for c in cl:
                    quem[o][c].add(nome)
        return quem

    def poderes(self):
        quem = collections.defaultdict(lambda: collections.defaultdict(set))
        for t in self.l.nomes("2da"):
            c = next((c for p, c in CLAB.items() if t.startswith(p)), None)
            if not c:
                continue
            for r in set(re.findall(r"[AG]{1,2}_([\w#!\-~']+)", self.l.ler(t, "2da").decode("latin1"))):
                d = self.l.ler(r.lower(), "spl")
                if d:
                    nome = (self.l.txt(struct.unpack_from("<i", d, 8)[0]) or r).strip()
                    for o in self.resolve(r.lower()):
                        quem[o][c].add(nome)
        return quem

    def itens(self):
        """{obstaculo: {(nome, para todos?)}} do que alguma loja vende"""
        vende = set()
        for s in self.l.nomes("sto"):
            d = self.l.ler(s, "sto")
            if d and d[:8] == b"STORV1.0":
                o, q = struct.unpack_from("<II", d, 0x34)
                vende |= {res(d[o + 28 * i:o + 28 * i + 8]) for i in range(q)}
        out = collections.defaultdict(set)
        for n in vende:
            d = self.l.ler(n, "itm")
            if not d or d[:4] != b"ITM ":
                continue
            nome = (self.l.txt(struct.unpack_from("<i", d, 0xC)[0]) or self.l.txt(struct.unpack_from("<i", d, 8)[0]) or n).strip()
            nao = struct.unpack_from("<I", d, 0x1E)[0]
            podem = [c for c, b in CLASSES_ITEM.items() if not nao & b]
            for o in self.de(efeitos(d, "itm")):
                out[o].add((nome, len(podem) >= len(CLASSES_ITEM) - 1))
        return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    c = Conta(a.jogo)
    m, p, i = c.magias(), c.poderes(), c.itens()
    ruim = []
    l = ["# O que só uma classe resolve (P320 e P341)", "", "Gerado por `ferramentas/so_uma_classe.py JOGO --md`. Leitura de arquivo, sem partida. Armadilha tem conta própria: `docs/ARMADILHAS-SEM-LADRAO.md`.", "",
         "| Obstáculo | Classes com magia ou poder | Itens de loja que qualquer um usa | Situação |", "|---|---|---|---|"]
    for o in OBSTACULOS:
        cl = sorted(set(m[o]) | set(p[o]))
        todos = sorted({n for n, t in i[o] if t})
        familias = {"arcana" if x in ARCANAS else "divina" if x in ("clérigo", "druida", "xamã", "paladino", "patrulheiro") else "marcial" for x in cl}
        ok = bool(todos) or len(cl) >= 3 and len(familias) >= 2
        if not ok:
            ruim.append((o, cl))
        print(("certo " if ok else "SO UMA"), o, "|", ", ".join(cl), "|", len(todos), "itens:", ", ".join(todos[:4]))
        l.append(f"| {o} | {', '.join(cl) or 'nenhuma'} | {len(todos)}: {', '.join(todos[:5])}{'...' if len(todos) > 5 else ''} | {'livre' if ok else '**depende**'} |")
    if a.md:
        a.md.write_text("\n".join(l) + "\n", encoding="utf-8")
    print(len(ruim), "obstaculos que dependem de uma familia so")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
