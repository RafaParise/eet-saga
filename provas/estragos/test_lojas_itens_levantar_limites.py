import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lojas_itens as li


class LeitorFake:
    def __init__(self, itens=None, stor=None, cres=None, ares=None, tlk=None):
        self.itens = itens or {}
        self.stor = stor or {}
        self.cres = cres or {}
        self.ares = ares or {}
        self.tlk = tlk or {}

    def nomes(self, ext):
        if ext == "itm":
            return sorted(self.itens.keys())
        if ext == "sto":
            return sorted(self.stor.keys())
        if ext == "cre":
            return sorted(self.cres.keys())
        if ext == "are":
            return sorted(self.ares.keys())
        return []

    def ler(self, nome, ext):
        if ext == "itm":
            return self.itens.get(nome, b"")
        if ext == "sto":
            return self.stor.get(nome, b"")
        if ext == "cre":
            return self.cres.get(nome, b"")
        if ext == "are":
            return self.ares.get(nome, b"")
        return b""

    def txt(self, i):
        if isinstance(i, int):
            return self.tlk.get(i, "")
        return ""


class TestLevantarEstragos(unittest.TestCase):
    def test_itm_nao_aceita_assinatura_sem_tamanho_minimo(self):
        # Linha 88: 'or' aceita ITM com len < 0x72; o 'and' certo rejeita.
        d = bytearray(106)  # < 0x72 (114)
        d[:4] = b"ITM "
        struct.pack_into("<ii", d, 8, 0, 0)
        l = LeitorFake(itens={"ITEM01": bytes(d)}, tlk={0: ""})
        itens, _lojas, _onde = li.levantar(l)
        self.assertNotIn("ITEM01", itens)

    def test_cre_precisa_de_assinatura_de_8_bytes(self):
        # Linha 102: 'd[:9]' rejeita CRE V1.0 com mais de 8 bytes; 'd[:8]' aceita.
        d = bytearray(0x400)
        d[:8] = b"CRE V1.0"
        struct.pack_into("<ii", d, 8, 0x300, 1)
        struct.pack_into("<II", d, 0x2BC, 0x300, 1)
        d[0x300:0x308] = b"CREITEM1"
        l = LeitorFake(cres={"CRE01": bytes(d)}, tlk={1: "nome1"})
        _itens, _lojas, onde = li.levantar(l)
        self.assertIn("creitem1", onde)

    def test_cre_offset_multiplica_20_por_k(self):
        # Linha 105: 'o + 20 + k' erra; o certo e 'o + 20 * k'.
        d = bytearray(0x400)
        d[:8] = b"CRE V1.0"
        struct.pack_into("<ii", d, 8, 0x300, 1)
        struct.pack_into("<II", d, 0x2BC, 0x300, 2)
        d[0x300:0x308] = b"CREITEM1"
        d[0x314:0x31C] = b"CREITEM2"
        l = LeitorFake(cres={"CRE01": bytes(d)}, tlk={1: "nome1", 2: "nome2"})
        _itens, _lojas, onde = li.levantar(l)
        self.assertIn("creitem1", onde)
        self.assertIn("creitem2", onde)

    def test_are_offset_multiplica_20_por_k(self):
        # Linha 112: 'o + 21 * k' erra; o certo e 'o + 20 * k'.
        d = bytearray(0x400)
        d[:8] = b"AREAV1.0"
        struct.pack_into("<H", d, 0x76, 2)
        struct.pack_into("<I", d, 0x78, 0x80)
        d[0x80:0x88] = b"AREAITM1"  # k=0, correto: o + 0
        d[0x94:0x9C] = b"AREAITM2"  # k=1, correto: o + 20
        l = LeitorFake(ares={"ARE01": bytes(d)}, tlk={1: "nome1", 2: "nome2"})
        _itens, _lojas, onde = li.levantar(l)
        self.assertIn("areaitm1", onde)
        self.assertIn("areaitm2", onde)


if __name__ == "__main__":
    unittest.main()
