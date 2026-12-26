"""Item que sai do baú dele é perda, mesmo que apareça no vizinho (26/12: o 1410 pôs os três no baú errado e a conta por área não viu). Sem jogo."""
import struct

import baus_originais as bo


def area(*baus):
    b, itens = bytearray(0x11C + 192 * len(baus)), []
    for k, (nome, lista) in enumerate(baus):
        o = 0x11C + 192 * k
        b[o:o + len(nome)] = nome.encode()
        struct.pack_into("<HH", b, o + 32, 100 * k, 50)
        struct.pack_into("<II", b, o + 0x40, len(itens), len(lista))
        itens += lista
    struct.pack_into("<IHHI", b, 0x70, 0x11C, len(baus), len(itens), len(b))
    return bytes(b) + b"".join(i.encode().ljust(20, b"\0") for i in itens)


def test_item_trocado_e_perda():
    antes = area(("Mesa", ["bow05", "potn08"]), ("Caixa", ["bow05"]))
    assert bo.perdas(antes, area(("Mesa", ["bow03", "potn08"]), ("Caixa", ["bow03"]))) == [("BOW05", 2, ["Mesa", "Caixa"])]


def test_item_no_bau_vizinho_e_perda():
    antes = area(("Mesa", ["bow05"]), ("Caixa", []))
    assert bo.perdas(antes, area(("Mesa", []), ("Caixa", ["BOW05"]))) == [("BOW05", 1, ["Mesa"])]


def test_item_que_ganha_companhia_nao_e_perda():
    assert bo.perdas(area(("Mesa", ["bow05"])), area(("Mesa", ["bow03", "BOW05"]))) == []


def test_lugar_vazio_nao_e_item():
    assert bo.perdas(area(("Mesa", [""])), area(("Mesa", []))) == []


def test_bau_que_mudou_de_lugar_ou_de_ordem_e_o_mesmo():
    antes = area(("Mesa", ["bow05"]), ("Caixa", ["potn08"]))
    movido = bytearray(antes)
    struct.pack_into("<HH", movido, 0x11C + 32, 0, 16)
    assert bo.perdas(antes, bytes(movido)) == []
    trocada = bytearray(area(("Caixa", ["potn08"]), ("Mesa", ["bow05"])))
    struct.pack_into("<HH", trocada, 0x11C + 32, 100, 50)
    struct.pack_into("<HH", trocada, 0x11C + 192 + 32, 0, 50)
    assert bo.perdas(antes, bytes(trocada)) == []
