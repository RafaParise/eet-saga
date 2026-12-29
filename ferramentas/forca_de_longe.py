#!/usr/bin/env python3
"""forca_de_longe.py - P342 e P340: a Forca nas armas de longe esta como o componente 2280 deixa (so le).

Uso: python3 ferramentas/forca_de_longe.py JOGO      saida 0 = tudo certo; 1 = lista o que falta; 2 = nao deu para ler
Confere em 100% dos itens: funda, arco, dardo (pericia 106) e adaga de arremesso (96) que se largam sem Forca no dano de longe e com o vigia certo, uma vez so; o golpe de mao da adaga com a Forca de antes;
vigia em nenhum outro item; os feiticos que perguntam e os graus, efeito por efeito; as perguntas da splprot; o texto das cinco pericias.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cadencia_de_longe import vestir  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from medir_classes import ler_2da  # noqa: E402

ARCO, FUNDA, DARDO, ADAGA = 0x0F, 0x12, 0x18, 0x10
VIGIAS = {ARCO: ("uvflvq",), FUNDA: ("uvflvq", "uvflvf"), DARDO: ("uvflvd",), ADAGA: ("uvflvq",)}
PERICIAS = ("SLING", "DART", "DAGGER", "LONGBOW", "SHORTBOW")


def golpes(d):
    """[(tipo, marcas da Forca, lados do dado)]"""
    o, n = struct.unpack_from("<IH", d, 0x64)
    return [(d[p], struct.unpack_from("<I", d, p + 0x26)[0] & 0xD, d[p + 0x16]) for p in range(o, o + 56 * n, 56)]


def alvo(d):
    """a categoria, se o 2280 mexe neste item"""
    marcas, cat = struct.unpack_from("<IH", d, 0x18)
    if marcas & 4 and (cat in (ARCO, FUNDA) or (cat, d[0x31]) in ((DARDO, 106), (ADAGA, 96))) and any(t in (2, 4) and lados < 9 for t, _, lados in golpes(d)):
        return cat
    return None


def faltas_do_item(d):
    if d[:4] != b"ITM " or len(d) < 0x72:
        return []
    cat, tem, fora = alvo(d), sorted(x[4] for x in vestir(d) if x[4].startswith("uvflv")), []
    if tem != sorted(VIGIAS.get(cat, ())):
        fora.append(f"vigias {tem}, e o certo e {sorted(VIGIAS.get(cat, ()))}")
    if any(x[:4] != (272, 1, 3, 2) for x in vestir(d) if x[4].startswith("uvflv")):
        fora.append("vigia com outra volta")
    if cat is not None:
        fora += [f"Forca no dano de longe (marca {f:#x})" for t, f, _ in golpes(d) if t in (2, 4) and f & 5]
        fora += [f"adaga sem a Forca no golpe de mao (marca {f:#x})" for t, f, _ in golpes(d) if cat == ADAGA and t == 1 and not f & 1]
    return fora


def perguntas(tabela):
    """{(o que se le, comparacao): linha} das perguntas com valor aberto; a primeira de cada"""
    out = {}
    for i, x in enumerate(tabela.rstrip().splitlines()[3:]):
        _, a, b, c = x.split()[:4]
        if b == "-1":
            out.setdefault((a, c), i)
    return out


def certos(linha):
    """{feitico: [(efeito, p1, p2, tempo, dura, recurso)]}"""
    forca, exc, funda = (linha.get((x, "4"), -1) for x in ("36", "37", "107"))
    se = lambda n, qual, r: (326, n, qual, 1, 0, r)  # noqa: E731
    grau = lambda g, *mais: [(321, 0, 0, 1, 0, g), *mais]  # noqa: E731
    um = (286, 1, 0, 0, 3, "")
    tres = [se(16, forca, "uvflg1"), se(18, forca, "uvflg2"), se(19, forca, "uvflg3")]
    return {"uvflg1": grau("uvflg1", um), "uvflg2": grau("uvflg2", um, se(1, exc, "uvflg3")), "uvflg3": grau("uvflg3", um), "uvflg4": grau("uvflg4", um), "uvflga": grau("uvflga", (1, 7, 1, 0, 3, "")),
            "uvflvd": tres, "uvflvq": [*tres, se(18, forca, "uvflvx"), se(19, forca, "uvflg4")], "uvflvx": [se(76, exc, "uvflg4")], "uvflvf": [se(2, funda, "uvflga")]}


def efeitos_do_feitico(d):
    """os efeitos da unica habilidade; None se o feitico nao tem a forma de um que se lanca sozinho"""
    if len(d) < 0x9A or struct.unpack_from("<H", d, 0x68)[0] != 1:
        return None
    q, = struct.unpack_from("<H", d, 0x72 + 0x1E)
    if len(d) != 0x9A + 48 * q or any(d[p + 2] != 2 or d[p + 0x12] != 100 for p in range(0x9A, len(d), 48)):
        return None
    return [(*struct.unpack_from("<H", d, p), *struct.unpack_from("<ii", d, p + 4), d[p + 12], struct.unpack_from("<I", d, p + 14)[0], d[p + 20:p + 28].split(b"\0")[0].decode("latin-1").lower()) for p in range(0x9A, len(d), 48)]


def faltas(pasta):
    l, fora, tocados = Leitor(pasta), [], 0
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        fora += [f"{n}.itm: {x}" for x in faltas_do_item(d)]
        tocados += len(d) >= 0x72 and d[:4] == b"ITM " and alvo(d) is not None
    if not tocados:
        fora.append("nenhuma arma de longe achada: a leitura nao vale")
    linha = perguntas(l.ler("splprot", "2da").decode("latin-1"))
    fora += [f"splprot.2da: falta a pergunta {x} >= n" for x in ("36", "37", "107") if (x, "4") not in linha]
    for n, certo in certos(linha).items():
        if (tem := efeitos_do_feitico(l.ler(n, "spl"))) != certo:
            fora.append(f"{n}.spl: {tem}, e o certo e {certo}")
    for n in ("uvflvd", "uvflvq", "uvflvf"):
        e = l.ler(n, "eff")
        if len(e) != 272 or struct.unpack_from("<IIIiiI", e, 0x10) != (146, 2, 0, 0, 1, 1) or e[0x30:0x38].rstrip(b"\0").decode().lower() != n:
            fora.append(f"{n}.eff: falta ou esta diferente")
    p = ler_2da(l.ler("weapprof", "2da").decode("latin-1"))[1]
    fora += [f"o texto da pericia {r} diz a Forca {k} vez(es)" for r in PERICIAS if (k := (l.txt(int(p[r]["DESC_REF"])) or "").count("18/01")) != 1]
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
