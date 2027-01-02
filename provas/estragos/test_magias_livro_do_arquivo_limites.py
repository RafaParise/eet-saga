"""test_novo.py: prova que do_arquivo reprova com cada estrago"""
import unittest

import magias_livro as m


def _bloco(circulo=0, tempo=5, n=1):
    """bloco spl falso: circulo no offset 0x34, tempo no offset 0x12 (quando o=0) e n no offset 0x64+4"""
    b = bytearray(120)
    b[52:56] = int(circulo).to_bytes(4, "little")
    b[18:20] = int(tempo).to_bytes(2, "little")
    b[104] = n & 0xFF
    b[105] = (n >> 8) & 0xFF
    return bytes(b)


class TestDoArquivoContraEstragos(unittest.TestCase):
    def test_tempo_usa_offset_0x64_e_nao_101(self):
        """estrago linha 150: ler o,n de 101 em vez de 0x64 muda o tempo"""
        b = _bloco(circulo=3, tempo=5, n=1)
        resultado = m.do_arquivo(b, "")
        self.assertEqual(resultado["tempo"], 5)

    def test_circulo_usa_indice_zero_da_tupla_de_um_elemento(self):
        """estrago linha 151: [1] na tupla de um elemento estoura"""
        b = _bloco(circulo=7)
        resultado = m.do_arquivo(b, "")
        self.assertEqual(resultado["círculo"], 7)


if __name__ == "__main__":
    unittest.main()
