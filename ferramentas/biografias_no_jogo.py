#!/usr/bin/env python3
"""biografias_no_jogo.py JOGO - P384: as seis fichas prontas recebem a biografia delas nesta instalacao? (so le, ~2 s)

Em cada roteiro de mundo da CAMPAIGN.2DA: para cada ficha (UVBIO) e cada um dos seis lugares, o PRIMEIRO bloco que a atende tem de entregar o texto do characters/NOME.bio dela.
De 28 a 31/12/2026 os blocos nao estavam no jogo instalado, e nada acusava: a equipe nascia sem biografia. Em 31/12 ele ainda comparava o jogo com o .bio do proprio jogo, velho: agora o texto e o sobrenome tem de ser os de docs/biografias. Quem os poe e o componente 2690. Saida 0 = tudo entregue; 1 = o que falta.
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipe_padrao as q  # noqa: E402
import gerar_biografias as g  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

FICHAS = "OBBLADE OCTOTEMI ODSHADOW OEPRIEST OFSORCER OGBERSER".split()
BLOCO = re.compile(rb'CR\r?\nCO\r?\nTR\r?\n16608 0 0 0 0 "" "" OB\r?\n0 0 0 0 0 0 0 (\d+) [^\n]*OB\r?\nTR\r?\nTR\r?\n16399 (\d+) 0 0 0 "LOCALSUVBIO" "" OB\r?\n.*?RE\r?\n100AC\r?\n320OB.*?\n(-?\d+) 0 0 74 0"" "" AC', re.S)


def marca(chr_):
    """o UVBIO da ficha, ou None"""
    o, n = struct.unpack_from("<II", chr_, 0x28)
    cre = chr_[o:o + n]
    eo, en = struct.unpack_from("<II", cre, 0x2C4)
    for p in range(eo, eo + 264 * en, 264):
        if struct.unpack_from("<I", cre, p + 8)[0] == 187 and cre[p + 0xA0:p + 0xC0].split(b"\0")[0] == b"UVBIO":
            return struct.unpack_from("<i", cre, p + 0x14)[0]
    return None


def entregas(bcs):
    """{(lugar 1 a 6, UVBIO): numero do texto}, do primeiro bloco de cada par"""
    out = {}
    for lugar, i, ref in BLOCO.findall(bcs):
        out.setdefault((int(lugar) - 20, int(i)), int(ref))
    return out


def faltas(jogo, aprovadas=None):
    l, pasta = Leitor(jogo), {p.name.lower(): p for p in (jogo / "characters").iterdir()}
    falas = q.ler_tlk(jogo / "lang/pt_BR/dialog.tlk")[1]
    mundos = {m: entregas(l.ler(m, "bcs") or b"") for m in q.mundos(l.ler("campaign", "2da"))}
    menu = "".join(p.read_text(encoding="utf-8", errors="replace") for p in (jogo / "override").iterdir() if p.name.lower() == "ui.menu")
    if aprovadas and "function ui2EquipePrimeiro" in menu:
        yield from (f"{n}: a tela Criar Equipe nao conhece {x!r}, e ele sai do topo da lista" for n, x in q.NOMES.items() if f"'{x}'" not in menu)
    for n in FICHAS:
        c, b = pasta.get(f"{n.lower()}.chr"), pasta.get(f"{n.lower()}.bio")
        if not c or not b:
            yield f"{n}: falta o .chr ou o .bio em characters"
            continue
        i, certo = marca(c.read_bytes()), q.texto_bio(b.read_bytes()).split()
        if not i:
            yield f"{n}: a ficha nao tem a marca UVBIO"
            continue
        if aprovadas and certo != q.texto_bio(aprovadas[n]).split():
            yield f"{n}: o characters/{n}.bio nao e o texto que o Rafael leu (docs/biografias)"
        if aprovadas and n in q.NOMES and q.txt(c.read_bytes()[8:0x28]) != q.NOMES[n]:
            yield f"{n}: a ficha se chama {q.txt(c.read_bytes()[8:0x28])!r}, e nao {q.NOMES[n]!r}"
        for m, e in mundos.items():
            ruins = [j for j in range(1, 7) if not (0 <= e.get((j, i), -1) < len(falas)) or falas[e[j, i]][1].split() != certo]
            if ruins:
                yield f"{n}: {m}.bcs nao entrega a biografia nos lugares {ruins}"


def main(argv):
    if len(argv) != 1:
        raise SystemExit(__doc__)
    f = list(faltas(Path(argv[0]), g.certos()))
    print(*f, f"{len(f)} falta(s)", sep="\n")
    return int(bool(f))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
