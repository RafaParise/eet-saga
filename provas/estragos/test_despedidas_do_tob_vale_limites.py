"""provas de mutacao para a funcao vale de despedidas_do_tob"""
import unittest

import despedidas_do_tob as d

CAP20 = 'Global("chapter","GLOBAL",20)'
CAP21 = 'Global("chapter","GLOBAL",21)'
CAP22 = 'Global("chapter","GLOBAL",22)'


class TestValeMutantes(unittest.TestCase):
    def test_or_nao_engole_a_condicao_depois(self):
        # estrago linha 82: OR(n) fatia um item a mais no grupo
        gatilho = f"OR(2) {CAP20} {CAP21} {CAP22}"
        self.assertIs(d.vale(gatilho, 22, "AR5500")[0], False)

    def test_or_avanca_somente_as_suas_condicoes(self):
        # estrago linha 83: OR(n) pula um item do grupo seguinte
        gatilho = f"OR(2) {CAP20} {CAP21} {CAP22}"
        self.assertIs(d.vale(gatilho, 20, "AR5500")[0], False)

    def test_condicao_simples_nao_pula_a_proxima(self):
        # estrago linha 86: item nao-OR avanca um a mais
        gatilho = f"{CAP20} {CAP21}"
        self.assertIs(d.vale(gatilho, 20, "AR5500")[0], False)


if __name__ == "__main__":
    unittest.main()
