import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as C  # noqa: E402


def cre_prontas(conhecidas, tipo, vagas, q):
    """Cria ficha com tabela de prontas (mo,mn em 0x2B0) e tabela de conhecidas.
    Cada conhecida: 8 bytes de nome + 4 bytes de dados (posicao 8-11).
    O slice errado 13*i+8 junta dados da entrada seguinte com o nome atual."""
    n = 1
    mn = len(conhecidas)
    o = 0x2D4
    mo = o + 16 * n
    eo = mo + 12 * mn
    b = bytearray(0x2D4)
    b[:8] = b"CRE V1.0"
    b[0x33] = 1
    struct.pack_into("<HH", b, 0x24, 40, 49)
    struct.pack_into("<B", b, 0x234, 8)
    struct.pack_into("<II", b, 0x2A8, o, n)
    struct.pack_into("<II", b, 0x2B0, mo, mn)
    struct.pack_into("<II", b, 0x2C4, eo, 0)
    b += struct.pack("<HHHHII", 1, vagas, vagas, tipo, 0, q)
    for nome in conhecidas:
        b += nome.encode().ljust(8, b'\x00') + b'\x00\x00\x00\x00'
    return C.ler_cre(bytes(b))["memo"]


def cre_prontas_com_dados(conhecidas_com_dados, tipo, vagas, q):
    """Cria ficha com nomes de 8 chars + 4 bytes de dados não-nulos.
    O slice errado 13*i+8 junta dados da entrada seguinte com o nome atual,
    criando nomes falsos que não existem na lista."""
    n = 1
    mn = len(conhecidas_com_dados)
    o = 0x2D4
    mo = o + 16 * n
    eo = mo + 12 * mn
    b = bytearray(0x2D4)
    b[:8] = b"CRE V1.0"
    b[0x33] = 1
    struct.pack_into("<HH", b, 0x24, 40, 49)
    struct.pack_into("<B", b, 0x234, 8)
    struct.pack_into("<II", b, 0x2A8, o, n)
    struct.pack_into("<II", b, 0x2B0, mo, mn)
    struct.pack_into("<II", b, 0x2C4, eo, 0)
    b += struct.pack("<HHHHII", 1, vagas, vagas, tipo, 0, q)
    for nome, dados in conhecidas_com_dados:
        b += nome.encode().ljust(8, b'\x00') + dados
    return C.ler_cre(bytes(b))["memo"]


class TestProntasMutantes(unittest.TestCase):
    """Testes que falham com os estragos de prontas()"""

    def test_multiplas_magias_conhecidas_indices_corretos(self):
        """Estrago linha 23: 13*i lê chunk errado a partir da 2a conhecida.
        Slice errado: [mo + 12*i : mo + 13*i + 8] = [mo+12 : mo+26] para i=1
        Junta nome da entrada 2 com dados da entrada 3, criando nome falso."""
        # 3 conhecidas: AAAAAAAA, BBBBBBBB, CCCCCCCC
        # Dados: BBBBBB, CCCCCC, DDDDDD (7 chars cada)
        memo_certo = cre_prontas_com_dados([
            ("AAAAAAAA", b"BBBBBBB"),
            ("BBBBBBBB", b"CCCCCC"),
            ("CCCCCCCC", b"DDDDDD")
        ], tipo=1, vagas=10, q=3)
        # Certo: apenas os nomes reais
        self.assertEqual(memo_certo, {"AAAAAAAA": 1, "BBBBBBBB": 1, "CCCCCCCC": 1})

    def test_mago_tipo_zero_nao_eh_ignorado(self):
        """Estrago linha 27: tipo in (1,1) ignora mago (tipo 0).
        Com vagas=1 e 2 iguais, o certo corta para 1; o estragado deixa 2."""
        memo_certo = cre_prontas(['SPWI101', 'SPWI101'], tipo=0, vagas=1, q=2)
        self.assertEqual(memo_certo, {"SPWI101": 1})


if __name__ == "__main__":
    unittest.main()
