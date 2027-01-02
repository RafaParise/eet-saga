import unittest
from blocos_perdidos import acao, historia, nomes_ids

V = 'OB 0 0 0 0 0 0 0 0 0 0 0 0 ""OB '
IDS = nomes_ids("30 SetGlobal(S:Name*,S:Area*,I:Value*)\n7 CreateCreature(S:NewObject*,P:Location*,I:Face*)\n113 ForceSpell(O:Target,I:Spell*Spell)\n")


def compila(n, num, a="", b=""):
    return f'{n}{V}{V}{V}{num} 0 0 0 0"{a}" "{b}"'


class TestHistoriaSplit(unittest.TestCase):
    def test_historia_com_dois_setas_pega_apos_primeira(self):
        """historia deve pegar ações depois do PRIMEIRO '=>', não do segundo."""
        # prefixo => acao1 => acao2 | acao3
        # Original (split 1): "acao1 => acao2" vira um item (acao cruzada), sobra acao3
        # Estragado (split 2): "acao2" e "acao3" sao itens validos separados
        texto = ("prefixo => " + compila(30, 5, "GLOBALTeste")
                 + " => " + compila(7, 12, "CRE1")
                 + " | " + compila(30, 9, "GLOBALOutro"))
        esperado = [("SetGlobal", "CRE1", "12"), ("SetGlobal", "GLOBALOUTRO", "9")]
        self.assertEqual(historia(texto, IDS), esperado)


if __name__ == "__main__":
    unittest.main()
