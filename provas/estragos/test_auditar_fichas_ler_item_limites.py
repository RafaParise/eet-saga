import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_fichas as af  # noqa: E402


def item_com_efeitos(cat, nao=0, icone="i", desenho="H1", efeitos=None):
    """Cria um item ITM com efeitos personalizados.
    efeitos: lista de tuplas (tipo, parametro1, parametro2, parametro3, nome_interno)
    """
    # Cabeçalho ITM: 0x72 bytes + ataques
    num_ataques = 1
    num_efeitos = len(efeitos) if efeitos else 0
    tamanho = 0x72 + 0x38 * num_ataques + 48 * num_efeitos
    d = bytearray(tamanho)
    d[:8] = b"ITM V1  "
    struct.pack_into("<HI", d, 0x1C, cat, nao)
    d[0x22:0x24] = desenho.encode()
    d[0x3A:0x3A + len(icone)] = icone.encode()

    # Offset dos efeitos (0x64): o, n
    # Efeitos começam depois dos ataques
    eo = 0x72 + 0x38 * num_ataques
    primeiro = 0
    quantos = num_efeitos
    struct.pack_into("<IH", d, 0x64, eo, num_ataques)
    struct.pack_into("<IHH", d, 0x6A, eo, primeiro, quantos)

    # Ataque único
    d[0x72] = 1

    # Efeitos (48 bytes cada)
    for idx, eff in enumerate(efeitos or []):
        tipo, p1, p2, p3, nome = eff
        offset = eo + 48 * idx
        struct.pack_into("<H", d, offset, tipo)  # tipo do efeito
        struct.pack_into("<BBBBI", d, offset + 2, 0, 0, 0, 0, p1)  # alvo, poder, etc.
        struct.pack_into("<I", d, offset + 8, p2)  # parametro 2
        struct.pack_into("<I", d, offset + 12, p3)  # parametro 3
        # nome interno em 0x14:0x1C (8 bytes)
        if nome:
            d[offset + 0x14:offset + 0x1C] = nome.encode().ljust(8, b"\0")

    return af.ler_item(bytes(d))


def item_com_nao_kit(byte29=0, byte2B=0, byte2D=0, byte2F=0, **kwargs):
    """Cria item com bytes específicos para nao_kit."""
    d = bytearray(0x72 + 0x38)
    d[:8] = b"ITM V1  "
    struct.pack_into("<HI", d, 0x1C, kwargs.get("cat", 0x14), kwargs.get("nao", 0))
    d[0x22:0x24] = kwargs.get("desenho", "H1").encode()
    d[0x3A:0x3A + len(kwargs.get("icone", "i"))] = kwargs.get("icone", "i").encode()
    d[0x29] = byte29
    d[0x2B] = byte2B
    d[0x2D] = byte2D
    d[0x2F] = byte2F
    struct.pack_into("<IH", d, 0x64, 0x72, 1)
    d[0x72] = kwargs.get("ataque", 1)
    return af.ler_item(bytes(d))


class TestLerItemMutantes(unittest.TestCase):
    """Testes que diferenciam a função ler_item correta das versões estragadas."""

    def test_efeito_319_multiplo_quantos_positivo(self):
        """Linha 89: range(primeiro, primeiro + quantos) vs range(primeiro, primeiro - quantos).
        Com quantos=2, o correto itera 2 vezes; o estragado itera 0 vezes (range vazio).
        Entrada: item com 2 efeitos, onde o segundo é tipo 319.
        """
        efeitos = [
            (100, 0, 0, 0, ""),      # efeito qualquer no índice 0
            (319, 1, 5, 0, "keldorn"),  # efeito 319 no índice 1 (so para keldorn)
        ]
        item = item_com_efeitos(0x14, efeitos=efeitos)
        # Correto: encontra o efeito 319 no índice 1
        # Estragado (linha 89): range(0, 0-2) = range(0, -2) = vazio, não encontra nada
        self.assertEqual(len(item["so"]), 1)
        self.assertEqual(item["so"][0][3], "keldorn")

    def test_efeito_319_offset_calculo(self):
        """Linha 90: d[eo + 48*i] vs d[eo + 48 + i].
        Com primeiro=0, quantos=2: correto lê offsets eo+0 e eo+48; estragado lê eo+48 e eo+49.
        Entrada: item com 2 efeitos, onde o PRIMEIRO (índice 0) é tipo 319.
        """
        efeitos = [
            (319, 1, 5, 0, "keldorn"),  # efeito 319 no índice 0
            (100, 0, 0, 0, ""),         # efeito qualquer no índice 1
        ]
        item = item_com_efeitos(0x14, efeitos=efeitos)
        # Correto: lê índice 0 em eo+0, acha tipo 319
        # Estragado (linha 90): lê índice 0 em eo+48+0=eo+48 (que é o segundo efeito), não acha 319 no primeiro
        self.assertEqual(len(item["so"]), 1)
        self.assertEqual(item["so"][0][3], "keldorn")

    def test_nao_kit_byte_2D_shift(self):
        """Linha 93: d[0x2D] << 8 vs d[0x2D] << 9.
        Com byte 0x2D = 1: correto tem bit 8 setado; estragado tem bit 9 setado.
        Entrada: item com byte 0x2D = 1, demais bytes de nao_kit = 0.
        """
        item = item_com_nao_kit(byte2D=1)
        # Correto: nao_kit = 0 << 24 | 0 << 16 | 1 << 8 | 0 = 0x100
        # Estragado (linha 93): nao_kit = 0 << 24 | 0 << 16 | 1 << 9 | 0 = 0x200
        self.assertEqual(item["nao_kit"], 0x100)

    def test_ataques_multiplos_condicao_limite(self):
        """Linha 94: o + 0x38*i < len(d) vs o - 0x38*i < len(d).
        Com n=2 ataques, o=0x72, len(d)=0x72+0x38*2=0xE2:
        - i=0: correto 0x72 < 0xE2 (True), estragado 0x72 < 0xE2 (True)
        - i=1: correto 0x72+0x38=0xAA < 0xE2 (True), estragado 0x72-0x38=0x3A < 0xE2 (True)
        Precisa de caso onde o + 0x38*i >= len(d) mas o - 0x38*i < len(d).
        Isso acontece se n > ataques_reais. Ex: n=2, mas só 1 ataque no buffer (len=0x72+0x38=0xAA).
        - i=1: correto 0x72+0x38=0xAA < 0xAA (False), estragado 0x72-0x38=0x3A < 0xAA (True).
        """
        # Item declara 2 ataques mas buffer só tem espaço para 1 (0x72 + 0x38 = 0xAA)
        d = bytearray(0x72 + 0x38)  # espaço para 1 ataque só
        d[:8] = b"ITM V1  "
        struct.pack_into("<HI", d, 0x1C, 0x14, 0)
        d[0x22:0x24] = b"H1"
        d[0x3A:0x3B] = b"i"
        struct.pack_into("<IH", d, 0x64, 0x72, 2)  # diz que tem 2 ataques
        d[0x72] = 1  # primeiro ataque
        # segundo ataque não existe no buffer (len=0xAA)
        item = af.ler_item(bytes(d))
        # Correto: lê só o primeiro (i=1 falha na condição o+0x38*1=0xAA < 0xAA)
        # Estragado (linha 94): lê os dois (i=1 passa na condição o-0x38*1=0x3A < 0xAA)
        self.assertEqual(len(item["ataques"]), 1)
        self.assertEqual(item["ataques"][0], 1)


if __name__ == "__main__":
    unittest.main()
