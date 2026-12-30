#!/usr/bin/env python3
"""pressa_do_livro.py - P340, componente 2400: tudo que encurta o tempo de conjurar soma ate o teto da magia Alacrity (Tome of Magic, p. 24): tempo 2 a 5 perde 1, 6 ou mais perde 2, tempo 1 nao muda.

Uso: python3 ferramentas/pressa_do_livro.py JOGO            confere (so le, ~40 s). Saida 0 = teto ligado, nenhum item ou magia encurta mais de 2 e todo texto diz o teto; 1 = nao
     python3 ferramentas/pressa_do_livro.py JOGO --lista    todo item e magia que encurta, com o valor e o texto dele
O teto e da biblioteca das pericias (pericias/pericias.c, demora_nova), ligada pelo uvpressa.txt. Criatura com pressa propria e os menos 10 por 1 segundo do SCS ficam de fora, de proposito.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

PRESSA, TETO, MARCA, DIZ = 189, 2, "uvpressa.txt", "limite de tudo somado"
VELHAS = ("3 no 12, 4 no 16 e 5 no 20", "saem 3 pontos mais rápidas", "Velocidade de Lançamento de Feitiços: +4")
SO_DE_INIMIGO = ("dw#qalac.spl",)  # a Atividade Melhorada dos liches do SCS: divide o texto com a do jogador (SPWI921), que nao apressa nada


def teto(tempo):
    return 2 if tempo >= 6 else 1 if tempo >= 2 else 0


def sai_em(tempo, soma):
    """o tempo que sobra, como a demora_nova conta para a equipe"""
    return max(0, tempo - min(soma, teto(tempo)))


def encurta(b):
    """os valores do efeito 189 que somam (tipo 0), de um .itm ou .spl; fora a penalidade e o menos 10 do SCS"""
    if len(b) <= 0x71:
        return []
    o = struct.unpack_from("<I", b, 0x6A)[0]
    return sorted({v for i in range(o, len(b) - 47, 48) for op, v, m in [(struct.unpack_from("<H", b, i)[0], *struct.unpack_from("<ii", b, i + 4))] if op == PRESSA and m == 0 and 0 < v < 10})


def levantar(l):
    """[(arquivo, [valores], texto da descricao)]"""
    out = []
    for ext, onde in (("itm", 0x54), ("spl", 0x50)):
        for n in sorted(l.nomes(ext)):
            b = l.ler(n, ext) or b""
            if v := encurta(b):
                s = struct.unpack_from("<i", b, onde)[0]
                out.append((f"{n}.{ext}", v, l.txt(s) if 0 < s < 9999999 else ""))
    return out


def faltas(l):
    ruim = [] if l.over.get(MARCA) else [f"falta o {MARCA}: o teto esta desligado"]
    for n, v, t in levantar(l):
        if max(v) > TETO:
            ruim.append(f"{n} encurta {max(v)}")
        if t and DIZ not in t and n.lower() not in SO_DE_INIMIGO:
            ruim.append(f"{n}: o texto nao diz o limite")
    for x in (l.ler("kitlist", "2da") or b"").decode("latin1").splitlines():
        c = x.split()
        if len(c) > 4 and c[1] in ("DIVINER", "PL_MYSTRA") and any(v in l.txt(int(c[4])) for v in VELHAS):
            ruim.append(f"kit {c[1]}: texto antigo")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--lista", action="store_true")
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    if a.lista:
        for n, v, t in levantar(l):
            print(n, *v, next((x.strip() for x in t.splitlines() if DIZ in x), "sem descricao" if not t else "NAO DIZ O LIMITE"), sep="\t")
        return 0
    ruim = faltas(l)
    print(*(ruim or ["tempo de conjurar: teto do livro ligado, itens, magias e textos certos"]), sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
