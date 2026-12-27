#!/usr/bin/env python3
"""mapas_inteiros.py - o desenho de cada area esta inteiro? (P175, 27/12/2026)

Relato (gibberlings3, BGGO, pag. 43, 2026): na EET o mapa de Umar Hills saiu misturado com o de outro jogo de mesmo nome, e andar por la derrubava o jogo.
Para cada area: o WED existe, o TIS tem todos os ladrilhos que o WED pede (piso, porta e camada de cima) e toda pagina PVRZ que o TIS cita existe. Conta tambem a mistura do relato: TIS no override com pagina so no .bif, e o contrario.
So le.  python3 ferramentas/mapas_inteiros.py JOGO     saida 0 = nenhuma quebrada alem das que ja vem assim nos jogos comprados; 1 = ha
"""
import collections
import struct
import sys
from pathlib import Path

TIS, WED, ARE, PVRZ = 0x3EB, 0x3E9, 0x3F2, 0x404
# iguais nos jogos comprados (medido em 27/12/2026): 12 quartos sobrando de Candlekeep, que nenhuma porta, roteiro ou conversa cita, e ladrilhos de porta que o proprio original nao tem
DE_FABRICA = {"ar0510", "ar0523", "bd0112", "bg1010", *(f"bg26{n}" for n in (22, 23, 24, *range(34, 43))), *(f"bg40{n:02d}" for n in (6, 8, 10, 12, 14))}


class Mapas:
    def __init__(self, jogo):
        jogo = Path(jogo).resolve()
        self.over = {p.name.lower(): p for p in (jogo / "override").glob("*")}
        k = (jogo / "chitin.key").read_bytes()
        nb, nr, ob, o_r = struct.unpack_from("<4I", k, 8)
        self.bifs = []
        for i in range(nb):
            _, o, n, _ = struct.unpack_from("<IIHH", k, ob + 12 * i)
            self.bifs.append(jogo / k[o:o + n].split(b"\0")[0].decode("latin1").replace("\\", "/").replace(":", "/"))
        self.onde, self.tab, self.abertos = {}, {}, {}
        for i in range(nr):
            n, t, loc = struct.unpack_from("<8sHI", k, o_r + 14 * i)
            if t in (TIS, WED, ARE, PVRZ):
                self.onde[n.split(b"\0")[0].decode("latin1").lower(), t] = loc

    def bif(self, i):
        if i not in self.abertos:
            p = self.bifs[i]
            if not p.exists():  # a grafia do .key nao e a do disco
                q = Path(p.anchor)
                for parte in p.parts[1:]:
                    q = q / parte if (q / parte).exists() else next((x for x in q.iterdir() if x.name.lower() == parte.lower()), q / parte)
                p = q
            f = self.abertos[i] = p.open("rb")
            cab = f.read(20)
            if cab[:4] != b"BIFF":
                raise ValueError(f"{p.name}: .bif comprimido, este leitor nao abre")
            nf, nt, o = struct.unpack_from("<III", cab, 8)
            f.seek(o)
            d = f.read(16 * nf + 20 * nt)
            self.tab[i] = ({struct.unpack_from("<I", d, 16 * j)[0] & 0x3FFF: struct.unpack_from("<II", d, 16 * j + 4) for j in range(nf)},
                           {struct.unpack_from("<I", d, 16 * nf + 20 * j)[0] >> 14 & 0x3F: struct.unpack_from("<III", d, 16 * nf + 20 * j + 4) for j in range(nt)})
        return self.abertos[i]

    def ler(self, nome, tipo, ext):
        """(conteudo, tamanho do ladrilho, de onde)"""
        if p := self.over.get(f"{nome}.{ext}"):
            d = p.read_bytes()
            if tipo == TIS and d[:4] == b"TIS ":
                q, b, o = struct.unpack_from("<III", d, 8)
                return d[o:o + q * b], b, "override"
            return d, 0, "override"
        if (loc := self.onde.get((nome, tipo))) is None:
            return b"", 0, "nenhum lugar"
        f = self.bif(loc >> 20)
        if tipo == TIS:
            o, q, b = self.tab[loc >> 20][1][loc >> 14 & 0x3F]
            f.seek(o)
            return f.read(q * b), b, "bif"
        o, n = self.tab[loc >> 20][0][loc & 0x3FFF]
        f.seek(o)
        return f.read(n), 0, "bif"

    def tem(self, nome):
        return "override" if f"{nome}.pvrz" in self.over else "bif" if (nome, PVRZ) in self.onde else None


def pedidos(w):
    """[(tis, maior ladrilho pedido)] de cada camada do WED"""
    n, o = struct.unpack_from("<II", w, 8)[0], struct.unpack_from("<I", w, 16)[0]
    r = []
    for c in range(o, o + 24 * n, 24):
        wd, h = struct.unpack_from("<HH", w, c)
        ts = w[c + 4:c + 12].split(b"\0")[0].decode("latin1").lower()
        if not ts or not wd * h:
            continue
        tm, tl = struct.unpack_from("<II", w, c + 16)
        maior = 0
        for i in range(wd * h):
            ini, q, porta = struct.unpack_from("<HHh", w, tm + 10 * i)
            maior = max(maior, porta, *(struct.unpack_from("<H", w, tl + 2 * (ini + x))[0] for x in range(q)))
        r.append((ts, maior))
    return r


def conferir(m):
    """({area: [defeito]}, {tis: mistura}, quantas)"""
    ruins, mistura, feitos, total = collections.defaultdict(list), {}, {}, 0
    areas = sorted({n for n, t in m.onde if t == ARE} | {x[:-4] for x in m.over if x.endswith(".are")})
    for a in areas:
        d = m.ler(a, ARE, "are")[0]
        if d[:8] != b"AREAV1.0":
            continue
        total += 1
        mapa = d[8:16].split(b"\0")[0].decode("latin1").lower()
        w = m.ler(mapa, WED, "wed")[0]
        if w[:4] != b"WED ":
            ruins[a].append(f"sem o mapa {mapa}.wed")
            continue
        for ts, maior in pedidos(w):
            if ts not in feitos:
                t, b, de = m.ler(ts, TIS, "tis")
                paginas = {p for i in range(0, len(t) - 11, 12) if (p := struct.unpack_from("<i", t, i)[0]) >= 0} if b == 12 else set()
                onde = {p: m.tem(f"{ts[0]}{ts[2:]}{p:02d}") for p in paginas}
                feitos[ts] = (len(t) // b if b else 0, sorted(p for p, x in onde.items() if not x), de)
                if outras := {x for x in onde.values() if x} - {de}:
                    mistura[ts] = f"TIS no {de}, pagina no {'/'.join(sorted(outras))}"
            q, falta, de = feitos[ts]
            if maior >= q:
                ruins[a].append(f"{ts}.tis tem {q} ladrilhos e o mapa pede o {maior}")
            if falta:
                ruins[a].append(f"{ts}: faltam as paginas {falta[:6]}")
    return ruins, mistura, total


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ruins, mistura, total = conferir(Mapas(sys.argv[1]))
    novas = {a: v for a, v in ruins.items() if a not in DE_FABRICA}
    for a, v in sorted(novas.items()):
        print(a, "; ".join(v))
    for ts, v in sorted(mistura.items()):
        print("mistura:", ts, v)
    print(f"{total} areas, {len(novas)} quebradas, {len(ruins) - len(novas)} iguais ao original comprado, {len(mistura)} mapas com pecas de dois lugares")
    return bool(novas)


if __name__ == "__main__":
    sys.exit(main())
