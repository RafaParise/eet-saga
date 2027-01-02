"""Teste para detectar estragos na função magias"""
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desenho_da_magia as d


class MockLeitor:
    """Mock que controla nomes e tamanhos para testar os estragos"""
    def nomes(self, ext):
        if ext == "spl":
            return ["spwi101", "sppr101", "spwi102", "sppr102"]
        return []

    def ler(self, nome, ext):
        if ext == "spl":
            tamanhos = {
                "spwi101": 0x72,
                "sppr101": 0x73,
                "spwi102": 0x71,
                "sppr102": 0x72,
            }
            return b"x" * tamanhos.get(nome, 0)
        return b""


class TestMagiasEstragos(unittest.TestCase):
    """Testes que detectam mutações na função magias()"""

    def test_estrago_1_tamanho_exato_0x72_excluido_se_maior(self):
        """Prova o estrago 1: >= 0x72 muda para > 0x72.
        Arquivos com tamanho EXATAMENTE 0x72 (114 bytes) são incluídos pela ferramenta certa,
        mas excluídos se a condição for > 0x72."""
        l = MockLeitor()
        resultado = d.magias(l)
        # Código correto: spwi101 (tamanho 0x72) deve estar incluído
        self.assertIn("spwi101", resultado)
        # Estrago 1: > 0x72 excluiria spwi101 e sppr102
        # Se o teste passar, o estrago foi detectado

    def test_estrago_2_e_vs_o_deixa_passar_apenas_and(self):
        """Prova o estrago 2: and muda para or.
        A função deve exigir AMBOS os critérios (regex E tamanho).
        Com 'or', spwi102 (casa com regex mas tamanho 0x71) seria incluído."""
        l = MockLeitor()
        resultado = d.magias(l)
        # Código correto: spwi102 tem tamanho 0x71 < 0x72, deve ser excluído
        self.assertNotIn("spwi102", resultado)

    def test_estrago_3_limite_115_exclui_0x72(self):
        """Prova o estrago 3: >= 0x72 muda para >= 115 (0x73).
        O código correto inclui arquivos de tamanho 0x72 (114 bytes).
        O estrago muda o limite para 115 (0x73), excluindo esses arquivos."""
        l = MockLeitor()
        resultado = d.magias(l)
        # Código correto: spwi101 e sppr102 (tamanho 0x72 = 114) devem estar incluídos
        self.assertIn("spwi101", resultado)
        self.assertIn("sppr102", resultado)


if __name__ == "__main__":
    unittest.main()
