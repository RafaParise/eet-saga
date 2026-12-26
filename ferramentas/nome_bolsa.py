#!/usr/bin/env python3
"""nome_bolsa.py - P197: a placa da janela de toda bolsa mostra um nome, e nao a descricao inteira nem nada (so le).

A placa vem do nome da LOJA (tipo 5) da bolsa. Conserto: mods/univo_eet/lib/nome_bolsa.tph (componente 1300).
Uso: python3 ferramentas/nome_bolsa.py JOGO   (~5 s)   saida 0 = toda bolsa com nome de 1 a 60 letras; 1 = lista as outras
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402


def ruins(l):
    """(bolsas, [(nome do arquivo, texto da placa)]) das que tem item e placa vazia ou comprida demais"""
    itens, total, fora = set(l.nomes("itm")), 0, []
    for n in l.nomes("sto"):
        b = l.ler(n, "sto")
        if n not in itens or len(b) < 0x9C or struct.unpack_from("<I", b, 8)[0] != 5:
            continue
        i = l.ler(n, "itm")
        if len(i) < 0x72 or struct.unpack_from("<H", i, 0x1C)[0] != 36:
            continue
        total += 1
        t = l.txt(struct.unpack_from("<i", b, 0x0C)[0])
        if not 0 < len(t) <= 60:
            fora.append((n, t[:60]))
    return total, fora


def main():
    total, fora = ruins(Leitor(sys.argv[1]))
    print(f"{total} bolsas, {len(fora)} com o nome da janela errado", *(f"  {n}: {t!r}" for n, t in fora), sep="\n")
    return int(bool(fora) or not total)


if __name__ == "__main__":
    sys.exit(main())
