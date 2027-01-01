#!/usr/bin/env python3
"""prazos_originais.py - P154, componente 2820: Vigor Troll, Perdicao e Invocacao de Monstro III duram o que duram no Icewind Dale 2 comprado, e o texto diz isso (so le o jogo; 01/01/2027).

A rodada do Icewind Dale 2 tem 7 s e a daqui 6: conta-se em rodadas e turnos, nunca em segundos.
Uso: python3 ferramentas/prazos_originais.py JOGO     saida 0 = os tres certos; 1 = ha prazo, efeito ou texto errado; 2 = falta o arquivo
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

RODADA, TURNO = 6, 60
CERTO = {  # feitico: (nome, prazo no nivel, efeitos que tem prazo, a linha Duracao)
    "iwwi620": ("Vigor Troll", lambda n: 20 * RODADA, {177, 142}, "Duração: 2 turnos"),
    "iwpr111": ("Perdição", lambda n: n * TURNO, {325, 278, 328, 142}, "Duração: 1 turno/nível"),
    "iwin968": ("Invocação de Monstro III", lambda n: (3 + n) * RODADA, {177}, "Duração: 3 rodadas + 1 rodada/nível"),
}


def formas(b):
    """[(nivel minimo, [(efeito, quando, segundos, 48 bytes)])] de cada forma do feitico"""
    ho, hn, fo = struct.unpack_from("<IHI", b, 0x64)
    out = []
    for h in range(ho, ho + 0x28 * hn, 0x28):
        q, i = struct.unpack_from("<HH", b, h + 0x1E)
        es = [b[fo + 0x30 * k:fo + 0x30 * k + 0x30] for k in range(i, i + q)]
        if any(len(e) < 0x30 for e in es):
            raise ValueError("efeito fora do arquivo")
        out.append((struct.unpack_from("<H", b, h + 0x10)[0], [(struct.unpack_from("<H", e)[0], e[12], struct.unpack_from("<I", e, 14)[0], e) for e in es]))
    return out


def no_nivel(fs, n):
    """a forma que o motor usa: a ultima cujo nivel minimo cabe; abaixo de todas, a primeira"""
    return next((x for x in reversed(fs) if x[0] <= n), fs[0])[1]


def julgar(nome, b, texto):
    """[o que esta errado]"""
    _, prazo, com, linha = CERTO[nome]
    fs, out = formas(b), []
    for n in range(1, 31):
        tem = {(op, q, s) for op, q, s, _ in no_nivel(fs, n) if op in com}
        if tem != {(op, 0, prazo(n)) for op in com}:
            out.append(f"no nivel {n}: {sorted(tem)}, e deviam durar {prazo(n)} s")
            break
    if linha not in texto.splitlines():
        out.append(f"o texto nao diz '{linha}'")
    if "4 horas" in texto:
        out.append("o texto ainda diz 4 horas")
    return out


def main(argv=None):
    l, ruim = Leitor(Path((argv or sys.argv[1:])[0])), 0
    for n, (nome, *_) in CERTO.items():
        b = l.ler(n, "spl")
        if not b:
            print(f"{n} {nome}: SEM O ARQUIVO")
            ruim = 2
            continue
        erros = julgar(n, b, l.txt(struct.unpack_from("<i", b, 0x50)[0]).replace("\r", ""))
        ruim = ruim or int(bool(erros))
        print(f"{n} {nome}: " + ("; ".join(erros) or "certo"))
    return ruim


if __name__ == "__main__":
    sys.exit(main())
