import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import molde_personagens as mp  # noqa: E402


def cre(itens, prof, v2=True):
    """itens: {posicao: (item, quantidade)}; prof: {tipo: pontos}."""
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    d[0x33] = 1 if v2 else 0
    d[0x234:0x237] = bytes((3, 1, 1))
    slots, corpo = [-1] * 40, b""
    for i, (pos, (item, qtd)) in enumerate(itens.items()):
        slots[mp.POSICOES.index(pos)] = i
        corpo += struct.pack("<8sHHHHI", item.encode(), 0, qtd, 0, 0, 0)
    efeitos = b""
    for tipo, pontos in prof.items():
        e = bytearray(264 if v2 else 48)
        if v2:
            struct.pack_into("<I", e, 0x08, 233)
            struct.pack_into("<iI", e, 0x14, pontos, tipo)
        else:
            struct.pack_into("<H", e, 0, 233)
            struct.pack_into("<iI", e, 4, pontos, tipo)
        efeitos += e
    osl = len(d)
    oit = osl + 80
    struct.pack_into("<5I", d, 0x2B8, osl, oit, len(itens), oit + len(corpo), len(prof))
    return bytes(d) + struct.pack("<40h", *slots) + corpo + efeitos


def cre_dup(itens, prof, v2=True):
    """Como cre, mas prof e lista de (tipo, pontos) que pode repetir tipo."""
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    d[0x33] = 1 if v2 else 0
    d[0x234:0x237] = bytes((3, 1, 1))
    slots, corpo = [-1] * 40, b""
    for i, (pos, (item, qtd)) in enumerate(itens.items()):
        slots[mp.POSICOES.index(pos)] = i
        corpo += struct.pack("<8sHHHHI", item.encode(), 0, qtd, 0, 0, 0)
    efeitos = b""
    for tipo, pontos in prof:
        e = bytearray(264 if v2 else 48)
        if v2:
            struct.pack_into("<I", e, 0x08, 233)
            struct.pack_into("<iI", e, 0x14, pontos, tipo)
        else:
            struct.pack_into("<H", e, 0, 233)
            struct.pack_into("<iI", e, 4, pontos, tipo)
        efeitos += e
    osl = len(d)
    oit = osl + 80
    struct.pack_into("<5I", d, 0x2B8, osl, oit, len(itens), oit + len(corpo), len(prof))
    return bytes(d) + struct.pack("<40h", *slots) + corpo + efeitos


def cre_item8_campo1():
    """CRE com item de 8 caracteres e byte nao-nulo logo depois do nome."""
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    d[0x33] = 1
    d[0x234:0x237] = bytes((3, 1, 1))
    slots = [-1] * 40
    slots[9] = 0  # arma1
    nome = b"ESPADA1X"  # exatamente 8 caracteres
    item = nome + struct.pack("<H", 1) + struct.pack("<H", 0) + struct.pack("<H", 0) + struct.pack("<H", 0) + struct.pack("<I", 0)
    osl = len(d)
    oit = osl + 80
    struct.pack_into("<5I", d, 0x2B8, osl, oit, 1, oit + 20, 0)
    return bytes(d) + struct.pack("<40h", *slots) + item


def cre_classe_627():
    """CRE com classe em 0x273 (627) diferente do byte 628."""
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    d[0x33] = 1
    d[0x234:0x237] = bytes((3, 1, 1))
    d[0x273] = 5  # classe
    osl = len(d)
    oit = osl + 80
    struct.pack_into("<5I", d, 0x2B8, osl, oit, 0, oit, 0)
    return bytes(d) + struct.pack("<40h", *[-1] * 40)


class LerCreEstragos(unittest.TestCase):
    def test_ler_cre_nome_item_de_8_caracteres_nao_pega_byte_vizinho(self):
        r = mp.ler_cre(cre_item8_campo1())
        self.assertEqual(r["itens"], {"arma1": ("espada1x", 0)})

    def test_ler_cre_proficiencia_repetida_maior_ganha(self):
        r = mp.ler_cre(cre_dup({"arma1": ("SW1H41", 0)}, [(90, 3), (90, 1)]))
        self.assertEqual(r["prof"], {90: 3})

    def test_ler_cre_proficiencia_zero_nao_vira_um(self):
        r = mp.ler_cre(cre({"arma1": ("SW1H41", 0)}, {90: 0}))
        self.assertEqual(r["prof"], {90: 0})

    def test_ler_cre_classe_usa_0x273_nao_628(self):
        r = mp.ler_cre(cre_classe_627())
        self.assertEqual(r["classe"], 5)


if __name__ == "__main__":
    unittest.main()
