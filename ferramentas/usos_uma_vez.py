#!/usr/bin/env python3
"""usos_uma_vez.py JOGO - P51 e P319, componente 2970: sair da equipe e voltar nao soma uso de poder nem vida? (so le; 02/01/2027)

Na volta o motor roda de novo a tabela da classe. Toda celula AP_ que chega a um 171 (uso de poder) ou a um 18 permanente posto por magia de dentro tem de passar por UVUAnnn > UVUDnnn,
com o 206 contra a propria UVUDnnn em ultimo lugar, uma por poder, nivel e repeticao; e o pacote de quem entra ja no nivel (uvlv) tem de chamar a mesma UVUDnnn.
`sem_guarda(l)` devolve o leitor do jogo como se o 2970 nao estivesse: os conferidores das classes comparam os nomes de antes.
Saida 0 = certo; 1 = ha o que some na volta; 2 = o jogo nao tem as tabelas.
"""
import collections
import copy
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

CELULA, DENTRO = re.compile(r"uvua(\d{3})$"), re.compile(r"uvud(\d{3})$")


def efeitos(b):
    """[(op, p1, p2, tempo, recurso)]"""
    if len(b) < 0x72:
        return []
    o = struct.unpack_from("<I", b, 0x6A)[0]
    return [(*struct.unpack_from("<H", b, i), *struct.unpack_from("<ii", b, i + 4), b[i + 12], b[i + 20:i + 28].split(b"\0")[0].decode("latin1").lower()) for i in range(o, len(b) - 47, 48)]


def soma(le, n, celula=None, fundo=0):
    """a magia da celula, aplicada outra vez, da mais do que deve?"""
    celula = celula or n
    return fundo < 7 and any(op == 171 or op == 18 and t in (1, 9) and n != celula or op == 326 and soma(le, r, celula, fundo + 1) for op, _, _, t, r in efeitos(le(n)))


def guardada(le, n):
    """a magia que UVUAnnn protege, ou None se a guarda nao esta inteira"""
    z = CELULA.match(n)
    d = f"uvud{z[1]}" if z else ""
    a, b = efeitos(le(n)), efeitos(le(d)) if z else []
    if z and [(e[0], e[4]) for e in a] == [(326, d)] and [e[0] for e in b] == [326, 206] and b[1][4] == d and b[1][3] == 9:
        return b[0][4]
    return None


def celulas(tab):
    """[(nivel, repeticao, magia)] das AP_ de uma tabela"""
    out = []
    for li in tab.decode("latin1").splitlines()[3:]:
        for n, c in enumerate(li.split()[1:], 1):
            if c[:3].upper() == "AP_":
                out.append((n, c[3:].lower()))
    return out


def defeitos(le, tabelas, elos):
    """le(nome) = bytes da magia; tabelas = {nome: bytes}; elos = nomes uvlv"""
    ruim, dono = [], {}
    for t, b in sorted(tabelas.items()):
        vistas = collections.Counter(c for c in celulas(b) if CELULA.match(c[1]))
        ruim += [f"{t}: {c} duas vezes no nivel {n}: o segundo uso nao entra" for (n, c), k in vistas.items() if k > 1]
        for n, c in celulas(b):
            if CELULA.match(c):
                x = guardada(le, c)
                if not x or not soma(le, x):
                    ruim.append(f"{t}: {c} nao guarda nada")
                elif dono.setdefault(c, (x, n)) != (x, n):
                    ruim.append(f"{t}: {c} serve a dois niveis: {dono[c]} e {(x, n)}")
            elif soma(le, c):
                ruim.append(f"{t}: nivel {n}, {c} soma de novo na volta")
    por_dentro = {f"uvud{c[4:]}": v for c, v in dono.items()}
    for e in elos:
        for op, p1, _, _, r in efeitos(le(e)):
            if op != 326 or r.startswith("uvlv"):
                continue
            if DENTRO.match(r):
                if por_dentro.get(r, (0, 0))[1] != p1 + 1:
                    ruim.append(f"{e}: {r} no nivel {p1 + 1}, e a tabela diz {por_dentro.get(r)}")
            elif dono and soma(le, r):
                ruim.append(f"{e}: {r} sem a marca: a tabela da outra vez")
    return ruim


class SemGuarda:
    """o leitor do jogo com os nomes de antes do 2970 nas tabelas e no pacote uvlv"""

    def __init__(self, l):
        self._l = l

    def __getattr__(self, n):
        return getattr(self._l, n)

    def __copy__(self):  # como_era() copia o leitor e troca o `over` da copia
        return SemGuarda(copy.copy(self._l))

    def __setattr__(self, n, v):
        object.__setattr__(self, n, v) if n == "_l" else setattr(self._l, n, v)

    def ler(self, nome, ext):
        b, nome = self._l.ler(nome, ext), nome.lower()
        le = lambda n: self._l.ler(n, "spl") or b""  # noqa: E731
        if ext == "2da" and b and b"AP_UVUA" in b.upper():
            return re.sub(rb"(?i)AP_(UVUA\d{3})", lambda m: b"AP_" + (guardada(le, m[1].decode().lower()) or m[1].decode()).upper().encode(), b)
        if ext == "spl" and nome.startswith("uvlv") and len(b) > 0x71:
            c = bytearray(b)
            for i in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48):
                z = DENTRO.match(b[i + 20:i + 28].split(b"\0")[0].decode("latin1").lower())
                x = guardada(le, f"uvua{z[1]}") if z else None
                if x:
                    c[i + 20:i + 28] = x.upper().encode().ljust(8, b"\0")
            return bytes(c)
        return b


def sem_guarda(l):
    return SemGuarda(l) if l.ler("uvua001", "spl") else l


def do_jogo(l):
    kits = [x.split() for x in l.ler("kitlist", "2da").decode("latin1").splitlines()[3:]]
    nomes = {n for n in l.nomes("2da") if n.startswith("clab")} | {w[5].lower() for w in kits if len(w) > 8}
    return {n: b for n in nomes if (b := l.ler(n, "2da"))}, [n for n in l.nomes("spl") if n.startswith("uvlv")]


def main(a):
    from lojas_itens import Leitor
    if len(a) != 1:
        print(__doc__)
        return 2
    l = Leitor(Path(a[0]))
    tabelas, elos = do_jogo(l)
    if not tabelas:
        print("este jogo nao tem tabela de classe")
        return 2
    ruim = defeitos(lambda n: l.ler(n, "spl") or b"", tabelas, elos)
    print(*ruim[:60], sep="\n", end="\n" if ruim else "")
    guardas = sum(bool(CELULA.match(n)) for n in l.nomes("spl"))
    print(f"{len(tabelas)} tabelas, {guardas} entregas com marca, {len(ruim)} defeito(s)")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
