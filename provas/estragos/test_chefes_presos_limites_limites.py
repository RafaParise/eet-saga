"""Teste que reprova estragos na função limites"""
import unittest
import chefes_presos as c


class TestLimitesEstragos(unittest.TestCase):
    """Prova que o estrago na linha 68 (o[7:12] vs o[7:13]) é detectável"""

    def test_estrago_linha_68_detecta_diferenca_slice(self):
        """
        Estrago: o[7:12] -> o[7:13]
        O slice muda o comportamento quando o byte b'1' está exatamente na posição 12.
        Com o slice curto, o '1' é incluído; com o longo, não é.
        Isso afeta a detecção de 'eu' (gatilho para a própria criatura).
        """
        # BLOCO é um TR (trigger) com HPLT, nome vazio, e o '1' na posição 12 do objeto
        # O objeto tem 12 campos numéricos (0-11), e o campo 7-11 são os primeiros 5
        # Quando o '1' está exatamente na posição 12 (fora de o[7:12]), mas dentro de o[7:13],
        # o comportamento muda.
        # 
        # Montando um TR que testa: nome vazio, e o '1' aparece na posição 12 do objeto
        # o[7:12] = campos 7,8,9,10,11 (5 campos)
        # o[7:13] = campos 7,8,9,10,11,12 (6 campos)
        # Se o '1' está no campo 12, o estrago o inclui e muda o resultado.
        
        # TR com HPLT (16402), N=2, Nega=0, objeto com '1' no índice 12 (13º campo)
        # O objeto é a linha após OB\n: 13 campos numéricos separados por espaço
        # Índices 7-11 são 0, índice 12 é 1.
        # Com o[7:12]: b"1" não está no slice -> eu = False -> resultado vazio [].
        # Com o[7:13]: b"1" está no slice -> eu = True -> resultado [("", 2, False)].
        
        bloco = b'SC\nCR\nCO\nTR\n16402 2 0 0 0 0 "" "" OB\n0 0 0 0 0 0 0 0 0 0 0 0 1 ""OB\nTR\nCO\n'
        
        self.assertEqual(c.limites(bloco), [])


if __name__ == "__main__":
    unittest.main()
