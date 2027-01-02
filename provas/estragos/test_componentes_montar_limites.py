#!/usr/bin/env python3
import unittest

import componentes as c


class MontarMutantes(unittest.TestCase):
    def test_problema_somente_quando_componente_falta_da_lista(self):
        # estrago linha 71: 'n in' inverte 'n not in'
        info = {"comps": {10: "Item"}}
        lista = []
        linhas, s, t, p = c.montar("M", info, lista)
        self.assertEqual(p, ["M #10 esta no log e nao na lista"])

    def test_cabecalho_de_grupo_antes_do_primeiro_item_do_grupo(self):
        # estrago linha 76: 'g == grupo' inverte 'g != grupo'
        info = {"comps": {1: "x", 2: "y"}}
        lista = [
            {"number": 1, "name": "Espada", "group": ["Armas"]},
            {"number": 2, "name": "Adaga", "group": ["Armas"]},
        ]
        linhas, s, t, p = c.montar("M", info, lista)
        self.assertEqual(
            linhas,
            ["", "  -- Armas --", "  [x] #1 Espada", "  [x] #2 Adaga"],
        )

    def test_nota_somente_quando_componente_nao_esta_no_log(self):
        # estrago linha 82: 'n in tem' inverte 'n not in tem'
        info = {"comps": {}}
        lista = [{"number": 8180, "name": "Dialogos do Abazigal"}]
        linhas, s, t, p = c.montar("STRATAGEMS", info, lista)
        self.assertIn(
            "  [ ] #8180 Dialogos do Abazigal   <- troca diálogos e a missão do Abazigal",
            linhas,
        )


if __name__ == "__main__":
    unittest.main()
