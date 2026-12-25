#!/usr/bin/env python3
"""familiar_a_venda.py - P172: toda loja, taverna, estalagem ou templo que vende e ja tem pergaminho tem o de Encontrar Familiar (scrl6d)? So le.

Uso: python3 ferramentas/familiar_a_venda.py JOGO     Saida 0 = nenhuma sem; 1 = lista as que faltam. Recipiente (tipo 5) fica de fora.
"""
import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import TIPOS_LOJA, Leitor, ler_sto  # noqa: E402

FAMILIAR, PERGAMINHO = "scrl6d", 0x0B


def situacao(sto, pergaminhos):
    """None = nao entra na conta; senao (tipo, tem o familiar?)"""
    if len(sto) < 0x9C or sto[:8] != b"STORV1.0" or not struct.unpack_from("<I", sto, 0x10)[0] & 1:
        return None
    tipo, _, itens = ler_sto(sto)
    nomes = {i for i, estoque, infinito in itens}
    return None if tipo == 5 or not nomes & pergaminhos else (tipo, any(i == FAMILIAR and (e or s) for i, e, s in itens))


def main(argv=None):
    leitor = Leitor((argv or sys.argv[1:])[0])
    perg = {i.lower() for i in leitor.nomes("itm") if len(d := leitor.ler(i, "itm") or b"") > 0x1E and struct.unpack_from("<H", d, 0x1C)[0] == PERGAMINHO}
    conta, falta = collections.Counter(), []
    for s in sorted(leitor.nomes("sto")):
        r = situacao(leitor.ler(s, "sto") or b"", perg)
        if r:
            conta[TIPOS_LOJA.get(r[0], r[0])] += 1
            if not r[1]:
                falta.append(f"{s} ({TIPOS_LOJA.get(r[0], r[0])})")
    print(f"{sum(conta.values())} vendem pergaminho {dict(conta)}; sem o de Encontrar Familiar: {len(falta)}", *falta, sep="\n")
    return int(bool(falta) or not conta)


if __name__ == "__main__":
    sys.exit(main())
