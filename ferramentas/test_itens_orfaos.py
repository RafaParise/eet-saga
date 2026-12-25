import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_orfaos as io_  # noqa: E402


def itm(nome):
    d = bytearray(0x72)
    d[:8] = b"ITM V1  "
    struct.pack_into("<ii", d, 8, nome, nome)
    struct.pack_into("<H", d, 0x1C, 0x14)
    return bytes(d)


def sto(*itens):
    d = bytearray(0x9C)
    d[:8] = b"STORV1.0"
    struct.pack_into("<II", d, 0x34, 0x9C, len(itens))
    for i in itens:
        d += i.encode().ljust(8, b"\0") + bytes(20)
    return bytes(d)


def are(*itens):
    d = bytearray(0x11C)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<HI", d, 0x76, len(itens), 0x11C)
    for i in itens:
        d += i.encode().ljust(8, b"\0") + bytes(12)
    return bytes(d)


def acao(num, a, b=""):
    return f'RS\nRE\n100AC\n{num}OB\n0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n0 0 0"{a}" "{b}" AC\nRE\nRS\n'


class Falso:
    def __init__(self, arq, tlk):
        self.arq, self.tlk = arq, tlk

    def nomes(self, ext):
        return sorted(n[:-4] for n in self.arq if n.endswith("." + ext))

    def ler(self, nome, ext):
        return self.arq[f"{nome}.{ext}"]

    def txt(self, i):
        return self.tlk[i] if 0 <= i < len(self.tlk) else ""


class Orfaos(unittest.TestCase):
    def test_classes(self):
        tlk = ["Chao", "Loja aberta", "Loja fechada", "Dado", "Pedido", "Sorteio", "Tirado", "Chao"]
        arq = {n + ".itm": itm(k) for k, n in enumerate(["chao", "vende", "some", "dado", "pedido", "sorte", "tirado", "copia"])}
        arq["ar1.are"] = are("chao", "L1TRES")
        arq["aberta.sto"], arq["fechada.sto"] = sto("vende"), sto("some")
        arq["a.bcs"] = (acao(150, "aberta") + acao(82, "DADO") + acao(204, "tirado") + 'TR\n16399 0 0 0 0 "pedido" "" OB\nTR\n').encode()
        arq["rndtres.2da"] = b"2DA V1.0\n*\n 1 2\nL1TRES sorte*2 *\nL9TRES some\n"
        v = {n: c for c, n, *_ in io_.classificar(Falso(arq, tlk))}
        self.assertEqual(v, {"some": "OCULTO", "pedido": "PEDIDO", "tirado": "PEDIDO"})

    def test_alvo(self):
        arq = {"x.itm": itm(0), "y.itm": itm(1)}
        self.assertEqual([x[1] for x in io_.classificar(Falso(arq, ["X", "Y"]), {"y"})], ["y"])


    def test_efeito_de_magia_conta_como_fonte(self):
        d = bytearray(0x72 + 48 * 3)
        struct.pack_into("<I", d, 0x6A, 0x72)
        for i, (op, r) in enumerate(((151, b"DRAGBLUE"), (122, b"POCAO"), (111, b"SHAMMR"))):
            struct.pack_into("<H", d, 0x72 + 48 * i, op)
            d[0x72 + 48 * i + 0x14:0x72 + 48 * i + 0x14 + len(r)] = r
        self.assertEqual(io_.de_efeitos(bytes(d), "spl"), ({"dragblue"}, {"pocao"}, {"shammr"}))


if __name__ == "__main__":
    unittest.main()
