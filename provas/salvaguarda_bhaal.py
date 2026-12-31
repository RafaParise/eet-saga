#!/usr/bin/env python3
"""salvaguarda_bhaal.py - 1610: no Legado de Bhaal, inimigo com salvaguarda de 0 a 4 falhava quase sempre (EE_Fixpack 270; univo-core, 26/12/2026)

A dificuldade tira 5 de cada salvaguarda da ficha, e o motor le esse numero SEM sinal: 3 - 5 = 254, aparado para 20. O chefe mais resistente vira o mais fragil.
Conserto: a ficha guarda 5 e um efeito permanente (33 a 37) da a diferenca. Na dificuldade normal o total e o mesmo; no Legado fica S - 5, como era para ser.
Fora: quem a dificuldade nao toca (bandeira 22), os recrutaveis (a salvaguarda deles muda com o nivel; quem so tem o nome de um deles e luta contra a equipe entra) e quem usa item que FIXA a salvaguarda (o Matador: 2).
Uso: python3 salvaguarda_bhaal.py medir JOGO            quantas fichas ainda caem no defeito (saida 0 = nenhuma; 1 = ha)
     python3 salvaguarda_bhaal.py montar JOGO PASTA     escreve em PASTA as fichas consertadas, para um COPY do WeiDU
Prova em jogo: provar_salvaguarda.py. A bateria final da EET chama este arquivo com "medir" (portao salvaguarda): nao mudar o nome nem a acao sem avisar la.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import gerar_dificuldade as g  # noqa: E402

TIRA = 5
LUGARES = {0x54: 33, 0x55: 34, 0x56: 35, 0x57: 36, 0x58: 37}  # morte, varinha, metamorfose, sopro, magia: lugar na ficha e operacao


def baixas(b):
    return [z for z in LUGARES if b[z] < TIRA]


def consertar(b):
    """a ficha com 5 no lugar de cada salvaguarda menor, e a diferenca num efeito permanente"""
    for z in baixas(b):
        falta, onde = TIRA - b[z], b[0x33]
        b = bytearray(g.marcar(bytes(b), 0, LUGARES[z]))
        b[z] = TIRA
        o, q = struct.unpack_from("<II", b, 0x2C4)
        struct.pack_into("<i", b, o + (264 * (q - 1) + 0x14 if onde else 48 * (q - 1) + 4), falta)
        b = bytes(b)
    return bytes(b)


def fixa(item):
    """o item poe um valor na salvaguarda (parametro 2 = 1), em vez de somar?"""
    if len(item) < 0x72:
        return False
    o, = struct.unpack_from("<I", item, 0x6A)
    return any(struct.unpack_from("<H", item, z)[0] in LUGARES.values() and struct.unpack_from("<I", item, z + 8)[0] == 1 for z in range(o, len(item) - 47, 48))


def itens(b):
    o, q = struct.unpack_from("<II", b, 0x2BC)
    return {b[z:z + 8].split(b"\0")[0].decode("latin1").lower() for z in range(o, o + 20 * q, 20)}


def so_tem_o_nome(b, k):
    """o nome de roteiro e de recrutavel, mas esta ficha luta contra a equipe: hostil (255), ou a conversa dela nao leva ninguem para a equipe. Sem conversa que se leia, vale como recrutavel: consertar um deles por engano deixaria a diferenca para sempre.
    A conversa sozinha nao basta: a Caelar inimiga (bdcaela2) usa a mesma da recrutavel (31/12/2026, achado da EET)"""
    if b[0x270] == 255:
        return True
    d = b[0x2CC:0x2D4].split(b"\0")[0].decode("latin1")
    try:
        conversa = k.ler(d, "dlg") if d and d.lower() != "none" else None
    except (FileNotFoundError, KeyError):
        conversa = None
    return bool(conversa) and b"joinparty" not in conversa.lower()


def fichas(k):
    """(nome, ficha) de quem cai no defeito"""
    fora = set(g.recrutaveis(k))
    fixam = {n.lower() for n in k.nomes("itm") if fixa(k.ler(n, "itm") or b"")}
    for n in k.nomes("cre"):
        try:
            b = k.ler(n, "cre")
        except (FileNotFoundError, KeyError):
            continue
        if b and g.faixa(b, ()) is not None and baixas(b) and (g.faixa(b, fora) is not None or so_tem_o_nome(b, k)) and not itens(b) & fixam:
            yield n, b


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=["medir", "montar"])
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    a = ap.parse_args(argv)
    achadas = list(fichas(g.Leitor(a.jogo)))
    if a.acao == "medir":
        print(f"{len(achadas)} fichas com salvaguarda menor que {TIRA}: no Legado de Bhaal ela vira 20")
        return int(bool(achadas))
    if not a.pasta:
        ap.error("montar pede a PASTA")
    a.pasta.mkdir(parents=True, exist_ok=True)
    if any(a.pasta.iterdir()):
        ap.error(f"{a.pasta} nao esta vazia")
    for n, b in achadas:
        (a.pasta / f"{n}.cre").write_bytes(consertar(b))
    print(f"{len(achadas)} fichas em {a.pasta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
