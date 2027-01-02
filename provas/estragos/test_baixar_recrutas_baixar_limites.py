import unittest
import tempfile
from pathlib import Path

from baixar_recrutas import baixar


class TestBaixarRecrutasEstragos(unittest.TestCase):
    def mod_sem_urls(self):
        return {"nome": "Mod Teste", "jogos": ["EET"], "urls": []}

    def test_linha69_mais_virado_menos_retorna_erro_sem_rede(self):
        # Linha certa: enderecos([]) == [], o for nao roda e retorna {"erro": [...]}
        # sem tocar na rede. Linha estragada: "str" - ".pacote" lança TypeError antes.
        m = self.mod_sem_urls()
        pasta = Path(tempfile.mkdtemp())
        _, resultado = baixar(m, pasta)
        self.assertIn("erro", resultado)

    def test_linha83_or_virado_and_erro_nao_vazio(self):
        # Linha certa: erros or [...] => ["nenhum endereco de arquivo na lista"]
        # Linha estragada: erros and [...] => [] (lista vazia)
        m = self.mod_sem_urls()
        pasta = Path(tempfile.mkdtemp())
        _, resultado = baixar(m, pasta)
        self.assertEqual(resultado["erro"], ["nenhum endereco de arquivo na lista"])


if __name__ == "__main__":
    unittest.main()
