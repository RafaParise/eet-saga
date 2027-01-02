import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import auditar_itens_texto as t


class TestAuditarItensTexto(unittest.TestCase):
    def test_fator_velocidade_linha_45(self):
        """Linha 45: regex exige fim de linha, m[1] é o único grupo."""
        resultado = t.texto("Fator de Velocidade: 7")
        self.assertEqual(resultado["Velocidade"], 7)

    def test_acerto_paca0_linha_47(self):
        """Linha 47: regex tem 1 grupo, m[1] é o valor."""
        resultado = t.texto("PACA0: +3")
        self.assertEqual(resultado["Acerto"], 3)

    def test_atributo_sem_requer_linha_53(self):
        """Linha 53: regex tem 2 grupos, m[1] é o valor."""
        resultado = t.texto("15 Força")
        self.assertEqual(resultado["Força"], 15)

    def test_requer_atributo_linha_55(self):
        """Linha 55: regex tem 2 grupos, m[1] é o valor."""
        resultado = t.texto("Requer: Força 15")
        self.assertEqual(resultado["Força"], 15)


if __name__ == "__main__":
    unittest.main()
