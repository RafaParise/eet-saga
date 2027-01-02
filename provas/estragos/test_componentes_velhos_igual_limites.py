import unittest
import componentes_velhos as c


class TestIgualContraEstragos(unittest.TestCase):
    def test_linha88_or_entra_ramo_tra_mesmo_sem_nome_tra(self):
        # nome nao e .tra, mas la e ca nao vazios:
        # certa -> limpo (False); estragada (or) -> ramo .tra (True)
        la = b"COPY a b\n"
        ca = b"COPY a b\nCOPY c d\n"
        self.assertFalse(c.igual(la, ca, "x.tph"))

    def test_linha89_menor_estrito_reprova_conjuntos_iguais(self):
        # mesmo conjunto de linhas: <= e True, < e False
        la = b"@1 = ~a~\n@2 = ~b~\n"
        ca = b"@2 = ~b~\n@1 = ~a~\n"
        self.assertTrue(c.igual(la, ca, "setup.tra"))


if __name__ == "__main__":
    unittest.main()
