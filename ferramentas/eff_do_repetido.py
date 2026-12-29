#!/usr/bin/env python3
"""eff_do_repetido.py JOGO - todo efeito que manda aplicar um arquivo .eff (177, 183, 248, 249, 272, 283) cita um que existe. So le, ~5 s. saida 0 = certo; 1 = falta algum.
Sem o arquivo o poder nao faz nada (aura da salamandra, IWIN996), ou derruba o jogo no 248 com o 4 ligado (Golpe Estonteante, 29/12/2026).
Os de fabrica, iguais no jogo original e sem fonte que diga o que fariam, estao em DE_FABRICA: aparecem na conta, nao reprovam."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

QUE_CITAM = (177, 183, 248, 249, 272, 283)
DE_FABRICA = {("spin840.spl", "golada01"), ("ohsmode1.spl", "ohstory"), ("ohsmode4.spl", "ohstory"), ("k#rest.spl", "ohstory")}


def citados(b):
    """[(efeito, .eff citado)] de uma magia ou item"""
    if len(b) < 0x72:
        return []
    oe = struct.unpack_from("<I", b, 0x6A)[0]
    es = [(struct.unpack_from("<H", b, o)[0], b[o + 20:o + 28].split(b"\0")[0].decode("latin-1").lower()) for o in range(oe, len(b) - 47, 48)]
    return [(op, r) for op, r in es if op in QUE_CITAM and r]


def faltas(jogo):
    l = Leitor(jogo)
    ha, out = {n.lower() for n in l.nomes("eff")}, []
    for t in ("spl", "itm"):
        for n in sorted(l.nomes(t)):
            out += [(f"{n.lower()}.{t}", op, r) for op, r in citados(l.ler(n, t) or b"") if r not in ha]
    return out, len(ha)


def main(jogo):
    f, n = faltas(jogo)
    ruins = [x for x in f if (x[0], x[2]) not in DE_FABRICA]
    for a, op, r in ruins:
        print(f"{a}: o efeito {op} aplica {r}.eff, que nao existe")
    print(f"{n} arquivos .eff no jogo; {len(ruins)} citado(s) que falta(m); {len(f) - len(ruins)} de fabrica")
    return bool(ruins) or not n


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
