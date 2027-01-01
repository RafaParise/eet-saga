#!/usr/bin/env python3
"""furia_animal.py - P154: a Furia Animal dos tres arquivos chama a loucura do Icewind Dale comprado, e nenhum efeito 333 do jogo chama feitico que nao existe (so le; 01/01/2027).

Uso: python3 ferramentas/furia_animal.py JOGO     saida 0 = certo; 1 = ha filho faltando, loucura diferente ou texto calado; 2 = falta o feitico
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

FURIAS = ("sppr522", "idpr517", "iwpr517")


def efeitos(b):
    """[(efeito, parametro 1, parametro 2, segundos, chance maxima, chance minima, recurso)] de um .spl ou .itm"""
    fo = struct.unpack_from("<I", b, 0x6A)[0]
    for o in range(fo, len(b) - 0x2F, 0x30):
        op, p1, p2, s, ma, mi = *struct.unpack_from("<H", b, o), *struct.unpack_from("<iI", b, o + 4), struct.unpack_from("<I", b, o + 14)[0], b[o + 18], b[o + 19]
        yield op, p1, p2, s, ma, mi, b[o + 0x14:o + 0x1C].split(b"\0")[0].decode("latin-1").lower()


def filho(nome, recurso):
    """o que o 333 lanca: o recurso dito ou, sem ele, o nome de quem o traz + B"""
    return recurso or nome[:7] + "b"


def sem_filho(l):
    """[(dono, filho)] de todo efeito 333 cujo filho nao existe"""
    tem, out = set(l.nomes("spl")), set()
    for tipo in ("spl", "itm"):
        for n in l.nomes(tipo):
            b = l.ler(n, tipo) or b""
            if len(b) >= 0x72:
                out |= {(n, f) for op, *_, r in efeitos(b) if op == 333 and (f := filho(n, r)) not in tem}
    return sorted(out)


def julgar(l, n):
    """[o que esta errado num dos tres]"""
    b, out = l.ler(n, "spl"), []
    if [(p1, s) for op, p1, _, s, *_ in efeitos(b) if op == 333] != [(15, 6)]:
        out.append("o sorteio nao e de 15 vezes, uma por rodada")
    f = l.ler(n + "b", "spl")
    if not f:
        out.append(f"{n}b nao existe: nunca ha loucura")
    elif [(p2, s, ma, mi) for op, _, p2, s, ma, mi, _ in efeitos(f) if op == 3] != [(1, 6, 5, 0)]:
        out.append("a loucura nao e a do original (1 rodada, chance de 0 a 5, contra todos)")
    if "loucura furiosa" not in l.txt(struct.unpack_from("<i", b, 0x50)[0]):
        out.append("o texto nao fala da loucura")
    return out


def main(argv=None):
    l, ruim = Leitor(Path((argv or sys.argv[1:])[0])), 0
    for n in FURIAS:
        if not l.ler(n, "spl"):
            print(f"{n}: SEM O ARQUIVO")
            return 2
        erros = julgar(l, n)
        ruim |= bool(erros)
        print(f"{n}: " + ("; ".join(erros) or "certo"))
    falta = sem_filho(l)
    print("efeito 333 sem filho:", ", ".join(f"{a} -> {b}" for a, b in falta) or "nenhum")
    return int(bool(ruim or falta))


if __name__ == "__main__":
    sys.exit(main())
