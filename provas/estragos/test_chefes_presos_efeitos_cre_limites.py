"""Testes mutantes para efeitos_cre - prova estragos que quebram a função"""
import struct
import unittest
import chefes_presos as c


class TestEfeitosCreMutante(unittest.TestCase):
    """Prova estragos na função efeitos_cre"""

    def _criar_cre_48(self, offset, n, efeitos):
        """Cria um CRE válido com formato 48-byte de efeitos."""
        tamanho = max(0x2CC, offset + 48 * n)
        d = bytearray(tamanho)
        struct.pack_into("<II", d, 0x2C4, offset, n)
        d[0x33] = 0
        for i, (tipo, p1, p2) in enumerate(efeitos):
            k = offset + 48 * i
            struct.pack_into("<H", d, k, tipo)
            struct.pack_into("<ii", d, k + 4, p1, p2)
        return bytes(d)

    def _criar_cre_264(self, offset, n, efeitos):
        """Cria um CRE válido com formato 264-byte de efeitos."""
        tamanho = max(0x2CC, offset + 264 * n)
        d = bytearray(tamanho)
        struct.pack_into("<II", d, 0x2C4, offset, n)
        d[0x33] = 1
        for i, (tipo, p1, p2) in enumerate(efeitos):
            k = offset + 264 * i
            struct.pack_into("<I", d, k + 8, tipo)
            struct.pack_into("<ii", d, k + 0x14, p1, p2)
        return bytes(d)

    def test_estrago_1_borda_formato_264(self):
        """Estrago 1: '<=' -> '<' no formato 264 pode pular último efeito na borda"""
        # Criar CRE com offset=0, n=1, efeito que ocupa exatamente 264 bytes
        # Com '<=': k+264 <= len(d) -> 0+264 <= 716 -> True (aceita)
        # Com '<': k+264 < len(d) -> 0+264 < 716 -> True (também aceita)
        # Preciso de um caso onde o último efeito fique na borda exata
        # Se offset=452, n=1: k=452, k+264=716, len(d)=716
        # Com '<=': 716 <= 716 -> True
        # Com '<': 716 < 716 -> False
        d = self._criar_cre_264(452, 1, [(208, 1, 0)])
        # Ajustar para tamanho exato
        d = bytearray(716)
        struct.pack_into("<II", d, 0x2C4, 452, 1)
        d[0x33] = 1
        struct.pack_into("<I", d, 452 + 8, 208)
        struct.pack_into("<ii", d, 452 + 0x14, 1, 0)
        d = bytes(d)
        resultado = c.efeitos_cre(d)
        self.assertEqual(resultado, [(208, 1, 0)])

    def test_estrago_2_offset_negativo_formato_264(self):
        """Estrago 2: 'k + 8' -> 'k - 8' lê offset negativo"""
        # Com k-8, quando k=offset, lê em offset-8 que é fora do range
        d = self._criar_cre_264(100, 1, [(208, 1, 0)])
        resultado = c.efeitos_cre(d)
        self.assertEqual(resultado, [(208, 1, 0)])

    def test_estrago_3_segundo_byte_formato_48(self):
        """Estrago 3: '[0]' -> '[1]' lê segundo byte em vez do primeiro"""
        # Criar CRE com formato 48-byte onde o primeiro byte é 0x00 e segundo é 0x01
        d = self._criar_cre_48(0, 1, [(0x0100, 10, 0)])
        resultado = c.efeitos_cre(d)
        # Com o código certo: struct.unpack_from("<H", d, 0)[0] = 0x0100
        # Com o estragado: struct.unpack_from("<H", d, 0)[1] = 0x0001
        self.assertEqual(resultado, [(0x0100, 10, 0)])

    def test_estrago_4_multiplicacao_errada_formato_48(self):
        """Estrago 4: '48 * n' -> '48 + n' iteração errada"""
        # Com 48 + n, se n=2: itera sobre 0, 48+2=50 (não múltiplo de 48)
        # Com 48 * n, se n=2: itera sobre 0, 96 (correto)
        d = self._criar_cre_48(0, 2, [(208, 1, 0), (208, 2, 0)])
        resultado = c.efeitos_cre(d)
        self.assertEqual(resultado, [(208, 1, 0), (208, 2, 0)])


if __name__ == "__main__":
    unittest.main()
