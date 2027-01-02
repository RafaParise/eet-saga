import struct
import tempfile
import unittest
from pathlib import Path

import gerar_saidas as g


def criar_tlk(entradas):
    """Cria um dialog.tlk mínimo em bytes.
    entradas = lista de (offset_relativo, length, texto)
    offset_relativo é relativo ao base (início das strings)
    """
    n = len(entradas)
    # Header: "TLK V1.0" (8) + 2 bytes padding + n (4) + base (4) = 18 bytes
    # Entradas começam no offset 18, cada uma com 26 bytes
    # Em cada entrada, no offset 18 (dentro da entrada), estão o e t (offset e length da string)
    # Strings começam depois de todas as entradas: base = 18 + 26 * n
    
    base = 18 + 26 * n
    
    header = b"TLK V1.0" + b"\x00\x00" + struct.pack("<II", n, base)
    
    entradas_bin = b""
    strings_bin = b""
    
    for offset_rel, length, texto in entradas:
        entrada = bytearray(26)
        struct.pack_into("<II", entrada, 18, offset_rel, length)
        entradas_bin += entrada
        strings_bin += texto.encode("utf-8")
    
    return header + entradas_bin + strings_bin


class TestTextosEstragos(unittest.TestCase):
    """Testes que pegam os 4 estragos em gerar_saidas.textos"""

    def setUp(self):
        self.entradas = [
            (0, 4, "Ola."),
            (4, 6, "Adeus."),
            (10, 12, "Adeus mesmo."),
        ]
        self.tlk_bytes = criar_tlk(self.entradas)
        self.temp_dir = tempfile.TemporaryDirectory()
        self.jogo = Path(self.temp_dir.name)
        (self.jogo / "lang" / "pt_BR").mkdir(parents=True)
        (self.jogo / "lang" / "pt_BR" / "dialog.tlk").write_bytes(self.tlk_bytes)
        self.fala = g.textos(self.jogo)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_estrago_offset_10_para_11_le_n_base_errados(self):
        """Estrago linha 148: offset 10 -> 11 faz ler n e base errados.
        Com offset 10 correto: n=3, base aponta para strings.
        Com offset 11: lê bytes errados, n e base viram lixo."""
        self.assertEqual(self.fala(0), "Ola.")
        self.assertEqual(self.fala(1), "Adeus.")
        self.assertEqual(self.fala(2), "Adeus mesmo.")
        self.assertEqual(self.fala(3), "")
        self.assertEqual(self.fala(100), "")

    def test_estrago_ref_maior_que_n_em_vez_de_maior_ou_igual(self):
        """Estrago linha 151: ref >= n -> ref > n.
        Com >=: refs válidos são 0,1,2 (n=3). ref=3 é inválido -> "".
        Com >: ref=3 seria considerado válido (3 > 3 é False), tenta ler entrada inexistente."""
        self.assertEqual(self.fala(3), "")

    def test_estrago_offset_entrada_18_para_19_le_entrada_errada(self):
        """Estrago linha 153: offset da entrada 18+26*ref+18 -> 18+26*ref+19.
        Cada entrada tem 26 bytes. O +18 aponta para o offset da string dentro da entrada.
        O +19 lê a partir do byte errado (length em vez de offset, ou meio do offset)."""
        self.assertEqual(self.fala(0), "Ola.")
        self.assertEqual(self.fala(1), "Adeus.")
        self.assertEqual(self.fala(2), "Adeus mesmo.")

if __name__ == "__main__":
    unittest.main()
