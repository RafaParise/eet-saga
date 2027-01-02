import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bastarda2m as m


def item(carga=0, flags=0x6C):
    b = bytearray(0x72 + 0x38 + 0x30)
    b[:8] = b"ITM V1  "
    struct.pack_into("<I", b, 0x18, flags)
    struct.pack_into("<H", b, 0x1C, 20)
    b[0x31] = 89
    struct.pack_into("<IHIHH", b, 0x64, 0x72, 1, 0x72 + 0x38, 0, 1)
    h = 0x72
    b[h], b[h + 0x12], b[h + 0x16], b[h + 0x18] = 1, 6, 4, 2
    struct.pack_into("<H", b, h + 0x22, carga)
    struct.pack_into("<H", b, 0x72 + 0x38, 7)
    return bytes(b)


class TestComTroca(unittest.TestCase):
    """Testes para a função com_troca que detectam estragos."""

    def test_carga_ilimitada_no_header(self):
        """Linha 61: carga no header da habilidade deve ser 0 (ilimitada), não 1."""
        original = item()
        resultado = m.com_troca(original, "sw1h02", "uv2m001", "ISW2H01", "uv2m001")
        fim = 0x72 + 0x38
        carga_offset = fim + 0x22
        self.assertEqual(resultado[carga_offset], 0,
            f"carga no header deveria ser 0, é {resultado[carga_offset]}")

    def test_potencia_efeito_zero(self):
        """Linha 64 (1º estrago): potência do efeito (offset 3) deve ser 0, não 1."""
        original = item()
        resultado = m.com_troca(original, "sw1h02", "uv2m001", "ISW2H01", "uv2m001")
        oe_orig = struct.unpack_from("<I", original, 0x6A)[0]
        fim = 0x72 + 0x38
        oe_novo = oe_orig + 0x38 if oe_orig >= fim else fim
        for k in range(3):
            off = oe_novo + k * 0x30 + 3
            self.assertEqual(resultado[off], 0,
                f"potência do efeito {k} deveria ser 0, é {resultado[off]}")

    def test_save_bonus_1_zero(self):
        """Linha 64 (2º estrago): save_bonus_1 (offset 14) deve ser 0, não 1."""
        original = item()
        resultado = m.com_troca(original, "sw1h02", "uv2m001", "ISW2H01", "uv2m001")
        oe_orig = struct.unpack_from("<I", original, 0x6A)[0]
        fim = 0x72 + 0x38
        oe_novo = oe_orig + 0x38 if oe_orig >= fim else fim
        for k in range(3):
            off = oe_novo + k * 0x30 + 14
            val = struct.unpack_from("<I", resultado, off)[0]
            self.assertEqual(val, 0, f"save_bonus_1 do efeito {k} deveria ser 0, é {val}")

    def test_save_bonus_2_zero(self):
        """Linha 64 (3º estrago): save_bonus_2 (offset 19) deve ser 0, não 1."""
        original = item()
        resultado = m.com_troca(original, "sw1h02", "uv2m001", "ISW2H01", "uv2m001")
        oe_orig = struct.unpack_from("<I", original, 0x6A)[0]
        fim = 0x72 + 0x38
        oe_novo = oe_orig + 0x38 if oe_orig >= fim else fim
        for k in range(3):
            off = oe_novo + k * 0x30 + 19
            val = struct.unpack_from("<B", resultado, off)[0]
            self.assertEqual(val, 0, f"save_bonus_2 do efeito {k} deveria ser 0, é {val}")

    def test_bonus_salvacao_zero(self):
        """Linha 64 (3º estrago): bônus de salvamento (offset 36) deve ser 0, não 1."""
        original = item()
        resultado = m.com_troca(original, "sw1h02", "uv2m001", "ISW2H01", "uv2m001")
        oe_orig = struct.unpack_from("<I", original, 0x6A)[0]
        fim = 0x72 + 0x38
        oe_novo = oe_orig + 0x38 if oe_orig >= fim else fim
        for k in range(3):
            off = oe_novo + k * 0x30 + 36
            val = struct.unpack_from("<i", resultado, off)[0]
            self.assertEqual(val, 0, f"savebonus do efeito {k} deveria ser 0, é {val}")


if __name__ == "__main__":
    unittest.main()
