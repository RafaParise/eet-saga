#!/usr/bin/env python3
"""conferir_teto_arremesso.py - P300, "sem variante forte demais para o jogo": as nossas variantes passaram do degrau aprovado em alguma loja? So leitura (univo-core, 28/12/2026)

O arremesso_variantes.py --conferir da EET acusa o que FALTA na escada aprovada; aqui e o que SOBRA. Teto: sem fim, o maior degrau sem fim da ESCADA do jogo; em estoque que acaba, vale tambem o POUCO.
O jogo ja vendia municao acima da escada (44 na base de 28/12: +2 no BG1, +5 no Ribald). Isso nao e nosso: so reprova o que passa do teto e a BASE nao vendia ali, ou vendia com estoque que acabava.
Uso: python3 conferir_teto_arremesso.py JOGO [BASE]      BASE = ~/Jogos/_teste-limpo (sem o componente 2000)      ~20 s
Saida 0 = nada novo acima do teto; 1 = lista; 2 = a base ja tem o componente 2000, ou a leitura veio vazia
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
sys.dont_write_bytecode = True
import arremesso_variantes as a  # noqa: E402

BASE = Path.home() / "Jogos/_teste-limpo"


def acima(itens, vende):
    """{(jogo, item): (encantamento, sem fim, teto)} do que se vende acima do degrau aprovado"""
    out = {}
    for j in a.JOGOS:
        liso, com = a.ESCADA[j]
        farto = max(liso, *com)
        for i, lojas in vende.get(j, {}).items():
            tipo, enc, _ = itens[i]
            fim = any(lojas.values())
            teto = farto if fim else max(farto, a.POUCO.get(j, (0,))[0])
            if tipo not in a.LANCADORES and enc > teto:
                out[j, i] = enc, fim, teto
    return out


def novos(nosso, base):
    """o que passa do teto e a base nao vendia naquele jogo, ou vendia so com estoque que acaba"""
    return {k: v for k, v in nosso.items() if k not in base or v[1] and not base[k][1]}


def ler(pasta):
    itens, vende, _ = a.levantar(a.Leitor(str(pasta)))
    return (acima(itens, vende), sum(map(len, vende.values()))) if itens else ({}, 0)


def main(argv):
    if not argv or "-h" in argv or len(argv) > 2:
        return print(__doc__) or 2
    base = Path(argv[1]) if len(argv) > 1 else BASE
    if re.search(r"univo_eet.*#2000 ", (base / "WeiDU.log").read_text(encoding="utf-8", errors="replace"), re.I):
        return print(f"{base.name} ja tem o componente 2000: nao serve de base") or 2
    (nosso, n), (antes, m) = ler(argv[0]), ler(base)
    if not n or not m:
        return print("nenhuma venda lida: sem prova") or 2
    ruins = novos(nosso, antes)
    for (j, i), (enc, fim, teto) in sorted(ruins.items()):
        print(f"{j}: {i} +{enc} {'sem fim' if fim else 'em estoque que acaba'}, teto +{teto}")
    print(f"{len(ruins)} novo(s) acima do teto; {len(antes)} ja vinham na base; {n} vendas lidas")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
