import boo_volta as b
import unittest


class TestJulgadorMagia(unittest.TestCase):
    def test_wwnoboo_sem_efeto_321_nao_diz_tristeza(self):
        """com wwnoboo e sem (321,wwnoboo) nao deve dizer 'nao desfaz a tristeza'"""
        # A regra diz: se nome == "wwnoboo", não verifica (321, "wwnoboo")
        efs = [(122, "misc84")]
        resultado = b.julgar_magia("wwnoboo", efs)
        # A função certa NÃO deve adicionar o erro.
        # A função estragada ADICIONA o erro.
        self.assertNotIn(
            "wwnoboo.spl: nao desfaz a tristeza", resultado,
            f"Esperava sem 'nao desfaz a tristeza', got {resultado}"
        )


if __name__ == "__main__":
    unittest.main()
