import struct
import unittest
import presos_ao_alinhamento as p


class LeitorFake:
    def __init__(self, dword_0x1e=1 << 1, strref_ident=100, strref_geral=200,
                 tipo_0x1c=0x0F, item_em_cre=True, txt_ident="Espada Teste",
                 txt_geral="Nome Geral", strrefs_validos=None):
        self.dword_0x1e = dword_0x1e
        self.strref_ident = strref_ident
        self.strref_geral = strref_geral
        self.tipo_0x1c = tipo_0x1c
        self.item_em_cre = item_em_cre
        self.txt_ident = txt_ident
        self.txt_geral = txt_geral
        if strrefs_validos is None:
            strrefs_validos = {strref_ident: txt_ident, strref_geral: txt_geral}
        self.tlk = strrefs_validos

    def nomes(self, ext):
        if ext == "itm":
            return ["item1"]
        if ext == "cre" and self.item_em_cre:
            return ["cre1"]
        return []

    def ler(self, n, e):
        if n == "item1" and e == "itm":
            d = bytearray(0x80)
            d[:4] = b"ITM "
            struct.pack_into("<ii", d, 8, self.strref_geral, self.strref_ident)
            struct.pack_into("<IH", d, 0x18, 0, self.tipo_0x1c)
            struct.pack_into("<IH", d, 0x64, 0x70, 0)
            struct.pack_into("<I", d, 0x60, 0)
            struct.pack_into("<I", d, 0x1E, self.dword_0x1e)
            struct.pack_into("<i", d, 0xC, self.strref_ident)
            struct.pack_into("<i", d, 8, self.strref_geral)
            struct.pack_into("<H", d, 0x1C, self.tipo_0x1c)
            return bytes(d)
        if n == "cre1" and e == "cre":
            d = bytearray(0x320)
            d[:8] = b"CRE V1.0"
            struct.pack_into("<II", d, 0x2BC, 0x300, 1)
            if self.item_em_cre:
                struct.pack_into("<8s", d, 0x300, b"item1\0\0")
            return bytes(d)
        return b""

    def txt(self, i):
        return self.tlk.get(i, "")


class TestEstragoLinha32(unittest.TestCase):
    """linha 32: [0] virou [1] no unpack do dword de 0x1E -> IndexError"""
    def test_dword_0x1e_usa_byte_0(self):
        l = LeitorFake()
        self.assertEqual(p.itens(l), [("item1", "Espada Teste", "arma", frozenset({"mau"}))])


class TestEstragoLinha33(unittest.TestCase):
    """linha 33: and virou or -> item sem local no jogo entra na saida"""
    def test_item_sem_local_nao_entra(self):
        l = LeitorFake(item_em_cre=False)
        self.assertEqual(p.itens(l), [])


class TestEstragoLinha34(unittest.TestCase):
    """linha 34: [0] virou [1] no segundo strref -> IndexError quando o primeiro txt e vazio"""
    def test_nome_fallback_para_strref_geral(self):
        l = LeitorFake(strref_ident=999, strref_geral=200, strrefs_validos={200: "Nome Geral"})
        self.assertEqual(p.itens(l), [("item1", "Nome Geral", "arma", frozenset({"mau"}))])


class TestEstragoLinha35(unittest.TestCase):
    """linha 35: 0x1C virou 29 no unpack do tipo -> tipo errado"""
    def test_tipo_usa_0x1c_nao_29(self):
        l = LeitorFake()
        self.assertEqual(p.itens(l)[0][2], "arma")


if __name__ == "__main__":
    unittest.main()
