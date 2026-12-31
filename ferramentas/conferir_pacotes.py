#!/usr/bin/env python3
"""conferir_pacotes.py JOGO - P390: segunda leitura dos grupos do pacotes_de_resistencia.py, direto nos bytes do .spl, .itm e .eff, sem usar a normalizacao dele.
Saida 0 = em todo grupo os arquivos so diferem no que nao muda o efeito: desenho e som, tirar a copia velha (321) ou o menu (172), marca de roteiro (233, 282, 328, ja na coluna
Cuidado), permanente gravado como tempo 1 ou 9, e o alvo 1 ou 2. Saida 1 = lista o que difere: nao juntar. So le. Nasceu em 31/12: o orc saia como copia do goblin."""
import collections
import json
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pacotes_de_resistencia as pr  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

DESENHO = {7, 8, 9, 50, 51, 52, 61, 65, 66, 114, 138, 139, 140, 141, 142, 155, 169, 174, 184, 186, 187, 215, 240, 267, 287, 291, 295, 296, 315, 327, 330, 339, 342}
IGNORA = DESENHO | {172, 321, 233, 282, 328}
CONTEUDO = {248, 249, 272}  # vale o que o .eff faz, e nao o nome dele


def nome(b):
    return b.split(b"\0")[0].decode("latin1").lower().strip()


def curto(d, p):
    op, alvo, pot, p1, p2, tempo, _, dur, a, z = struct.unpack_from("<HBBiiBBIBB", d, p)
    return {"op": op, "alvo": alvo, "p1": p1, "p2": p2, "tempo": tempo, "dur": dur, "chance": (a, z), "rec": nome(d[p + 0x14:p + 0x1C]), "resto": struct.unpack_from("<IIIiI", d, p + 0x1C)}


def longo(d):
    if len(d) < 0x4C:
        return None
    op, alvo, _, p1, p2, tempo, dur, a, z = struct.unpack_from("<IIIiiIIHH", d, 0x10)
    return {"op": op, "alvo": alvo, "p1": p1, "p2": p2, "tempo": tempo & 0xFF, "dur": dur, "chance": (a, z), "rec": nome(d[0x30:0x38]), "resto": struct.unpack_from("<IIIiI", d, 0x38)}


class Bytes:
    def __init__(self, jogo):
        self.l = Leitor(Path(jogo))
        self.tem = {t: set(self.l.nomes(t)) for t in ("spl", "itm", "eff")}

    def ler(self, n, t):
        return self.l.ler(n, t) if n in self.tem[t] else b""

    def niveis(self, n, t):
        d = self.ler(n, t)
        if t == "eff":
            return {0: [longo(d)]}
        ho, hn, eo, i0, q0 = struct.unpack_from("<IHIHH", d, 0x64)
        sempre = [curto(d, eo + 48 * (i0 + j)) for j in range(q0)]
        if t == "itm":
            return {0: sempre}
        out = {}
        for i in range(hn):
            q, ix = struct.unpack_from("<HH", d, ho + 40 * i + 0x1E)
            out[struct.unpack_from("<H", d, ho + 40 * i + 0x10)[0]] = sempre + [curto(d, eo + 48 * (ix + j)) for j in range(q)]
        return out or {0: sempre}

    def abre(self, efs, eu, fundo=0):
        out = []
        for e in efs:
            op, r = e["op"], e["rec"]
            if op in (146, 148, 326) and fundo < 6 and r in self.tem["spl"] and r != eu:
                n = self.niveis(r, "spl")
                out += self.abre(n[max(n)], r, fundo + 1)
                if op == 326 and e["p2"]:
                    out.append({**e, "op": "condição", "rec": ""})
            elif op in (177, 283) and fundo < 6 and (x := longo(self.ler(r, "eff"))):
                out += self.abre([{**x, "tempo": e["tempo"], "chance": e["chance"]}], eu, fundo + 1)
                if e["p1"]:
                    out.append({**e, "op": "filtro", "rec": ""})
            elif op in CONTEUDO and fundo < 6 and (x := longo(self.ler(r, "eff"))):
                out.append({**e, "rec": repr(sorted(self.conta(self.abre([x], eu, fundo + 1)).items()))})
            else:
                out.append({**e, "rec": "@eu" if r == eu else r})
        return out

    @staticmethod
    def conta(efs):
        return collections.Counter((str(e["op"]), e["p1"], e["p2"], e["rec"], e["resto"], e["chance"], 9 if e["tempo"] == 1 else e["tempo"], e["alvo"] if e["alvo"] in range(3, 9) else 0) for e in efs if e["op"] not in IGNORA)

    def difere(self, t, a, b):
        x, y = self.niveis(a, t), self.niveis(b, t)
        out = set()
        for k in set(x) | set(y):
            p, q = (self.conta(self.abre(f[max([i for i in f if i <= k] or [min(f)])], n)) for f, n in ((x, a), (y, b)))
            unico = lambda c: collections.Counter({z: 1 if z[0] in ("101", "292") else v for z, v in c.items()})  # noqa: E731 - imunidade nao soma
            p, q = unico(p), unico(q)
            out |= {(a, *z) for z in p - q} | {(b, *z) for z in q - p}
        return sorted(out, key=str)


def conferir(jogo, pacotes):
    b, g = Bytes(jogo), collections.defaultdict(list)
    for p in pacotes:
        g[p["ext"], p["grupo"]].append(p["codigo"])
    gs = [(t, v) for (t, _), v in g.items() if len(v) > 1]
    return gs, [(t, v, d) for t, v in gs if (d := [x for n in v[1:] for x in b.difere(t, v[0], n)])]


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        arq = Path(tmp) / "p.json"
        pr.main([argv[0], "--json", str(arq)])
        gs, ruins = conferir(argv[0], json.loads(arq.read_text(encoding="utf-8")))
    for t, v, d in ruins:
        print(f"NAO E COPIA .{t}: {' '.join(v)}")
        for x in d[:6]:
            print("    só em", *x[:4], "" if len(str(x[4])) > 80 else x[4], x[5:])
    print(f"segunda leitura: {len(gs)} grupos, {len(ruins)} com diferença que muda o efeito")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
