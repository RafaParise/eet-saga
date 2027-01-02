import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as C  # noqa: E402
import consertar_personagem as K  # noqa: E402


def cre(grupos, vida=79, nivel=8):
    """ficha com um grupo de memorizacao por lista e um rabo que nao pode mudar"""
    b = bytearray(0x2D4)
    b[:8], b[0x33], b[0x234] = b"CRE V1.0", 1, nivel
    struct.pack_into("<HH", b, 0x24, vida - 5, vida)
    todos = [m for g in grupos for m in g]
    struct.pack_into("<IIII", b, 0x2A8, 0x2D4, len(grupos), 0x2D4 + 16 * len(grupos), len(todos))
    pos = 0
    for g in grupos:
        b += struct.pack("<HHHHII", 0, 9, 9, 2, pos, len(g))
        pos += len(g)
    return bytes(b) + b"".join(m.encode().ljust(8, b"\0") + struct.pack("<I", 1) for m in todos) + b"RABO"


BOM = [["SPWI112"], ["SPCL321", "SPIN101", "SPCL321"], ["SPPR101"]]
RUIM = [["SPWI112"], ["SPCL321", "SPIN101", "SPCL321", "SPCL321", "SPCL731", "SPIN102"], ["SPPR101"]]


class TesteMutante(unittest.TestCase):
    def test_defeitos_com_diferenca_vida_5_usando_menor_igual(self):
        """Com <= (certo): diferenca de 5 serve de modelo. Com < (estragado): nao serve."""
        # f_bom tem vida max 79, f_ruim tem vida max 74 (diferenca = 5 = OUTRA_PESSOA)
        f_bom = C.ler_cre(cre(BOM, vida=79))
        f_ruim = C.ler_cre(cre(BOM, vida=74))  # mesma nivel, mesmos atributos, vida max em 5
        # Com o codigo certo (<=), a diferenca de 5 entra na condicao e f_ruim e considerado "igual"
        # Com o estragado (<), a diferenca de 5 nao entra, e f_ruim nao serve de modelo
        d_certo = K.defeitos(f_ruim, [f_bom])
        # Com <=, deve achar modelo e retornar (especiais a tirar, vida a devolver)
        # Com <, nao teria modelo e retornaria None
        self.assertIsNotNone(d_certo, "Com <=, diferenca de 5 deve servir de modelo")
        # Verifica que a vida a devolver e 5 (a diferenca)
        self.assertEqual(d_certo[1], 5, "Vida a devolver deve ser 5 quando diferenca e exatamente 5")

    def test_defeitos_sem_modelo_com_diferenca_6(self):
        """Com <= (certo): diferenca de 6 nao serve. Com < (estragado): tb nao serve, mas por outro motivo."""
        # f_bom tem vida max 79, f_ruim tem vida max 73 (diferenca = 6)
        f_bom = C.ler_cre(cre(BOM, vida=79))
        f_ruim = C.ler_cre(cre(BOM, vida=73))  # diferenca = 6 > 5
        d_certo = K.defeitos(f_ruim, [f_bom])
        # Com <=, diferenca 6 > 5, nao serve de modelo -> None
        # Com <, diferenca 6 >= 5, tb nao serve -> None
        # Ambos retornam None, entao esta e um caso sem prova util
        # so queremos testar que o <= funciona corretamente
        self.assertIsNone(d_certo, "Com <=, diferenca de 6 nao deve servir de modelo")

    def test_consertar_com_diferenca_5(self):
        """Consertar funciona corretamente quando modelo tem diferenca de 5."""
        ruim_bytes = cre(BOM, vida=74)  # vida max 74, difere em 5
        f_ruim = C.ler_cre(ruim_bytes)
        f_bom = C.ler_cre(cre(BOM, vida=79))
        d = K.defeitos(f_ruim, [f_bom])
        self.assertIsNotNone(d, "Defeitos nao deve ser None com diferenca de 5")
        novo = K.consertar(ruim_bytes, *d)
        f_novo = C.ler_cre(novo)
        # Vida deve ser consertada: 74 + 5 = 79
        self.assertEqual(f_novo["vida max"], 79, "Vida maxima deve ser consertada para 79")


if __name__ == "__main__":
    unittest.main()
