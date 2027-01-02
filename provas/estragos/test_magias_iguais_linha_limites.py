import unittest
from unittest.mock import patch
import magias_iguais as g

MUDO = "o arquivo não diz"


def campos_mock(dano=None, cura=None, duracao=None, alcance=None, resistencia=None, outros=None, nivel=None):
    """Cria um dict de campos como o que campos() retorna."""
    return {
        "dano": dano or ("não tem", (0, 0)),
        "cura": cura or ("não tem", (0, 0)),
        "duração": duracao or ("instantânea", (0, 0)),
        "alcance": alcance or ("toque", (False, False)),
        "resistência": resistencia or ("sem teste", (False, False)),
        "outros": outros or ("o arquivo não diz", (False, False)),
        "nível": nivel or ("= 10º", False),
    }


class TestEstrago1(unittest.TestCase):
    """Prova que o estragado da linha 314 (min/max) deixa passar"""

    def test_morto_vivo_usando_min(self):
        """Magia de morto-vivo: IWD2 tem mais dano que saga.
        Com min (certo): usa o menor valor (dano da saga)
        Com max (estragado): usa o maior valor (dano do IWD2)
        """
        # sppr423 está em SO_MORTO_VIVO
        # IWD2: "3d6 fogo a 1d6 fogo" → split[-1] = "1d6 fogo" → media = 3.5
        # Saga: "1d6 fogo a 3d6 fogo" → split[-1] = "3d6 fogo" → media = 10.5
        # min(3.5, 10.5) = 3.5 (certo), max(3.5, 10.5) = 10.5 (estragado)

        a = campos_mock(dano=("3d6 fogo a 1d6 fogo", (3.5, 3.5)))
        b = campos_mock(dano=("1d6 fogo a 3d6 fogo", (10.5, 10.5)))

        with patch("magias_iguais.campos", side_effect=[a, b]):
            def ler2(nome, ext):
                return b""

            def ler1(nome, ext):
                return b""

            x = ("sppr423", "teste", {"CLR": 10, "DRD": 10, "RGR": 10, "PAL": 10}, "par", "sppr423")
            texto2 = "Duration: 1 round\ndamage: 3d6 fogo a 1d6 fogo"
            texto1 = "Duration: 1 round\ndamage: 1d6 fogo a 3d6 fogo"

            resultado = g.linha(ler2, ler1, x, texto2, texto1, "sppr423", 10)

            # Com a linha certa (min para morto-vivo): forca dano[0] = 3.5
            # Com a linha estragada (max para morto-vivo): forca dano[0] = 10.5
            self.assertEqual(resultado["forca dano"][0], 3.5,
                             "Estragado passou: força dano deveria usar min para morto-vivo")


class TestEstrago2(unittest.TestCase):
    """Prova que o estragado da linha 315 (MUDO in/not in) deixa passar"""

    def test_mudo_em_ninghum_considera(self):
        """Quando MUDO está em NENHUM dos dois, a diferença deve ser considerada.
        O certo: not (MUDO in (a, b)) = not False = True → considera
        O estragado: not (MUDO not in (a, b)) = not True = False → ignora
        """
        a = campos_mock(outros=("valor A", (True, False)))
        b = campos_mock(outros=("valor B", (False, True)))

        with patch("magias_iguais.campos", side_effect=[a, b]):
            def ler2(nome, ext):
                return b""

            def ler1(nome, ext):
                return b""

            x = ("spwi304", "teste", {"SOR": 10, "WIZ": 10, "BRD": 10}, "par", "spwi304")
            texto2 = "Duration: 1 round"
            texto1 = "Duration: 1 round"

            resultado = g.linha(ler2, ler1, x, texto2, texto1, "spwi304", 10)

            # Com a linha certa: difere? = True (diferença considerada)
            # Com a linha estragado: difere? = False (diferença ignorada)
            self.assertTrue(resultado["outros"][1],
                            "Estragado passou: diferença de outros deveria ser detectada")


if __name__ == "__main__":
    unittest.main()
