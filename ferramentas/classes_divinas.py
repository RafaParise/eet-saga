#!/usr/bin/env python3
"""classes_divinas.py - P93: toda magia de sacerdote que um jogo comprado (BG1, BG2, IWD1) da ao clerigo ou ao druida segue com ele na saga? (so le os jogos)

A lista vem dos arquivos dos originais (bits 30 e 31 do campo 0x1E: proibida ao clerigo, ao druida), casada pelo nome em ingles. A do IWD2 e da 3a edicao e nao entra.
Uso: python3 ferramentas/classes_divinas.py JOGO     saida 1 = ha magia que perdeu uma das classes (conserto: componente 1170 do univo_eet)
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conferir_magias import ensinadas, levantar, magias  # noqa: E402
from eet_ptbr import ler_tlk  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from magias_iwd2 import PROJETO, escondidas, norm  # noqa: E402

ORIGINAIS = {"BG1": "Baldur's Gate Enhanced Edition", "BG2": "Baldur's Gate II Enhanced Edition", "IWD1": "Icewind Dale Enhanced Edition"}
CLASSES = ((1, "clérigo"), (2, "druida"))


def do_jogo(pasta):
    """{nome em ingles: [(arquivo, circulo, proibicoes)]} das magias de sacerdote que se aprendem"""
    l, en = Leitor(pasta), ler_tlk(Path(pasta) / "lang/en_US/dialog.tlk")
    m = magias(l)
    out, fora = {}, escondidas(l)
    for n in sorted(levantar(m, ensinadas(l))[0][2] - fora):
        i = struct.unpack_from("<i", l.ler(n, "spl"), 8)[0]
        if 0 <= i < len(en) and en[i].strip():
            out.setdefault(norm(en[i]), []).append((n, m[n][1], m[n][3] >> 30, en[i].strip()))
    return out


def perdas(original, saga):
    """[(nome, arquivo no original, classe perdida, arquivos na saga)]; varios arquivos com o mesmo nome valem juntos"""
    out = []
    for nome, vs in sorted(original.items()):
        s = saga.get(nome)
        for bit, classe in CLASSES if s else ():
            if any(not v[2] & bit for v in vs) and all(v[2] & bit for v in s):
                out.append((vs[0][3], vs[0][0], classe, [v[0] for v in s]))
    return out


def main(argv=None):
    saga, ruim, vistas = do_jogo((argv or sys.argv[1:])[0]), 0, 0
    for jogo, pasta in ORIGINAIS.items():
        o = do_jogo(PROJETO / pasta)
        vistas += sum(n in saga for n in o)
        for nome, arq, classe, aqui in perdas(o, saga):
            ruim += 1
            print(f"{jogo}: {nome} ({arq}) era do {classe}; na saga {', '.join(aqui)} não é")
    print(f"{vistas} magias de sacerdote casadas com os originais, {ruim} perda(s) de classe")
    return int(bool(ruim) or not vistas)


if __name__ == "__main__":
    sys.exit(main())
