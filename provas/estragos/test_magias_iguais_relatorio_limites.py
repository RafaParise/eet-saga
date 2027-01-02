import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import magias_iguais as g


def montar_campos(dano="= 5d6 fogo", cura="= não tem", duracao="= 1 min", alcance="= toque", resistencia="= sem teste", outros="= outros"):
    """Montar os campos de uma linha de teste"""
    return {
        "nível": (dano, False),
        "forca dano": (dano, False),
        "forca cura": (cura, False),
        "dano": (dano, False),
        "cura": (cura, False),
        "duração": (duracao, False),
        "alcance": (alcance, False),
        "resistência": (resistencia, False),
        "outros": (outros, False),
    }


def montar_linha_simples(arq, nome, nv, dano="= 5d6 fogo", cura="= não tem", duracao="= 1 min", alcance="= toque", resistencia="= sem teste", outros="= outros"):
    """Montar uma linha de teste simples para relatorio"""
    return {
        "tipo": arq[:4],
        "nv": nv,
        "some": False,
        "arq": arq,
        "nome": nome,
        "destino": "nome",
        "par": arq,
        "daqui": nv,
        "campos": montar_campos(dano, cura, duracao, alcance, resistencia, outros),
        "tambem": [],
        "extra": False,
    }


class TestEstragoOutrosIndiceErrado(unittest.TestCase):
    """Prova que o estrago na linha 404 (usar [1] em vez de [0] para 'outros') é detectado"""

    def test_outros_texto_igual_tupla_diferente(self):
        """Quando 'outros'[0] é '=' mas 'outros'[1] é False, o estrago pega a tupla em vez do texto"""
        # Cria uma linha onde o texto de 'outros' começa com '=' (igual)
        # mas a tupla de booleanos indica diferença (segundo elemento True)
        # O certo: x["campos"]["outros"][0].startswith("=") -> True (não é diferente)
        # O estrago: x["campos"]["outros"][1].startswith("=") -> TypeError (boolean não tem startswith)
        linhas = [
            montar_linha_simples(
                "spwi304",
                "Fogo",
                5,
                dano="= 5d6 fogo",
                cura="= não tem",
                duracao="= 1 min",
                alcance="= toque",
                resistencia="= sem teste",
                outros="= outros"
            )
        ]
        cs = []
        resultado = g.relatorio(linhas, cs, Path("/fake/jogo"))
        # Se o estrago estivesse ativo, a comparação seria errada
        # O certo: 'outros'[0] é "= outros", começa com "="
        # O estrago: 'outros'[1] é False (boolean), não tem startswith -> TypeError
        self.assertIn("Fogo", resultado)


if __name__ == "__main__":
    unittest.main()
