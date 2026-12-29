#!/usr/bin/env python3
"""cadencia_de_longe.py - P342: a cadencia das armas de longe esta como o componente 2270 deixa (so le).

Uso: python3 ferramentas/cadencia_de_longe.py JOGO      saida 0 = tudo certo; 1 = lista o que falta; 2 = nao deu para ler
Confere em 100% dos itens: arco de 2 ou 3 ataques com o 177 das dez classes guerreiras DEPOIS da base (o .eff certo para cada um); nenhum lancador ou dardo que se largue acima do teto;
nenhum arco do jogador sem cadencia de arco; o texto do item sem numero maior que o do item; o Arqueiro com 5 pontos de funda; o texto das duas pericias de arco e o do Arqueiro.
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402
from medir_classes import ATAQUES, ler_2da  # noqa: E402

GUERREIROS = (2, 6, 7, 8, 9, 10, 12, 16, 17, 18)
TETO = {0x0F: 3, 0x1B: 2, 0x12: 2, 0x18: 4}  # categoria do item: ataques por rodada
TREINO = {2: "uvarcp", 3: "uvarct"}  # base do arco: o .eff do guerreiro
VALOR = {"uvarcp": 7, "uvarct": 8}  # codigos do motor: um e meio, dois e meio


def vestir(d):
    """[(efeito, p1, p2, tempo, recurso)] do que vale por estar na mao, na ordem do arquivo"""
    e, i, n = struct.unpack_from("<IHH", d, 0x6A)
    return [(*struct.unpack_from("<H", d, p), *struct.unpack_from("<ii", d, p + 4), d[p + 12], res(d[p + 20:p + 28]).lower()) for p in range(e + 48 * i, e + 48 * (i + n), 48) if p + 48 <= len(d)]


def faltas_do_item(d, texto):
    """o que esta errado neste item"""
    if d[:4] != b"ITM " or len(d) < 0x72 or (cat := struct.unpack_from("<H", d, 0x1C)[0]) not in TETO:
        return []
    ef, fora = vestir(d), []
    onde = [k for k, x in enumerate(ef) if x[0] == 1 and x[2] == 1]
    base = ATAQUES.get(ef[onde[-1]][1], ef[onde[-1]][1]) if onde else None
    larga = struct.unpack_from("<I", d, 0x18)[0] & 4  # a arma que um feitico cria nao se larga, e a conta dela e a do feitico (P336)
    if base and base > TETO[cat] and larga:
        fora.append(f"{base} ataques, e o teto e {TETO[cat]}")
    for n in re.findall(r"(\d+) ataques por rodada", texto):
        if base and int(n) > base:
            fora.append(f"o texto diz {n} ataques e o item da {base}")
    if cat != 0x0F:
        return fora
    if base is None and larga:
        fora.append("arco sem cadencia de arco")
    treino = [(k, *x) for k, x in enumerate(ef) if x[0] == 177 and x[4] in VALOR]
    if base in TREINO:
        if sorted(x[2] for x in treino) != list(GUERREIROS) or any(x[1:] != (177, x[2], 5, 2, TREINO[base]) or x[0] < onde[-1] for x in treino):
            fora.append(f"o treino do guerreiro nao esta certo ({len(treino)} de {len(GUERREIROS)})")
    elif treino:
        fora.append("177 de treino num arco que nao e de 2 nem de 3")
    return fora


def faltas(pasta):
    l, fora = Leitor(pasta), []
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        t = struct.unpack_from("<i", d, 0x54)[0] if len(d) >= 0x72 else -1
        fora += [f"{n}.itm: {x}" for x in faltas_do_item(d, (l.txt(t) or "") if t > 0 else "")]
    for n, v in VALOR.items():
        e = l.ler(n, "eff")
        if len(e) != 272 or struct.unpack_from("<IIIiiI", e, 0x10) != (1, 1, 0, v, 1, 2) or struct.unpack_from("<H", e, 0x2C)[0] != 100:
            fora.append(f"{n}.eff: falta ou esta diferente")
    p = ler_2da(l.ler("weapprof", "2da").decode("latin-1"))[1]
    if p["SLING"]["FERALAN"] != "5":
        fora.append(f"weapprof.2da: Arqueiro com {p['SLING']['FERALAN']} pontos de funda, e nao 5")
    for r in ("LONGBOW", "SHORTBOW"):
        if "um ataque e meio" not in (l.txt(int(p[r]["DESC_REF"])) or ""):
            fora.append(f"o texto da pericia {r} nao diz de quanto o guerreiro parte")
    if "bestas e fundas" not in (l.txt(25209) or ""):
        fora.append("o texto do Arqueiro nao fala da funda")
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
