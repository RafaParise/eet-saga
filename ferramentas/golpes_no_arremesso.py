#!/usr/bin/env python3
"""golpes_no_arremesso.py - P298 e P347, componente 2375: a arma jogada aparece na mao e tem os tres golpes nos pesos do ataque de longe (so le).

O motor escolhe a animacao da arma pelos seis numeros do ataque (+0x2C: cima, reves, estocada, flecha, virote, bala). Tudo zero nos tres primeiros = arco, besta ou funda: a adaga some da mao.
No arremesso ele usa sempre o golpe de cima; quem sorteia pelos pesos e a gestos.so (docs/GESTOS.md).
Uso: python3 ferramentas/golpes_no_arremesso.py JOGO     saida 0 = todas certas; 1 = lista o que falta; 2 = nada lido
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from golpes_variados import variado  # noqa: E402

TIPOS = {16: "adaga", 21: "martelo", 24: "dardo", 25: "machado", 29: "azagaia"}


def ataques(b):
    """[(posicao, tipo do ataque)] de arma que se joga; [] para o resto"""
    if len(b) < 0x72 or b[:4] != b"ITM " or struct.unpack_from("<H", b, 0x1C)[0] not in TIPOS:
        return []
    o, n = struct.unpack_from("<IH", b, 0x64)
    return [(q, b[q]) for q in range(o, o + 56 * n, 56) if q + 56 <= len(b)]


def pesos(b, q):
    return struct.unpack_from("<3H", b, q + 0x2C)


def certo(b):
    """o item como o componente o deixa"""
    r, a = bytearray(b), ataques(b)
    perto = next((pesos(b, q) for q, t in a if t == 1), (0, 0, 0))
    for q, t in a:
        if t == 2:
            p = perto if sum(perto) == 100 else pesos(b, q)
            struct.pack_into("<3H", r, q + 0x2C, *(variado(p) if sum(p) == 100 else (60, 20, 20)))
            r[q + 0x36:q + 0x38] = b"\0\0"
    return bytes(r)


def main(a):
    from lojas_itens import Leitor  # noqa: PLC0415
    l = Leitor(a[1])
    todos = {n: b for n, b in ((n, l.ler(n, "itm")) for n in sorted(l.nomes("itm"))) if any(t == 2 for _, t in ataques(b))}
    ruim = [f"{n}: {[struct.unpack_from('<6H', b, q + 0x2C) for q, t in ataques(b) if t == 2]}" for n, b in todos.items() if certo(b) != b]
    print(*ruim[:40], sep="\n")
    print(f"{len(todos)} armas jogadas, {len(ruim)} sem os tres golpes no arremesso")
    return 2 if not todos else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
