"""Testes que pegam os estragos na funcao efeitos.
Um test_ por estrago que tem prova; o que nao tem prova fica de fora.
"""
import struct
import unittest

import faixas_certas as fc


def make_spl(globais=(), habilidades=(), ig=0, ng=0):
    """Cria um .spl com efeitos globais e de habilidades nos offsets corretos.
    globais: lista de (op, mx, mn, sv) para os efeitos globais (ig..ig+ng-1)
    habilidades: lista de (q, i_base, [(op, mx, mn, sv), ...]) para cada habilidade
    ig: numero de efeitos globais antes destes; ng: numero de efeitos globais no header
    """
    total = ig + ng + sum(q for q, _, _ in habilidades)
    b = bytearray(0x72 + 0x28 + 48 * total)
    struct.pack_into("<IHIHH", b, 0x64, 0x72, len(habilidades), 0x9A, ig, ng)
    # efeitos globais: em oe + 48 * (ig + i) para i in range(ng)
    for i, (op, mx, mn, sv) in enumerate(globais):
        o = 0x9A + 48 * (ig + i)
        struct.pack_into("<H", b, o, op)
        struct.pack_into("<iiI", b, o + 0x1C, mx, mn, sv)
    # efeitos de cada habilidade
    offset_hab = 0x9A + 48 * (ig + ng)
    for a, (q, i_base, efs) in enumerate(habilidades):
        struct.pack_into("<HH", b, 0x72 + 0x28 * a + 0x1E, q, i_base)
        for k, (op, mx, mn, sv) in enumerate(efs):
            o = offset_hab + 48 * k
            struct.pack_into("<H", b, o, op)
            struct.pack_into("<iiI", b, o + 0x1C, mx, mn, sv)
            if op == 999:
                b[o + 0x14:o + 0x1C] = b"UVRPORM\0"
    return bytes(b)


def make_itm(efs=(), na=1, oe=0xAA, tam_buf=None):
    """Cria um .itm com na habilidades e efeitos nos offsets corretos.
    tam_buf: tamanho do buffer (None = so o suficiente para as habilidades escritas)
    """
    if tam_buf is None:
        tam_buf = 0x72 + 0x38 * na + 48 * len(efs)
    b = bytearray(tam_buf)
    struct.pack_into("<IHIHH", b, 0x64, 0x72, na, oe, 0, 0)
    for a in range(na):
        struct.pack_into("<HH", b, 0x72 + 0x38 * a + 0x1E, len(efs), a)
    for k, (op, mx, mn, sv) in enumerate(efs):
        o = oe + 48 * k
        struct.pack_into("<H", b, o, op)
        struct.pack_into("<iiI", b, o + 0x1C, mx, mn, sv)
    return bytes(b)


class TestEfeitosEstragos(unittest.TestCase):
    """Cada teste usa uma entrada que faz a linha certa e a estragada darem resultado diferente."""

    def test_estrago_linha_25_offsets_globais_errados(self):
        """Linha 25: 48 * (ig + i) -> 48 + (ig + i).
        Com ig=2, ng=2, os globais estao em oe+96 e oe+144; o estragado le em oe+50 e oe+51 (lixo).
        """
        globais = [(100, 1, 1, 0), (101, 2, 2, 0)]
        habilidades = [(1, 4, [(13, 5, 3, 0)])]  # q=1, i_base=4 (apos os 4 globais)
        b = make_spl(globais, habilidades, ig=2, ng=2)
        efs = fc.efeitos(b, "spl")
        # Original: 3 efeitos validos (2 globais + 1 da habilidade)
        self.assertEqual(len(efs), 3, f"Original deveria ler 3 efeitos, leu {len(efs)}: {efs}")
        self.assertIn((100, 1, 1, 0), efs)
        self.assertIn((101, 2, 2, 0), efs)
        self.assertIn((13, 5, 3, 0), efs)

    def test_estrago_linha_27_inclui_habilidade_invalida(self):
        """Linha 27: oa + tam * (a + 1) <= len(b) -> oa - tam * (a + 1) <= len(b).
        Com itm (tam=0x38), na=2 e buffer so para 1 habilidade + 1 efeito:
        original nao le a segunda (0xE2 > len(b)); estragado le (0x02 <= len(b)).
        """
        # 1 efeito em oe=0xAA, buffer com 0xDA bytes (suficiente para 1 habilidade + efeito)
        b = bytearray(make_itm(efs=[(13, 5, 3, 0)], na=2, oe=0xAA, tam_buf=0xDA))
        # Segunda habilidade em 0x72 + 0x38 = 0xAA: q=1, i=0
        struct.pack_into("<HH", b, 0xAA + 0x1E, 1, 0)
        efs_lidos = fc.efeitos(b, "itm")
        # Original: so 1 efeito (da primeira habilidade)
        self.assertEqual(len(efs_lidos), 1, f"Original deveria ler 1 efeito, leu {len(efs_lidos)}: {efs_lidos}")
        self.assertEqual(efs_lidos[0][0], 13)

    def test_estrago_linha_30_filtro_uvrporm_falha(self):
        """Linha 30: and -> or no filtro UVRPORM.
        Efeito com nome UVRPORM deve ser excluido; com 'or' ele passa.
        """
        b = make_spl(globais=(), habilidades=[(1, 0, [(999, 1, 1, 0)])], ig=0, ng=0)
        efs = fc.efeitos(b, "spl")
        # Original deve filtrar UVRPORM e retornar lista vazia
        self.assertEqual(efs, [], f"Original deveria filtrar UVRPORM, leu {efs}")


if __name__ == "__main__":
    unittest.main()
