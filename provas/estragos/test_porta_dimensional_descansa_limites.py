"""Testes para a função descansa - pega estragos conhecidos"""
import struct
import unittest
import porta_dimensional as pd


def faz_are(marca=0, tipo=0, extra=b""):
    """Cria um blob ARE mínimo com marca no offset 0x14 e tipo no offset 0x48."""
    base = bytearray(b"AREAV1.0" + b"\0" * 12)
    base += struct.pack("<I", marca)
    base += b"\0" * (0x48 - 0x18)
    base += struct.pack("<H", tipo)
    base += extra
    return bytes(base)


class TestDescansa(unittest.TestCase):
    def test_descansa_cidade_sem_estalagem_marca_bit0_nao_proibe(self):
        """Cidade (tipo & 8) sem estalagem (tipo & 0x80) e sem proibir gravar (marca & 1 = 0) -> False."""
        d = faz_are(marca=0, tipo=8)
        self.assertFalse(pd.descansa(d))

    def test_descansa_estalagem_sem_cidade(self):
        """Não cidade (tipo & 8 = 0), com estalagem (tipo & 0x80), sem proibir gravar -> True."""
        d = faz_are(marca=0, tipo=0x80)
        self.assertTrue(pd.descansa(d))

    def test_descansa_proibe_gravar(self):
        """Marca & 1 = 1 -> sempre False, independente do tipo."""
        d = faz_are(marca=1, tipo=0x80)
        self.assertFalse(pd.descansa(d))

    def test_estrago_offset_73_tipo_diferente_muda_resultado(self):
        """Estrago: lê tipo no offset 73 em vez de 72.
        Correto lê uint16 em 72-73. Estragado lê uint16 em 73-74.
        Bytes 72-73 = 0x0008 (tipo=8 -> False). Bytes 73-74 = 0x0080 (tipo=128 -> True)."""
        extra = bytes([0x08, 0x00, 0x80])
        d = faz_are(marca=0, tipo=8, extra=extra)
        self.assertFalse(pd.descansa(d), "código correto deve dar False com tipo=8")

    def test_estrago_129_bit0_muda_resultado(self):
        """Estrago: 0x80 -> 129 (verifica bits 7 e 0 em vez de só bit 7).
        Tipo = 9 (0b1001): bit 3 (cidade) e bit 0 setados, bit 7 (estalagem) NÃO.
        Correto: False. Estragado: True."""
        d = faz_are(marca=0, tipo=9)
        self.assertFalse(pd.descansa(d), "código correto deve dar False com tipo=9")


if __name__ == "__main__":
    unittest.main()
