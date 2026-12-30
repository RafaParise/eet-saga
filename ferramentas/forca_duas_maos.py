#!/usr/bin/env python3
"""forca_duas_maos.py - P313: toda arma de duas maos soma uma vez e meia a Forca, como o componente 2580 deixa (so le).

Uso: python3 ferramentas/forca_duas_maos.py JOGO      saida 0 = tudo certo; 1 = lista o que falta; 2 = nao deu para ler
Confere: em 100% dos itens, o vigia uma vez so em cada arma de duas maos que se larga e golpeia com a Forca, e em nenhum outro; os feiticos, efeito por efeito; os graus contra a strmod e a strmodex do jogo; o texto da pericia.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cadencia_de_longe import vestir  # noqa: E402
from forca_de_longe import efeitos_do_feitico, golpes, perguntas  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from medir_classes import ler_2da  # noqa: E402

VIGIA = "uvf2v"
GRAUS = ((18, 0, 1), (18, 76, 2), (18, 100, 3), (19, 0, 3), (20, 0, 4), (22, 0, 5), (24, 0, 6), (25, 0, 7))  # (Forca, 18/xx, a mais)


def a_mais(forca, exc=0):
    """a metade a mais que o 2580 da"""
    return max((g for f, x, g in GRAUS if forca > f or forca == f and exc >= x), default=0)


def alvo(d):
    marcas, cat = struct.unpack_from("<IH", d, 0x18)
    return marcas & 6 == 6 and cat != 0x10 and any(t == 1 and f & 5 for t, f, _ in golpes(d))


def faltas_do_item(d):
    if d[:4] != b"ITM " or len(d) < 0x72:
        return []
    tem, certo = [x[:4] for x in vestir(d) if x[4] == VIGIA], [(272, 1, 3, 2)] if alvo(d) else []
    return [] if tem == certo else [f"vigia {tem}, e o certo e {certo}"]


def certos(linha):
    forca, exc = (linha.get((x, "4"), -1) for x in ("36", "37"))
    se = lambda n, qual, r: (326, n, qual, 1, 0, r)  # noqa: E731
    r = {f"uvf2g{g}": [(321, 0, 0, 1, 0, f"uvf2g{g}"), (285, 1, 0, 0, 3, "")] for g in range(1, 8)}
    r["uvf2x"] = [se(76, exc, "uvf2g2"), se(100, exc, "uvf2g3")]
    r[VIGIA] = [se(18, forca, "uvf2g1"), se(18, forca, "uvf2x"), se(19, forca, "uvf2g2"), se(19, forca, "uvf2g3"), se(20, forca, "uvf2g4"), se(22, forca, "uvf2g5"), se(24, forca, "uvf2g6"), se(25, forca, "uvf2g7")]
    return r


def faltas_da_tabela(mod, ex):
    """a metade a mais bate com a coluna de dano das tabelas do jogo? mod, ex = {linha: {coluna: valor}}"""
    dano = lambda t, n: int(t[str(n)]["DAMAGE"])  # noqa: E731
    fora = [f"Forca {f}: a tabela da {dano(mod, f)}, a metade e {dano(mod, f) // 2}, o 2580 da {a_mais(f)}" for f in range(9, 26) if max(0, dano(mod, f)) // 2 != a_mais(f)]
    return fora + [f"Forca 18/{x}: a metade e {(dano(mod, 18) + dano(ex, x)) // 2}, o 2580 da {a_mais(18, x)}" for x in range(1, 101) if (dano(mod, 18) + dano(ex, x)) // 2 != a_mais(18, x)]


def faltas(pasta, tabelas=True):
    l, fora, tocados = Leitor(pasta), [], 0
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        fora += [f"{n}.itm: {x}" for x in faltas_do_item(d)]
        tocados += len(d) >= 0x72 and d[:4] == b"ITM " and alvo(d)
    if not tocados:
        fora.append("nenhuma arma de duas maos achada: a leitura nao vale")
    linha = perguntas(l.ler("splprot", "2da").decode("latin-1"))
    for n, certo in certos(linha).items():
        if (tem := efeitos_do_feitico(l.ler(n, "spl"))) != certo:
            fora.append(f"{n}.spl: {tem}, e o certo e {certo}")
    e = l.ler(VIGIA, "eff")
    if len(e) != 272 or struct.unpack_from("<IIIiiI", e, 0x10) != (146, 2, 0, 0, 1, 1) or e[0x30:0x38].rstrip(b"\0").decode().lower() != VIGIA:
        fora.append(f"{VIGIA}.eff: falta ou esta diferente")
    if tabelas:
        fora += faltas_da_tabela(*(ler_2da(l.ler(n, "2da").decode("latin-1"))[1] for n in ("strmod", "strmodex")))
    p = ler_2da(l.ler("weapprof", "2da").decode("latin-1"))[1]
    ref = next(int(x["DESC_REF"]) for x in p.values() if x.get("ID") == "111")
    if (l.txt(ref) or "").count("uma vez e meia a Força") != 1:
        fora.append("o texto do estilo de duas maos nao diz a Forca uma vez")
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
