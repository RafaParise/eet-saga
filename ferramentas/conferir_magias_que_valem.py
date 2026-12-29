#!/usr/bin/env python3
"""conferir_magias_que_valem.py - P336, componente 2290: as magias consertadas estao como o texto diz (so le).

Barreira Elemental e a Menor: em cada nivel, para cada efeito de fogo (30) e de frio (28) ha o do fogo magico (84) e do frio magico (85) com o mesmo numero, tipo, prazo e alvo; e a do mago e a do sacerdote nao somam (321 da outra).
Uso: python3 ferramentas/conferir_magias_que_valem.py JOGO     saida 1 = falta alguma coisa
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

BARREIRAS = {"sppr223": 20, "spwi232": 20, "sppr749": 75, "spwi731": 75}
GEMEA = {"sppr223": "spwi232", "spwi232": "sppr223", "sppr749": "spwi731", "spwi731": "sppr749"}
MAGICO = {30: 84, 28: 85}
FRASE = "frio, comuns ou mágicos. Não acumula consigo mesma."


def niveis(d):
    """[[efeito de 48 bytes]] de cada habilidade da magia"""
    o, n, f = struct.unpack_from("<IHI", d, 0x64)
    return [[d[f + 48 * e:f + 48 * e + 48] for e in range(i, i + q)] for q, i in (struct.unpack_from("<HH", d, o + 40 * h + 0x1E) for h in range(n))]


def op(e):
    return struct.unpack_from("<H", e)[0]


def tiradas(efs):
    """as magias que o efeito 321 tira"""
    return sorted(e[20:28].split(b"\0")[0].decode("latin-1").lower() for e in efs if op(e) == 321)


def da_barreira(d, vale, tira=()):
    """[falta] de uma barreira"""
    ruins = []
    for h, efs in enumerate(niveis(d)):
        if tiradas(efs) != sorted(tira):
            ruins.append(f"habilidade {h}: o 321 tira {tiradas(efs)}, e nao {sorted(tira)}")
        for comum, magico in MAGICO.items():
            a, b = ([e for e in efs if op(e) == x] for x in (comum, magico))
            if len(a) != 1 or struct.unpack_from("<i", a[0], 4)[0] != vale:
                ruins.append(f"habilidade {h}: o efeito {comum} nao e o esperado")
            elif [e[2:] for e in b] != [a[0][2:]]:
                ruins.append(f"habilidade {h}: o efeito {magico} falta, sobra ou difere do {comum}")
    return ruins or ([] if niveis(d) else ["sem habilidade"])


def faltas(jogo):
    l, ruins = Leitor(jogo), []
    for n, vale in BARREIRAS.items():
        d = l.ler(n, "spl")
        if not d:
            ruins.append(f"{n}: nao existe")
            continue
        ruins += [f"{n}: {x}" for x in da_barreira(d, vale, (n, GEMEA[n]))]
        if FRASE not in l.txt(struct.unpack_from("<I", d, 0x50)[0]):
            ruins.append(f"{n}: o texto nao diz que vale contra fogo e frio magicos")
    return ruins


if __name__ == "__main__":
    fs = faltas(Path(sys.argv[1]))
    print("\n".join(fs[:20]))
    print(f"{len(BARREIRAS)} barreiras, {len(fs)} falta(s)")
    sys.exit(bool(fs))
