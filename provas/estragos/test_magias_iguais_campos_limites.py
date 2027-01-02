import struct
import unittest

import magias_iguais as g


def spl(efeito=None):
    """.spl de uma habilidade só; efeito = (quando, duração) ou nada. Os textos dos casos são inventados."""
    d = bytearray(600)
    struct.pack_into("<IHI", d, 0x64, 0x100, 1, 0x130)
    struct.pack_into("<I", d, 0x50, 1)
    d[0x10C] = 1
    struct.pack_into("<HH", d, 0x10E, 30, 1)
    struct.pack_into("<HH", d, 0x11E, 1 if efeito else 0, 0)
    if efeito:
        d[0x130:0x160] = struct.pack("<HBBiiBBiBB8siiii", 12, 1, 0, 0, 0x10000, efeito[0], 0, efeito[1], 100, 100, b"\0" * 8, 6, 6, 0, 0)
    return bytes(d)


def campos(nome, texto, efeito=None):
    return g.campos(lambda _n, ext: spl(efeito) if ext == "spl" else b"", "saga", nome, texto, 1)


class TestCamposMutante(unittest.TestCase):
    TEXTO = "Magia de teste\n\nDeals 5d6 fire damage to all."

    def test_sem_dano_no_arquivo_vale_o_do_texto(self):
        self.assertEqual(campos("spwi999", self.TEXTO)["dano"][0], "5d6†")

    def test_dano_que_e_so_exemplo_nao_vale(self):
        self.assertIn("sppr203", g.SO_EXEMPLO)
        self.assertEqual(campos("sppr203", self.TEXTO)["dano"][0], "não tem")

    def test_texto_instantanea_e_arquivo_com_duracao(self):
        r = campos("spwi111", "Magia de teste\n\nDuration: Instantânea\n\nDeals 1d4+1 force damage.", (0, 100))
        self.assertIn("instantânea (o efeito que fica:", r["duração"][0])

    def test_permanente_nao_vira_instantanea(self):
        r = campos("spwi101", "Magia de teste\n\nDuration: 1 hour/level", (1, 0))
        self.assertNotIn("instantânea (o efeito que fica:", r["duração"][0])


if __name__ == "__main__":
    unittest.main()
