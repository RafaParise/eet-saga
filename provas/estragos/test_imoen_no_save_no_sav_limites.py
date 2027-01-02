"""test_novo.py - prova os estragos de no_sav (01/01/2027)"""
import struct
import unittest
import zlib

import imoen_no_save as m


def cre(nome, **var):
    c = bytearray(0x2D4)
    c[0x33] = 1
    c[0x280:0x280 + len(nome)] = nome.encode()
    c[0x248:0x24F] = b"BDIMOEN"
    struct.pack_into("<II", c, 0x2C4, 0x2D4, len(var) + 1)
    c += bytes(264)
    for k, v in var.items():
        e = bytearray(264)
        struct.pack_into("<I", e, 8, 187)
        struct.pack_into("<I", e, 0x14, v)
        e[0xA0:0xA0 + len(k)] = k.encode()
        c += e
    return bytes(c)


def cre_curta(nome):
    """criatura de exatamente 0x2D4 (724) bytes, sem efeitos"""
    c = bytearray(0x2D4)
    c[0x33] = 1
    c[0x280:0x280 + len(nome)] = nome.encode()
    c[0x248:0x24F] = b"BDIMOEN"
    struct.pack_into("<II", c, 0x2C4, 0, 0)
    return bytes(c)


def montar_area(criaturas):
    at = 0x200
    quantos = len(criaturas)
    d = bytearray(0x200)
    struct.pack_into("<IH", d, 0x54, at, quantos)
    tabela = bytearray(272 * quantos)
    offset = at + 272 * quantos
    for i, cre_bytes in enumerate(criaturas):
        struct.pack_into("<II", tabela, i * 272 + 0x88, offset, len(cre_bytes))
        offset += len(cre_bytes)
    return bytes(d + tabela + b"".join(criaturas))


def montar_sav(entradas):
    """entradas: lista de (nome_are, bytes_da_area_descomprimida)"""
    partes = [b"SAV V1.0"]
    for nome, d in entradas:
        nome_b = nome.encode() + b"\0"
        z = zlib.compress(d)
        partes.append(struct.pack("<I", len(nome_b)))
        partes.append(nome_b)
        partes.append(struct.pack("<II", 1, len(z)))
        partes.append(z)
    return b"".join(partes)


class TestEstragoLinha45(unittest.TestCase):
    """tam deve ser lido 4 bytes depois do nome, nao 5"""

    def test_tam_lido_na_posicao_certa(self):
        c = cre("imoen2", **{"K#PARTYSOD": 1})
        area = montar_area([c])
        sav = montar_sav([("BD0103.are", area)])
        resultado = list(m.no_sav(sav))
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0]["area"], "BD0103")
        self.assertEqual(resultado[0]["proprias"], {"K#PARTYSOD": 1})


class TestEstragoLinha49(unittest.TestCase):
    """range deve multiplicar 272 por quantos, nao somar"""

    def test_tres_criaturas_na_mesma_area(self):
        c1 = cre("imoen2", **{"K#PARTYSOD": 1})
        c2 = cre("minsc", **{"K#HP": 50})
        c3 = cre("jaheira", **{"K#AC": 0})
        area = montar_area([c1, c2, c3])
        sav = montar_sav([("BD0103.are", area)])
        resultado = list(m.no_sav(sav))
        self.assertEqual(len(resultado), 3)
        nomes = sorted(c["nome"] for c in resultado)
        self.assertEqual(nomes, ["imoen2", "jaheira", "minsc"])


class TestEstragoLinha51(unittest.TestCase):
    """ct >= 0x2D4 (724) aceita criatura de exatamente 724 bytes"""

    def test_criatura_de_724_bytes_esta_na_area(self):
        c = cre_curta("imoen2")
        area = montar_area([c])
        sav = montar_sav([("BD0103.are", area)])
        resultado = list(m.no_sav(sav))
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0]["nome"], "imoen2")


class TestEstragoLinha53(unittest.TestCase):
    """p deve avancar 8 + tam, nao 9 + tam"""

    def test_duas_areas_no_sav(self):
        c1 = cre("imoen2", **{"K#PARTYSOD": 1})
        c2 = cre("minsc", **{"K#HP": 50})
        area1 = montar_area([c1])
        area2 = montar_area([c2])
        sav = montar_sav([("BD0103.are", area1), ("AR0405.are", area2)])
        resultado = list(m.no_sav(sav))
        self.assertEqual(len(resultado), 2)
        areas = sorted(c["area"] for c in resultado)
        self.assertEqual(areas, ["AR0405", "BD0103"])


if __name__ == "__main__":
    unittest.main()
