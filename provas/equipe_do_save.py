#!/usr/bin/env python3
"""equipe_do_save.py - a equipe de um save do Rafael: classe, nivel, vida, o que veste, o que leva e as magias preparadas. So le (univo-core, 30/12/2026)

Serve para o piloto das provas do Legado de Bhaal copiar quem ja venceu. Os nomes de item e magia saem do jogo indicado em --jogo.
Uso: python3 equipe_do_save.py PASTA_DO_SAVE... [--jogo ~/Jogos/_prova-leva21]      Saida 0 = leu; 2 = pasta sem .gam
"""
import argparse
import collections
import struct
import sys
from pathlib import Path

CLASSE = {1: "mago", 2: "guerreiro", 3: "clerigo", 4: "ladrao", 5: "bardo", 6: "paladino", 7: "guerreiro/mago", 8: "guerreiro/clerigo", 9: "guerreiro/ladrao", 10: "guerreiro/mago/ladrao", 11: "druida", 12: "patrulheiro", 13: "mago/ladrao",
          14: "clerigo/mago", 15: "clerigo/ladrao", 16: "guerreiro/druida", 17: "guerreiro/mago/clerigo", 18: "clerigo/patrulheiro", 19: "feiticeiro", 20: "monge", 21: "xama"}


def txt(b):
    return b.split(b"\0")[0].decode("latin1").strip()


def equipe(gam):
    """[(nome, ficha)] de quem esta na equipe, na ordem"""
    o, n = struct.unpack_from("<II", gam, 0x20)
    out = []
    for r in (gam[o + 0x160 * i:o + 0x160 * i + 0x160] for i in range(n)):
        ini, tam = struct.unpack_from("<II", r, 4)
        if tam:
            out.append((struct.unpack_from("<H", r, 2)[0], txt(r[0xC0:0xE0]), gam[ini:ini + tam]))
    return [(nome, f) for _, nome, f in sorted(out)]


def itens(f):
    """(vestidos, na mochila): [(item, cargas)]"""
    lug, o, n = struct.unpack_from("<III", f, 0x2B8)
    tudo = [(txt(f[o + 20 * i:o + 20 * i + 8]).upper(), struct.unpack_from("<H", f, o + 20 * i + 10)[0]) for i in range(n)]
    v = [struct.unpack_from("<H", f, lug + 2 * k)[0] for k in range(38)]
    pega = lambda ks: [tudo[v[k]] for k in ks if v[k] < n]  # noqa: E731
    return pega([*range(18), 37]), pega(range(18, 37))


def preparadas(f):
    om, nm, oq, _ = struct.unpack_from("<4I", f, 0x2A8)
    c = collections.Counter()
    for i in range(nm):
        ini, n = struct.unpack_from("<II", f, om + 16 * i + 8)
        c.update(txt(f[oq + 12 * k:oq + 12 * k + 8]).upper() for k in range(ini, ini + n))
    return c


class Nomes:
    def __init__(self, jogo):
        from armas_de_longe import SemLuth
        self.l = SemLuth(jogo)
        self.t = next(jogo.glob("lang/pt_BR/dialog.tlk")).read_bytes()
        self.n, self.base = struct.unpack_from("<II", self.t, 10)

    def __call__(self, res, cat):
        d = self.l.ler(res.lower(), cat)
        for c in ((0xC, 8) if cat == "itm" else (8,)):
            i = struct.unpack_from("<I", d, c)[0] if d else self.n
            if i < self.n:
                o, t = struct.unpack_from("<II", self.t, 18 + 26 * i + 18)
                if nome := self.t[self.base + o:self.base + o + t].decode("utf8", "replace").strip():
                    return nome
        return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("saves", type=Path, nargs="+")
    ap.add_argument("--jogo", type=Path, default=Path.home() / "Jogos/_prova-leva21")
    a = ap.parse_args(argv)
    nome, s = Nomes(a.jogo), 0
    for p in a.saves:
        g = next((x for x in p.glob("*") if x.suffix.lower() == ".gam"), None)
        if not g:
            print(f"{p}: sem .gam")
            s = 2
            continue
        b = g.read_bytes()
        i = b.find(b"BD_NIGHTMARE_MODE\0")
        print(f"## {p.parent.name} / {p.name}: ouro {struct.unpack_from('<I', b, 0x18)[0]}, Legado de Bhaal {'sim' if i > 0 and struct.unpack_from('<i', b, i + 0x28)[0] else 'nao marcado'}")
        for quem, f in equipe(b):
            v, m = itens(f)
            diz = lambda xs: ", ".join(f"{nome(r, 'itm')}{f' x{n}' if n > 1 else ''}" for r, n in xs)  # noqa: E731
            print(f"- {quem}: {CLASSE.get(f[0x273], f[0x273])} {'/'.join(str(x) for x in f[0x234:0x237] if x)}, vida {struct.unpack_from('<H', f, 0x26)[0]}\n  veste: {diz(v)}\n  leva: {diz(m)}")
            if c := preparadas(f):
                print("  magias: " + ", ".join(f"{nome(r, 'spl')}{f' x{n}' if n > 1 else ''}" for r, n in c.items()))
    return s


if __name__ == "__main__":
    sys.exit(main())
