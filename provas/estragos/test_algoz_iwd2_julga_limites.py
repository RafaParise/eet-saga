"""test_novo.py - provas para estragos da ferramenta"""
import struct
import unittest

import algoz_iwd2 as f


def montar_item(efeitos, tipo_item=16):
    """Monta um item .itm com a lista de efeitos dada.

    efeitos: lista de tuplas (opcode, tipo, param1, param2, nome, param_final)
    tipo_item: valor do campo tipo do item (0x1C)
    """
    d = bytearray(0x300)
    d[0:4] = b"ITM "
    d[0x1C:0x1E] = struct.pack("<H", tipo_item)
    d[0x3A:0x42] = b"IDAGGM0\x00"

    ph = 0x100
    nh = 0
    pf = 0x100
    i = 0
    n = len(efeitos)
    struct.pack_into("<IHIHH", d, 0x64, ph, nh, pf, i, n)

    for k, (opcode, tipo, p1, p2, nome, pf_val) in enumerate(efeitos):
        o = pf + 48 * k
        struct.pack_into("<H", d, o, opcode)
        d[o + 2] = tipo
        struct.pack_into("<i", d, o + 4, p1)
        struct.pack_into("<i", d, o + 8, p2)
        nb = nome.encode("latin-1")
        d[o + 20:o + 28] = nb + b"\x00" * (8 - len(nb))
        struct.pack_into("<i", d, o + 44, pf_val)

    return bytes(d)


class TestEstrago1OffsetErrado(unittest.TestCase):
    """Linha 23: o+44 certo vs o-44 estragado. O campo x[5] muda."""

    def test_offset_errado_nao_detecta_dono(self):
        """Efeito 178 tipo 1 com param_final=2 em o+44, mas 0 em o-44."""
        # Efeito 326 uvalg1 com param1=142, param2=104: entra no if da linha 25
        # mas nao gera erro na linha 28 (so verifica uvalg2)
        # Efeito 178 tipo 1 com param_final=2: dono detectado na versao certa
        d = montar_item([
            (326, 142, 142, 104, "uvalg1", 0),
            (178, 1, 1, 0, "", 2),
        ])
        # Versao certa: x[5] = valor em o+44 = 2 -> dono detectado, sem erro
        # Versao estragada: x[5] = valor em o-44 = 0 (header) -> dono nao detectado, erro
        resultado = f.julga("test", d)
        self.assertEqual(resultado, [], "offset errado nao detecta dono")


class TestEstrago2LogicInversa(unittest.TestCase):
    """Linha 24: == "zzl6ma" certo vs != "zzl6ma" estragado."""

    def test_logic_inversa_nao_detecta_zzl6ma(self):
        """Item que chama ZZL6MA: versao certa detecta, estragada nao."""
        d = montar_item([
            (177, 0, 0, 0, "zzl6ma", 0),
        ])
        resultado = f.julga("test", d)
        self.assertNotEqual(resultado, [], "codigo certo deve detectar ZZL6MA")


class TestEstrago3LogicInversaDono(unittest.TestCase):
    """Linha 26: x[0] == 178 certo vs x[0] != 178 estragado."""

    def test_logic_inversa_nao_detecta_dono(self):
        """Efeito 178 tipo 1 com x[5]==2: versao certa detecta dono, estragada nao."""
        d = montar_item([
            (326, 142, 142, 104, "uvalg1", 0),
            (178, 1, 1, 0, "", 2),
        ])
        resultado = f.julga("test", d)
        # Versao certa: dono detectado (x[0]==178), len(dono)==1, sem erro
        # Versao estragada: filtro pega efeitos != 178, dono vazio, erro "0 efeito(s) de +2 no dono"
        self.assertEqual(resultado, [], "logica invertida nao detecta dono")


class TestEstrago4LogicInversaTipo(unittest.TestCase):
    """Linha 29: tipo == 16 certo vs tipo != 16 estragado."""

    def test_logic_inversa_nao_detecta_resistencia(self):
        """Item tipo 17 (nao 16), IDAGGM0, efeito 166 tipo 10: estragada detecta, certa nao."""
        d = montar_item([
            (166, 10, 10, 0, "", 0),
        ], tipo_item=17)
        resultado = f.julga("test", d)
        # Versao certa: tipo!=16, nao entra no if, sem erro
        # Versao estragada: tipo!=16, entra no if, detecta "resistencia a magia 10, devia ser 5"
        self.assertEqual(resultado, [], "tipo errado nao deve entrar no if")


if __name__ == "__main__":
    unittest.main()
