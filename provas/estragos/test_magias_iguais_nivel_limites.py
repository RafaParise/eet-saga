import unittest
import magias_iguais as g

class TestNivel(unittest.TestCase):
    def test_nivel_vazio_retorna_nv_saga(self):
        """classes vazio: deve retornar [nv_saga] (mesmo assim) e True pois nao ha o que comparar"""
        classes = {}
        arquivo_saga = "spwi217"
        nv_saga = 20
        resultado = g.nivel(classes, arquivo_saga, nv_saga)
        self.assertEqual(resultado[0], [nv_saga])

    def test_nivel_com_classes_retorna_niveis_ordenados(self):
        """classes com valores: deve retornar niveis ordenados únicos"""
        classes = {"SOR": 3, "WIZ": 5, "BRD": 3}
        arquivo_saga = "spwi217"
        nv_saga = 20
        resultado = g.nivel(classes, arquivo_saga, nv_saga)
        self.assertEqual(resultado[0], [3, 5])

    def test_nivel_bate_quando_nv_saga_esta_na_lista(self):
        """nv_saga na lista de niveis: segundo elemento deve ser True"""
        classes = {"SOR": 3, "WIZ": 5}
        arquivo_saga = "spwi217"
        nv_saga = 5
        resultado = g.nivel(classes, arquivo_saga, nv_saga)
        self.assertTrue(resultado[1])

    def test_nivel_nao_bate_quando_nv_saga_nao_esta_na_lista(self):
        """nv_saga fora da lista: segundo elemento deve ser False"""
        classes = {"SOR": 3, "WIZ": 5}
        arquivo_saga = "spwi217"
        nv_saga = 4
        resultado = g.nivel(classes, arquivo_saga, nv_saga)
        self.assertFalse(resultado[1])

    def test_nivel_arquivo_saga_sppr_usa_grupo_clr(self):
        """arquivo sppr usa grupo CLR/DRD/RGR/PAL"""
        classes = {"CLR": 4, "DRD": 6}
        arquivo_saga = "sppr217"
        nv_saga = 20
        resultado = g.nivel(classes, arquivo_saga, nv_saga)
        self.assertEqual(resultado[0], [4, 6])

if __name__ == "__main__":
    unittest.main()
