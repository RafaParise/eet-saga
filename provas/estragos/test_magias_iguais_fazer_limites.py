import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
import magias_iguais as g


class TestMagiasIguaisEstragos(unittest.TestCase):
    def test_fazer_so_filtra_arquivo_corretamente(self):
        """Estrago linha 367: 'if so and arq != so' virou 'if so or arq != so'.
        Com so='spwi123' e arq='spwi123', o original processa; o estragado pula tudo."""
        fake_linhas = [("spwi123", "Magic Missile", {"SOR"}, "nome", ["spwi123"])]
        fake_m = {"spwi123": ("Magic Missile", 1, "SOR", "nome")}
        campos = {"dano": ("=", False), "cura": ("=", False), "duracao": ("=", False),
                  "alcance": ("=", False), "resistencia": ("=", False), "outros": ("=", False)}

        with patch.object(g, 'levantar', return_value=(MagicMock(), MagicMock(), fake_m, fake_linhas, set())):
            with patch.object(g, 'linha', return_value=campos):
                with patch.object(g, 'descricao', return_value=""):
                    out, _, _ = g.fazer(Path("/tmp/jogo"), Path("/tmp/iwd2"), so="spwi123")
                    self.assertEqual(len(out), 1)
                    self.assertEqual(out[0]["arq"], "spwi123")

    def test_fazer_pares_filtra_por_quatro_caracteres(self):
        """Estrago linha 371: 'p[:4] in quer' virou 'p[:5] in quer'.
        Com pares=['spwi123','sppr456'] e quer={'spwi'}, o original mantem so spwi123;
        o estragado filtra ambos e volta para a lista completa."""
        fake_linhas = [("spwi123", "Magic Missile", {"SOR"}, "nome", ["spwi123", "sppr456"])]
        fake_m = {"spwi123": ("Magic Missile", 1, "SOR", "nome"), "sppr456": ("Cure Light", 1, "CLR", "nome")}

        def fake_linha(*args, **kwargs):
            arq = args[2][0]
            return {"dano": (arq, False), "cura": ("=", False), "duracao": ("=", False),
                    "alcance": ("=", False), "resistencia": ("=", False), "outros": ("=", False)}

        with patch.object(g, 'levantar', return_value=(MagicMock(), MagicMock(), fake_m, fake_linhas, set())):
            with patch.object(g, 'linha', side_effect=fake_linha):
                with patch.object(g, 'descricao', return_value=""):
                    out, _, _ = g.fazer(Path("/tmp/jogo"), Path("/tmp/iwd2"))
                    self.assertEqual(len(out), 1)
                    self.assertEqual(out[0]["par"], "spwi123")


if __name__ == "__main__":
    unittest.main()
