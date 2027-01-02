import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retratos_da_base as r  # noqa: E402


def cre(rosto, resto=b"x"):
    return b"CRE V1.0" + bytes(0x34 - 8) + rosto.encode().ljust(8, b"\0") + b"None\0\0\0\0" + resto * 40


class TestEstragos(unittest.TestCase):
    def test_estrago_1_usa_0x3c_nao_61(self):
        """Prova que o segundo offset é 0x3C (60), não 61."""
        # O estrago troca 0x3C por 61 decimal
        # Cria ficha com segundo nome distinto no offset 0x3C
        # Byte 61 (decimal) = 0x3D, que é o segundo byte do segundo nome
        b = bytearray(cre("primeiro"))
        # Segundo nome no offset 0x3C: "segundo\0" (bytes 0x3C-0x43)
        # Byte 0x3C = 's', 0x3D = 'e', 0x3E = 'g', etc.
        # Byte 61 (0x3D) = 'e'
        b[0x3C:0x44] = b"segundo\0"
        b = bytes(b)
        
        resultado = r.nomes(b)
        # Código certo: ["primeiro", "segundo"]
        # Estrago 1 (offset 61): pega do byte 61 = 'e', resulta "egundo"
        self.assertEqual(resultado, ["primeiro", "segundo"])

    def test_estrago_2_slice_o8_nao_o9(self):
        """Prova que o slice usa o+8, não o+9."""
        # O estrago troca o+8 por o+9, pegando um byte a mais
        # Para detectar: usa nome de 7 chars, onde o byte 8 (o+8) não é null
        # O código certo pega 7 chars + null -> split -> nome de 7 chars
        # O estragado pega 7 chars + byte 8 (que é do resto) -> split -> nome de 8 chars
        b = bytearray(cre("setecha"))  # 7 chars
        # O byte 0x3C (o+8 para o=0x34) seria o null terminator
        # Mas o byte 0x3D (o+9) seria o primeiro byte do "None..."
        # Com o+8: pega "setecha\0" -> split -> "setecha"
        # Com o+9: pega "setecha\0N" -> split -> "setecha" (ainda split pelo null)
        # Preciso que o byte 8 NÃO seja null
        # O cre() faz ljust(8, b'\0'), então nomes < 8 chars têm null no byte 8
        # Vou construir manualmente
        
        # Cria ficha onde o primeiro nome tem 8 chars exatos (sem null no meio)
        # e o segundo nome começa com letra diferente
        b = bytearray(108)
        b[0:10] = b"CRE V1.0"
        b[10:0x34] = b"\0" * (0x34 - 10)
        # Primeiro nome: 8 chars "oitocaro" em 0x34-0x3B, SEM null no meio
        b[0x34:0x3C] = b"oitocaro"
        # Segundo nome: "outro\0" em 0x3C-0x43
        b[0x3C:0x44] = b"outro\0\0\0"
        # Resto
        b[0x44:] = b"x" * (108 - 0x44)
        b = bytes(b)
        
        resultado = r.nomes(b)
        # Código certo: ["oitocaro", "outro"]
        # Estrago 2 (o+9): primeiro offset pega 0x34-0x3D (9 bytes) = "oitocaro" + 'o' de "outro"
        # split pelo null -> "oitocaro" (ainda, pois o 9o byte não é null)
        # Mas o segundo offset 0x3C com o+9 pega 0x3C-0x45 = "outro\0\0\0x" -> "outro"
        # Hmm, ainda dá igual
        
        # Teste melhor: primeiro nome de 7 chars, byte 8 é letra (não null)
        b2 = bytearray(108)
        b2[0:10] = b"CRE V1.0"
        b2[10:0x34] = b"\0" * (0x34 - 10)
        # Primeiro nome: 7 chars "setecha" + 'X' (não null) em 0x3B
        b2[0x34:0x3C] = b"setechaX"
        # Segundo nome
        b2[0x3C:0x44] = b"outro\0\0\0"
        b2[0x44:] = b"x" * (108 - 0x44)
        b2 = bytes(b2)
        
        resultado2 = r.nomes(b2)
        # Código certo: ["setechax", "outro"] (pega 8 bytes, split pelo null -> "setechax" pois não tem null)
        # Estrago 2: pega 9 bytes -> "setechaXo" -> split -> "setechaXo"
        self.assertEqual(resultado2, ["setechax", "outro"])


if __name__ == "__main__":
    unittest.main()
