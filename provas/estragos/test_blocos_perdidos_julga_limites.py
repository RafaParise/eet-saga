import unittest
from blocos_perdidos import acao, historia, julga, nomes_ids, separa

V = 'OB 0 0 0 0 0 0 0 0 0 0 0 0 ""OB '
IDS = nomes_ids("30 SetGlobal(S:Name*,S:Area*,I:Value*)\n7 CreateCreature(S:NewObject*,P:Location*,I:Face*)\n113 ForceSpell(O:Target,I:Spell*Spell)\n")

class TestJulgaMutations(unittest.TestCase):
    def test_julga_createcreature_verifica_nome_da_acao_nao_da_criatura(self):
        x = ("CreateCreature", "GOBLIN", "")
        faz = {
            ("CreateCreature", "GOBLIN", ""): {"B.BCS"},
            ("CreateCreatureObject", "GOBLIN", ""): {"A.BCS"},
        }
        le = {}
        self.assertEqual(julga("A.BCS", x, faz, le), "mesmo")

    def test_julga_createcreature_mesmo_nome_exige_ambas_condicoes(self):
        x = ("CreateCreature", "GOBLIN", "")
        faz = {
            ("CreateCreature", "GOBLIN", ""): {"B.BCS"},
            ("SetGlobal", "GOBLIN", "1"): {"A.BCS"},
        }
        le = {}
        self.assertEqual(julga("A.BCS", x, faz, le), "outro")

    def test_julga_mesmo_quando_acao_esta_no_mesmo_arquivo(self):
        x = ("SetGlobal", "GLOBALPORTA", "1")
        faz = {x: {"A.BCS"}}
        le = {"PORTA": {"C.DLG"}}
        self.assertEqual(julga("A.BCS", x, faz, le), "mesmo")

    def test_julga_variavel_global_nao_restrita_ao_mesmo_arquivo(self):
        x = ("SetGlobal", "GLOBALPORTA", "1")
        faz = {x: {"B.BCS"}}
        le = {"PORTA": {"C.BCS"}}
        self.assertEqual(julga("A.BCS", x, faz, le), "outro")

if __name__ == "__main__":
    unittest.main()
