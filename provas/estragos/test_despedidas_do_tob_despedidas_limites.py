"""prova do estrago da linha 128"""
import unittest
import despedidas_do_tob as d
import test_despedidas_do_tob as t

FICA = t.FICA


def estados_com(gatilho):
    # formato: (gatilho, ref, saidas) onde saidas = [(gatilho, acao, alvo, texto)]
    return {"x": [(gatilho, 1, [FICA])]}


class TestDespedidasEstragoLinha128(unittest.TestCase):
    def test_estrago_linha_128_gatilho_falso_nao_entra_na_lista(self):
        # vale(g)[0] e False (capitulo 21 != 19): na ferramenta certa o estado
        # nao entra na lista de despedidas. Na estragada [1] e um set, que
        # nunca e False, entao o estado entra e a lista nao fica vazia.
        gatilho = 'GlobalGT("bd_joined","locals",0) Global("chapter","GLOBAL",19)'
        self.assertEqual(d.despedidas(estados_com(gatilho).get, "x", 21, "AR5500"), [])


if __name__ == "__main__":
    unittest.main()
