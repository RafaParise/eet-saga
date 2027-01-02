import struct
import unittest
import mesma_aparencia as m


def _make_cre(quantos, total_len=850):
    """Cria um bytes CRE simples com itens de 8 bytes cada."""
    b = bytearray(total_len)
    b[:8] = b"CRE V1.0"
    struct.pack_into("<i", b, 8, 77)
    struct.pack_into("<I", b, 0x28, 0x7F04)
    onde = 800
    struct.pack_into("<II", b, 0x2BC, onde, quantos)
    for i in range(quantos):
        b[onde + 20 * i:onde + 20 * i + 8] = f"ITEM{i}XXX".encode("latin1")
    # Byte extra em 828 para detectar estrago 1
    b[828] = ord("Z")
    return bytes(b)


class TestItens(unittest.TestCase):
    def test_estrago1_passo_alterado(self):
        """Estrago 1: muda 20 * k para 21 * k no fatiamento.
        Com passo 21, o segundo item (k=1) inclui o byte extra em 828,
        lendo "item1xxxz" em vez de "item1xxx"."""
        b = _make_cre(quantos=2)
        resultado = m.itens(b)
        self.assertEqual(resultado, {"item0xxx", "item1xxx"})

    def test_estrago2_condicao_invertida(self):
        """Estrago 2: muda 'onde + 20 * (k + 1) <= len(b)' para 'onde - 20 * (k + 1) <= len(b)'.
        A condição original impede ler o item 2 (860 > 850); a estragada permite (800-60=740 <= 850)."""
        b = _make_cre(quantos=3)
        resultado = m.itens(b)
        self.assertEqual(resultado, {"item0xxx", "item1xxx"})


if __name__ == "__main__":
    unittest.main()
