#!/usr/bin/env python3
"""pericias.py - P327 a P330: compila a biblioteca das pericias (pericias/pericias.c), que o lancador poe no jogo quando o componente 2150 esta instalado.

Uso: python3 ferramentas/pericias.py compilar [DESTINO.so]     (padrao ~/.cache/eet-convidados/pericias.so; so recompila se o .c mudou)
     python3 ferramentas/pericias.py conferir JOGO             saida 0 = as sete magias da surpresa, a da punga, os textos e a lista dos itens de historia deste jogo no lugar, e ninguem se esconde com so uma das duas pericias; 1 = nao
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

FONTE = Path(__file__).resolve().parent / "pericias" / "pericias.c"
SO = convidados.SO.with_name("pericias.so")
MARCA = "uvsurpr0.spl"  # com ela no override o lancador liga a biblioteca
RODADA = 6
TEXTOS = {9597: "Em combate", 209597: "Em combate", 9600: "surpreendid", 224332: "surpreendid", 9601: "parad", 224334: "parad", 34143: "surpreendid", 224337: "surpreendid",
          9599: "espíritos", 209599: "espíritos", 224331: "espíritos", 103060: "espíritos do lugar avisam", 232341: "espíritos do lugar avisam", 234084: "espíritos do lugar avisam",
          45867: "encontra as armadilhas mecânicas", 224234: "encontra as armadilhas mecânicas"}


def compilar(destino=SO):
    return convidados.compilar(destino, FONTE)


def efeitos(b):
    """[(codigo, valor, modo, duracao)] da unica habilidade de uma magia"""
    h, e = struct.unpack_from("<I", b, 0x64)[0], struct.unpack_from("<I", b, 0x6A)[0]
    n, p = struct.unpack_from("<HH", b, h + 0x1E)
    return [(*struct.unpack_from("<H", b, o), *struct.unpack_from("<ii", b, o + 4), struct.unpack_from("<I", b, o + 0xE)[0]) for o in range(e + 0x30 * p, e + 0x30 * (p + n), 0x30)]


def faltas(l):
    ruim = []
    for k in range(7):
        b = l.ler(f"uvsurpr{k}", "spl")
        ef = efeitos(b) if b else []
        if not ef:
            ruim.append(f"falta a magia uvsurpr{k}")
            continue
        if [v for c, v, *_ in ef if c == 0] != ([-k] if k else []):
            ruim.append(f"uvsurpr{k} nao tira {k} de armadura")
        if (1, 0, 1, RODADA) not in ef:
            ruim.append(f"uvsurpr{k} nao tira os ataques por uma rodada")
    b = l.ler("uvpunga", "spl")
    if not b or (1, 1, 0, RODADA) not in efeitos(b):
        ruim.append("uvpunga nao da um ataque a mais por uma rodada")
    return ruim + [f"o texto {n} ainda e o antigo" for n, palavra in TEXTOS.items() if palavra not in l.txt(n)]


def lista_errada(l):
    """a lista instalada e a deste jogo? uma velha deixaria sair item de historia de componente posto depois"""
    import itens_historia
    p = l.over.get(itens_historia.NOME)
    tem, quer = set(p.read_text(encoding="ascii").split()) if p else set(), set(itens_historia.levantar(l))
    return [f"itens de historia: faltam {len(quer - tem)}, sobram {len(tem - quer)} na {itens_historia.NOME}: {sorted(quer ^ tem)[:5]}"] if tem != quer else []


def main(a):
    if a[:1] == ["compilar"] and len(a) <= 2:
        so = compilar(*map(Path, a[1:]))
        print(so or "sem gcc")
        return int(so is None)
    if a[:1] == ["conferir"] and len(a) == 2:
        import pericias_censo
        l = Leitor(Path(a[1]))
        ruim = faltas(l) + lista_errada(l) + [f"{n} se esconde so com uma das duas pericias" for n, so, si, *_ in pericias_censo.levantar(l)[2] if (so == 0) != (si == 0)]
        print(*(ruim or ["pericias: magias, textos e itens de historia no lugar"]), sep="\n")
        return int(bool(ruim))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
