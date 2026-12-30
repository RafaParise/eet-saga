#!/usr/bin/env python3
"""forca_no_arremesso.py - P342: machado, martelo, lanca e azagaia arremessados somam a Forca mais uma vez, com limite, como o componente 2600 deixa (so le).

Uso: python3 ferramentas/forca_no_arremesso.py JOGO      saida 0 = tudo certo; 1 = lista o que falta; 2 = nao deu para ler
Confere: em 100% dos itens, o vigia certo uma vez so em cada arma destas pericias que se larga e se arremessa com a Forca, e em nenhum outro; os feiticos, efeito por efeito; o texto das tres pericias.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cadencia_de_longe import vestir  # noqa: E402
from forca_de_longe import efeitos_do_feitico, golpes, perguntas  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from medir_classes import ler_2da  # noqa: E402

VIGIAS = {92: "uvf3v", 97: "uvf3v", 98: "uvf3w"}  # pericia -> quem pergunta
LIMITE = {"uvf3v": 2, "uvf3w": 4}


def a_mais(vigia, forca, exc=0):
    grau = 0 if forca < 16 else 1 if forca < 18 else 4 if forca > 18 or exc >= 76 else 3 if exc else 2
    return min(grau, LIMITE[vigia])


def alvo(d):
    marcas, = struct.unpack_from("<I", d, 0x18)
    return VIGIAS.get(d[0x31]) if marcas & 4 and any(t == 2 and f & 5 for t, f, _ in golpes(d)) else None


def faltas_do_item(d):
    if d[:4] != b"ITM " or len(d) < 0x72:
        return []
    tem, certo = [x[:5] for x in vestir(d) if x[4] in LIMITE], [(272, 1, 3, 2, v)] if (v := alvo(d)) else []
    return [] if tem == certo else [f"vigia {tem}, e o certo e {certo}"]


def certos(linha):
    forca, exc = (linha.get((x, "4"), -1) for x in ("36", "37"))
    se = lambda n, qual, r: (326, n, qual, 1, 0, r)  # noqa: E731
    r = {f"uvf3g{g}": [(321, 0, 0, 1, 0, f"uvf3g{g}"), (286, 1, 0, 0, 3, "")] for g in range(1, 5)}
    r["uvf3x"] = [se(1, exc, "uvf3g3"), se(76, exc, "uvf3g4")]
    r["uvf3v"] = [se(16, forca, "uvf3g1"), se(18, forca, "uvf3g2")]
    r["uvf3w"] = [*r["uvf3v"], se(18, forca, "uvf3x"), se(19, forca, "uvf3g3"), se(19, forca, "uvf3g4")]
    return r


def faltas(pasta):
    l, fora, tocados = Leitor(pasta), [], 0
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        fora += [f"{n}.itm: {x}" for x in faltas_do_item(d)]
        tocados += len(d) >= 0x72 and d[:4] == b"ITM " and alvo(d) is not None
    if not tocados:
        fora.append("nenhuma arma de arremesso achada: a leitura nao vale")
    for n, certo in certos(perguntas(l.ler("splprot", "2da").decode("latin-1"))).items():
        if (tem := efeitos_do_feitico(l.ler(n, "spl"))) != certo:
            fora.append(f"{n}.spl: {tem}, e o certo e {certo}")
    for n in LIMITE:
        e = l.ler(n, "eff")
        if len(e) != 272 or struct.unpack_from("<IIIiiI", e, 0x10) != (146, 2, 0, 0, 1, 1) or e[0x30:0x38].rstrip(b"\0").decode().lower() != n:
            fora.append(f"{n}.eff: falta ou esta diferente")
    p = ler_2da(l.ler("weapprof", "2da").decode("latin-1"))[1]
    ref = {int(x["ID"]): int(x["DESC_REF"]) for x in p.values() if x.get("ID", "").isdigit()}
    fora += [f"o texto da pericia {n} diz a regra {k} vez(es)" for n in VIGIAS if (k := (l.txt(ref[n]) or "").count("soma ao dano mais uma vez")) != 1]
    return fora


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if len(a) != 1 or not Path(a[0], "chitin.key").is_file():
        print(__doc__)
        return 2
    f = faltas(a[0])
    print("\n".join(f[:60] + [f"{len(f)} falta(s)"]))
    return int(bool(f))


if __name__ == "__main__":
    raise SystemExit(main())
