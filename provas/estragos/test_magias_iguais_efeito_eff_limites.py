import struct
import unittest

import magias_iguais as g


class TestEfeitoEffEstragos(unittest.TestCase):
    """Provas que o estragos em efeito_eff são detectados."""

    def setUp(self):
        """Cria um buffer .EFF V2.0 válido para testes."""
        # Header V2.0: 0x10-0x23 (magic, version, flags, etc.)
        # Nosso buffer precisa ter pelo menos até 0x48 para ler esp
        self.d = bytearray(0x60)
        # Preencher com valores conhecidos
        # Offset 0x10: v = (op, alvo, ?, p1, p2) - 3 ints + 2 shorts
        struct.pack_into("<IIIi", self.d, 0x10, 100, 200, 0, 50)  # op=100, alvo=200, p1=50
        struct.pack_into("<H", self.d, 0x20, 30)  # p2=30
        # Offset 0x24: quando, dur
        struct.pack_into("<Ii", self.d, 0x24, 10, 100)
        # Offset 0x2C: pct (2 shorts)
        struct.pack_into("<HH", self.d, 0x2C, 50, 60)
        # Offset 0x30-0x37: res string (8 bytes)
        self.d[0x30:0x38] = b"resist\x00\x00"
        # Offset 0x38: dados, lados, sv, sb
        struct.pack_into("<iiii", self.d, 0x38, 10, 6, 1000, 2000)
        # Offset 0x48: esp (1 int)
        struct.pack_into("<I", self.d, 0x48, 999)

    def test_efeito_eff_op_correto(self):
        """Prova que op=v[0] está correto; estraga para op=v[1]."""
        # Com op=v[0], o resultado tem op=100
        # Com op=v[1], o resultado tem op=200 (o alvo)
        resultado = g.efeito_eff(bytes(self.d))
        self.assertEqual(resultado["op"], 100, "op deve ser v[0]=100, não v[1]=200")

    def test_efeito_eff_esp_correto(self):
        """Prova que esp=struct.unpack_from('<I', d, 0x48)[0] está correto; estraga para [1]."""
        # O buffer tem 0x60 bytes, então 0x48+4=0x4C está dentro
        # Mas 0x48+8=0x50 também está dentro
        # O problema é que [1] lê o próximo inteiro, que é diferente de [0]
        # Vamos criar um buffer onde os dois inteiros são diferentes
        self.d[0x48:0x50] = struct.pack("<II", 999, 888)
        resultado = g.efeito_eff(bytes(self.d))
        self.assertEqual(resultado["esp"], 999, "esp deve ser o primeiro inteiro em 0x48, não o segundo")


if __name__ == "__main__":
    unittest.main()
