#!/usr/bin/env python3
"""conferir_arsenal.py - P7 e P173: o monte de equipamento no chao dos primeiros lugares dos dois Black Pits (componentes 730 e 1240 do univo_eet). So le.

oh9310 = Black Pits 1; oh8000 = a taverna da primeira luta do Black Pits 2; oh8100 = a sala em que a equipe acorda sem nada (a cena ohbcut03 destroi todo o equipamento).
Uso: python3 ferramentas/conferir_arsenal.py JOGO     Saida 0 = montes inteiros, com arma para toda pericia da criacao, e nenhuma tabela da area fora do lugar; 1 = falta algo.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import CATEGORIAS, Leitor, ler_itm  # noqa: E402

NOMES = {**CATEGORIAS, 4: "botas", 6: "bracais", 7: "capacete", 0x0C: "escudo"}
MINIMO = {4: 1, 6: 1, 7: 10, 0x0C: 24}


def monte(are, nome="UVARSEN"):
    """[(item, carga)] do recipiente; None se nao ha. Confere que os itens de todos os recipientes cabem na tabela"""
    co, cn, n, io = struct.unpack_from("<IHHI", are, 0x70)
    for i in range(cn):
        c = co + 0xC0 * i
        if are[c:c + 32].split(b"\0")[0].decode("latin-1").upper() == nome:
            p, q = struct.unpack_from("<II", are, c + 0x40)
            if p + q > n:
                raise ValueError("o monte aponta para fora da tabela de itens")
            return [(are[io + 20 * k:io + 20 * k + 8].split(b"\0")[0].decode("latin-1").lower(), struct.unpack_from("<H", are, io + 20 * k + 10)[0]) for k in range(p, p + q)]
    return None


LUGARES = {"oh9310": "Black Pits 1", "oh8000": "Black Pits 2, taverna", "oh8100": "Black Pits 2, onde a equipe acorda"}
ARREMESSO = {"dagg05", "ax1h04", "bdhamm03", "sper04", "dart01"}
ESTILOS = {111, 112, 113, 114}  # duas maos, escudo, uma arma, duas armas: nao sao arma


def pericias(weapprof):
    """{numero: nome} das pericias de ARMA que a criacao oferece (WEAPPROF.2DA; de 116 em diante sao vagas sem uso)"""
    linhas = [x.split() for x in weapprof.decode("latin-1").splitlines()[3:]]
    return {int(x[1]): x[0] for x in linhas if len(x) > 3 and x[1].isdigit() and 89 <= int(x[1]) <= 115 and int(x[1]) not in ESTILOS}


def julgar(leitor, area, todas):
    """([linhas], [defeitos]) de um monte"""
    are = leitor.ler(area, "are")
    itens = monte(are) if are else None
    if not itens:
        return [], ["sem o arsenal"]
    grupos, ruins, tem = {}, [], set()
    for i, carga in itens:
        d = leitor.ler(i, "itm")
        if not d:
            ruins.append(f"sem arquivo: {i}")
            continue
        x = ler_itm(d)
        tem.add(d[0x31])
        if struct.unpack_from("<H", d, 0x38)[0] > 1 and not carga:
            ruins.append(f"pilha vazia: {i}")
        grupos.setdefault(x["cat"], []).append(leitor.txt(x["ident"]) or leitor.txt(x["geral"]))
    ruins += [f"poucos: {NOMES[c]}" for c, n in MINIMO.items() if len(grupos.get(c, [])) < n]
    ruins += [f"sem arma de arremesso: {i}" for i in sorted(ARREMESSO - {i for i, _ in itens})]
    ruins += [f"sem arma para a pericia {n}" for k, n in todas.items() if k not in tem]
    return [f"{len(itens)} itens", *(f"  {NOMES.get(c, hex(c))}: {len(v)}: {', '.join(dict.fromkeys(v))}" for c, v in sorted(grupos.items()))], ruins


def main(argv=None):
    leitor = Leitor((argv or sys.argv[1:])[0])
    todas, pior = pericias(leitor.ler("weapprof", "2da")), 0
    for area, onde in LUGARES.items():
        linhas, ruins = julgar(leitor, area, todas)
        print(f"{area} ({onde}): {'FALHOU' if ruins else 'ok'}", *linhas, *(f"  DEFEITO: {x}" for x in ruins), sep="\n")
        pior |= bool(ruins)
    return int(pior or not todas)


if __name__ == "__main__":
    sys.exit(main())
