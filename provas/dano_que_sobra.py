#!/usr/bin/env python3
"""dano_que_sobra.py - entre dois saves da mesma partida, quanto da vida perdida ja estava marcado no primeiro (veneno, efeito 25)? (02/01/2027)

Nasceu de tres vermelhas falsas: a flecha do Eldoth envenena por 40 s, e o veneno da fase velha caiu na conta do roteiro novo, que nunca atirou naquele alvo.
So le saves. Uso: python3 entregas-eet/dano_que_sobra.py PASTA-DOS-SAVES [PASTA-DA-EET]      (a pasta que tem os 000000001-*)
Uma linha por alvo com nome de prova (uvq*) que perdeu vida: o que perdeu e o que o veneno explicava.
Saida 0 = nenhum resto entre saves; 1 = ha resto: a conta por fase mistura uma com a outra; 2 = menos de dois saves, nada medido.
"""
import struct
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
VENENO, PASSOS = 25, 15   # o prazo do efeito vem em passos de 1/15 s; o relogio do save, em segundos


def venenos(ficha, agora):
    """[(tipo, quanto, segundos que restam)] dos venenos com prazo ainda por vencer"""
    o, n = struct.unpack_from("<II", ficha, 0x2C4)
    fim = []
    for z in range(o, o + 264 * n, 264) if ficha[0x33] else ():
        op, quanto, tipo = struct.unpack_from("<I8xiI", ficha, z + 8)
        ate, = struct.unpack_from("<I", ficha, z + 0x20)
        if op == VENENO and ate > agora * PASSOS:
            fim.append((tipo, quanto, ate / PASSOS - agora))
    return fim


def resto(ficha, agora):
    """dano que ainda vem: tipo 3 = 1 ponto a cada `quanto` segundos; 2 = `quanto` por segundo; 0 = 1 por segundo; 1 (por cento) fica de fora"""
    return sum(s / q if t == 3 and q > 0 else s * q if t == 2 else s if t == 0 else 0 for t, q, s in venenos(ficha, agora))


def comparar(saves):
    """saves = [(relogio, {nome: ficha})] em ordem; [(fase, nome, perdeu, resto)] de quem perdeu vida"""
    vida = lambda f: struct.unpack_from("<h", f, 0x24)[0]  # noqa: E731
    fim = []
    for i, ((t, a), (_, b)) in enumerate(zip(saves, saves[1:]), 1):
        fim += [(i, n, p, resto(a[n], t)) for n in sorted(a.keys() & b.keys()) if (p := vida(a[n]) - vida(b[n])) > 0]
    return fim


def main(a):
    sys.path.insert(0, str(Path(a[1] if len(a) > 1 else EET) / "ferramentas"))
    import provar_invocados as pi
    import saves_rapidos as sr
    saves = [(sr.relogio(s), {n: f for n, (_, _, f) in pi.gente(s)[0].items()}) for s in sr.em_ordem(Path(a[0]).glob("000000001-*"))]
    if len(saves) < 2:
        print("menos de dois saves: nada medido")
        return 2
    fim = comparar(saves)
    for i, n, p, r in fim:
        print(f"do save {i} ao {i + 1}, {n}: perdeu {p}, veneno de antes explicava {r:.0f}")
    return int(any(r >= 1 for *_, r in fim))


if __name__ == "__main__":
    if not sys.argv[1:] or sys.argv[1].startswith("-"):
        print(__doc__)
        sys.exit(3)
    sys.exit(main(sys.argv[1:]))
