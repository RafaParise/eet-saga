import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lojas_itens as li  # noqa: E402


class Lojas(unittest.TestCase):
    def test_item_le_marcas_categoria_e_ataques(self):
        d = bytearray(0x72 + 2 * 0x38)
        d[:8] = b"ITM V1  "
        struct.pack_into("<ii8sIH", d, 8, 10, 11, b"ABCDEFGH", 0x4 | 0x2, 0x19)
        struct.pack_into("<IIH", d, 0x60, 2, 0x72, 2)
        d[0x72], d[0x72 + 0x38] = 2, 1
        i = li.ler_itm(bytes(d))
        self.assertEqual((i["geral"], i["ident"], i["cat"], i["enc"]), (10, 11, 0x19, 2))
        self.assertTrue(i["duas_maos"] and i["arremesso"] and i["corpo"])

    def test_loja(self):
        d = bytearray(0x9C)
        d[:8] = b"STORV1.0"
        struct.pack_into("<Ii", d, 8, 0, 77)
        struct.pack_into("<II", d, 0x34, 0x9C, 1)
        d += struct.pack("<8sHHHHIII", b"AX1H04", 0, 1, 0, 0, 0, 3, 1)
        self.assertEqual(li.ler_sto(bytes(d)), (0, 77, [("ax1h04", 3, True)]))

    def test_sem_arremesso(self):
        itens = {**{n: {"cat": c} for n, c in (("dagg05", 0x10), ("ax1h04", 0x19), ("bdhamm03", 0x15), ("sper04", 0x1D), ("sw1h01", 0x14), ("potn08", 9))}}
        def loja(tipo, *v):
            return {"tipo": tipo, "nome": "x", "itens": [(i, 1, False) for i in v]}
        todas = ("dagg05", "ax1h04", "bdhamm03", "sper04")
        lojas = {"certa": loja(0, *todas), "pocao": loja(0, "potn08"), "sopa": loja(2, "potn08"), "armas": loja(2, "sw1h01"), "templo": loja(3, "potn08"),
                 "bau": loja(0, "sw1h01")}
        self.assertEqual([n for n, _, _ in li.sem_arremesso(itens, lojas, lambda n: n != "bau")], ["armas", "pocao"])

    def test_unico_so_quando_o_nome_muda(self):
        self.assertFalse(li.unico("Espada Longa", "Espada Longa +2"))
        self.assertTrue(li.unico("Botas", "O Abraço do Gelo"))
        self.assertFalse(li.unico("Botas", ""))


if __name__ == "__main__":
    unittest.main()
