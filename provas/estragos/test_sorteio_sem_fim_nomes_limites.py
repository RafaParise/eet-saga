import unittest
import sorteio_sem_fim as s


def _buffer(itens):
    """Cada item: 7 chars + null, ocupando exatamente 8 bytes."""
    return b"".join(item.encode("latin-1").ljust(7, b"\0") + b"\0" for item in itens)


class TestNomes(unittest.TestCase):

    def test_estrago_limite_11(self):
        """min(n,10) vs min(n,11): com n=11 e 11 itens, original retorna 10, estrago 11."""
        d = _buffer([f"item{i:02d}" for i in range(11)])
        resultado = s.nomes(d, 0, 11)
        self.assertEqual(len(resultado), 10)
        self.assertEqual(resultado, [f"item{i:02d}" for i in range(10)])

    def test_estrago_ultimo_byte(self):
        """o+8*i+8 vs o+8*i+9: byte extra (indice 8) nao e \0, muda o nome lido."""
        d = b"abcdefghi\0"
        resultado = s.nomes(d, 0, 1)
        self.assertEqual(resultado, ["abcdefgh"])

    def test_estrago_posicao_inicial(self):
        """o+8*i+8 vs o+i+16: com i=0, estrago le a partir do byte 16 (terceiro item)."""
        d = _buffer(["aaaaaaa", "bbbbbbb", "ccccccc"])
        resultado = s.nomes(d, 0, 2)
        self.assertEqual(resultado, ["aaaaaaa", "bbbbbbb"])

if __name__ == "__main__":
    unittest.main()
