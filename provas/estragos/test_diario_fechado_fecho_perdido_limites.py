"""Provas de fecho perdido: um teste por estrago."""
import unittest

import diario_fechado as df


class TestFechoPerdido(unittest.TestCase):
    def test_estraga_linha51_group1_addjournal_numero_diferente_nao_detecta(self):
        """group(1) colapsa AddJournalEntry de numeros diferentes em None, escondendo o fecho."""
        achados = {
            "mod": [
                ["t", "acao", "X.DLG", "e", "AddJournalEntry(1,QUEST_DONE)", "AddJournalEntry(2,QUEST_DONE)"]
            ]
        }
        self.assertEqual(df.fecho_perdido(achados), {"X.DLG": "mod"})

    def test_estraga_linha52_maior_ou_igual_cinco_item_curto_quebra(self):
        """len(x) >= 5 acessa x[5] em item com exatamente 5 elementos: IndexError."""
        achados = {
            "mod": [
                ["t", "acao", "X.DLG", "e", "EraseJournalEntry(1)"]
            ]
        }
        self.assertEqual(df.fecho_perdido(achados), {"X.DLG": "mod"})


if __name__ == "__main__":
    unittest.main()
