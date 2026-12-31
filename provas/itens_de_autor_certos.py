#!/usr/bin/env python3
"""itens_de_autor_certos.py - P341: os itens de autor que a EET decidiu mudar, em toda cópia, dão e dizem o número certo, nos dois dialog (só lê; parise-linux, 30/12/2026)
Uso: python3 itens_de_autor_certos.py JOGO     saída 0 = certo; 1 = há diferença
"""
import struct
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
sys.path[:0] = [str(EET / "ferramentas")]
from equilibrio_de_itens import ao_vestir, efeitos, nome  # noqa: E402
from lojas_itens import Leitor, ler_tlk  # noqa: E402

DIZ = {  # arquivo: (o que o texto diz, o que não pode mais dizer)
    "ax2hcm01": (["20% de chance de o alvo ficar atordoado por 1 rodada"], ["30%", "3 rodadas"]),
    "rgwhat01": (["- Resistência à Magia: +5%\n\nPeso: 1", "- Carisma: +1"], ["Parar o Tempo", "Habilidades de Carga"]),
    "t-dagg02": (["- 2 ataques por rodada"], ["ataque adicional"]),
    "cmax03": (["+1d6 de dano de frio", "10% de chance de o alvo ser completamente congelado"], ["2d6", "30%"]),
    "t-hamm01": (["- Raio duas vezes por dia", "- Convocar Raios duas vezes por dia"], ["três vezes"]),
    "platcm03": (["Peso: 70"], ["Peso: 35"]),
    "platcm04": (["Peso: 70", "+50% de Resistência ao Frio"], ["Peso: 35"]),
}


def cabecalhos(d):
    """[(tipo, cargas por dia, efeitos)] de cada habilidade do item"""
    o, n = struct.unpack_from("<IH", d, 0x64)
    r = []
    for h in range(o, o + 56 * n, 56):
        c, i = struct.unpack_from("<HH", d, h + 0x1E)
        r.append((d[h], struct.unpack_from("<H", d, h + 0x22)[0], efeitos(d, i, c)))
    return r


def medida(caso, d):
    """o que o arquivo dá, só na parte que o texto promete; efeito = (código, valor, tipo, duração, recurso, dados)"""
    cab, veste = cabecalhos(d), ao_vestir(d)
    golpe = [e for t, _c, es in cab if t == 1 for e in es]
    prob = {struct.unpack_from("<BB", d, o + 0x12) for o in range(struct.unpack_from("<I", d, 0x6A)[0], len(d) - 47, 48) if struct.unpack_from("<H", d, o)[0] in (13, 45, 142) and d[o + 2] == 2}
    return {"ax2hcm01": lambda: (sorted((e[0], e[3]) for e in golpe if e[0] in (45, 142)), prob), "rgwhat01": lambda: (cab, sorted((e[0], e[1]) for e in veste if e[0] in (6, 166))),
            "t-dagg02": lambda: [e[1:3] for e in veste if e[0] == 1], "cmax03": lambda: ([e[5] for e in golpe if e[0] == 12], prob), "t-hamm01": lambda: [c for t, c, _e in cab if t == 3]
            }.get(caso, lambda: struct.unpack_from("<I", d, 0x4C)[0])()


CERTO = {"ax2hcm01": ([(45, 6), (142, 6)], {(20, 0)}), "rgwhat01": ([], [(6, 1), (166, 5)]), "t-dagg02": [(2, 1)], "cmax03": ([(1, 6)], {(10, 0)}), "t-hamm01": [2, 2], "platcm03": 70, "platcm04": 70}


def alvos(l):
    """{arquivo: caso}: os sete, e entre as uvj* as que têm o nome de um deles; o Chapéu de Mago divide o nome com o bdhelm12, de Dragonspear, e não entra pelo nome"""
    de = {nome(l.ler(b, "itm")): b for b in DIZ if b != "rgwhat01"}
    r = {b: b for b in DIZ}
    for n in l.nomes("itm"):
        if n.startswith("uvj") and len(d := l.ler(n, "itm")) > 0x71 and nome(d) in de:
            r[n] = de[nome(d)]
    return r


def faltas(l, pasta):
    f = pasta / "lang/pt_BR/dialogf.tlk"
    tlks = {"dialog": l.tlk} | ({"dialogf": ler_tlk(f)} if f.exists() else {})
    for n, caso in alvos(l).items():
        d = l.ler(n, "itm")
        if len(d) < 0x72:
            yield f"{n}: falta o item"
            continue
        if (m := medida(caso, d)) != CERTO[caso]:
            yield f"{n}: dá {m}, devia {CERTO[caso]}"
        for q, t in tlks.items():
            txt = t[struct.unpack_from("<I", d, 0x54)[0]]
            yield from (f"{n}: o {q} não diz {x!r}" for x in DIZ[caso][0] if x not in txt)
            yield from (f"{n}: o {q} ainda diz {x!r}" for x in DIZ[caso][1] if x in txt)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        raise SystemExit(__doc__)
    jogo = Path(sys.argv[1])
    leitor = Leitor(jogo)
    f = list(faltas(leitor, jogo))
    print("\n".join(f) or f"certo: {len(alvos(leitor))} arquivos dão o número decidido e o texto diz")
    sys.exit(bool(f))
