import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_fichas as af  # noqa: E402


def itm(cat, nao=0, icone="i", ataque=1, desenho="H1"):
    d = bytearray(0x72 + 0x38)
    d[:8] = b"ITM V1  "
    struct.pack_into("<HI", d, 0x1C, cat, nao)
    d[0x22:0x24] = desenho.encode()
    d[0x3A:0x3A + len(icone)] = icone.encode()
    struct.pack_into("<IH", d, 0x64, 0x72, 1)
    d[0x72] = ataque
    return af.ler_item(bytes(d))


def bruto(classe, pos=None, magias=0, raca=1, tend=0x11, nivel=5, anim=0x6100):
    pos = pos or {}
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    struct.pack_into("<I", d, 0x28, anim)
    d[0x234], d[0x272], d[0x273], d[0x27B] = nivel, raca, classe, tend
    struct.pack_into("<I", d, 0x2A4, magias)
    nomes = list(pos.values())
    struct.pack_into("<3I", d, 0x2B8, 0x2D4, 0x2D4 + 80, len(nomes))
    slots = [-1] * 40
    for k, p in enumerate(pos):
        slots[af.POSICOES.index(p)] = k
    d += struct.pack("<40h", *slots)
    for n in nomes:
        d += n.encode().ljust(8, b"\0") + bytes(12)
    return bytes(d)


def cre(*a, **k):
    return af.ler_ficha(bruto(*a, **k))


ITENS = {"espada": itm(0x14, 1 << 18), "elmo": itm(0x07), "arco": itm(0x0F, ataque=4), "arcomag": itm(0x0F, ataque=2), "flecha": itm(0x05),
         "garra": itm(0x14, 0xFFFFFFFF, icone=""), "santo": itm(0x14, 1 << 1), "anao": itm(0x07, 1 << 27)}


def tipos(f):
    return [t for t, _ in af.defeitos(f, ITENS)]


class Fichas(unittest.TestCase):
    def test_linha_de_sorteio_nao_e_item_que_falta(self):
        self.assertEqual(af.sorteios("2DA V1.0\n*\n 1 2\nRNDTRE88 xbow04 xbow05\n\n"), {"rndtre88"})

    def test_certos(self):
        self.assertEqual(tipos(cre(2, {"arma1": "espada", "elmo": "elmo"})), [])
        self.assertEqual(tipos(cre(1, magias=2)), [])

    def test_magia(self):
        self.assertEqual(tipos(cre(1)), ["sem magia"])
        self.assertEqual(tipos(cre(5, nivel=1)), [])
        self.assertEqual(tipos(cre(5, nivel=2)), ["sem magia"])

    def test_uso(self):
        self.assertEqual(af.defeitos(cre(1, {"arma1": "espada"}, 1), ITENS), [("nao pode usar", "arma1: espada (classe)")])
        self.assertEqual(tipos(cre(2, {"arma1": "santo"}, tend=0x33)), ["nao pode usar"])
        self.assertEqual(tipos(cre(2, {"arma1": "santo"}, tend=0x11)), [])
        self.assertEqual(tipos(cre(4, {"elmo": "anao"})), ["nao pode usar"])
        self.assertEqual(tipos(cre(4, {"elmo": "anao"}, raca=4)), [])
        self.assertEqual(tipos(cre(2, {"arma1": "garra"})), [])
        self.assertEqual(tipos(cre(2, {"arma1": "sumiu"})), ["item que nao existe"])

    def test_municao(self):
        self.assertEqual(tipos(cre(2, {"arma1": "arco"})), ["sem municao"])
        self.assertEqual(tipos(cre(2, {"arma1": "arco", "mochila1": "flecha"})), [])
        self.assertEqual(tipos(cre(2, {"arma1": "arcomag"})), [])

    def test_sem_arma(self):
        self.assertEqual(tipos(cre(2)), [])  # civil
        self.assertEqual(tipos(cre(20)), [])
        self.assertEqual(tipos(cre(2, {"armadura": "elmo"})), ["guerreiro sem arma"])

    def test_excecao(self):
        self.assertTrue(af.excecao("perdue", "guerreiro sem arma", "guerreiro"))
        self.assertTrue(af.excecao("41priesf", "nao pode usar", "arma1: z4ax1hai (classe)"))
        self.assertIsNone(af.excecao("41priesf", "nao pode usar", "arma1: sw1h04 (classe)"))
        self.assertIsNone(af.excecao("perdue2", "guerreiro sem arma", "guerreiro"))

    def test_visual_so_gente(self):
        f = {"a": cre(2, {"elmo": "elmo"}), "b": cre(2, {"elmo": "elmo"}, anim=0x7F00)}
        arq, des = af.visual(f, ITENS, "elmo", {7})
        self.assertEqual((dict(arq), dict(des)), ({"elmo": 1}, {"H1": 1}))


if __name__ == "__main__":
    unittest.main()


def test_kit_e_efeito_319(monkeypatch):
    import auditar_fichas as a
    monkeypatch.setitem(a.KITS, 3, 0x4)
    f = {"tend": 0x11, "classe": 2, "raca": 1, "kit": 0x40030000, "genero": 1, "nome": 50, "interno": "koshi"}
    livre = {"nao": 0, "nao_kit": 0, "so": []}
    assert a.kit_da(f) == (0x4003, 0x4)
    assert a.proibido(f, {**livre, "nao_kit": 0x4}) == ["kit"]
    assert a.proibido({**f, "kit": 0x40000000}, {**livre, "nao_kit": 0x4}) == []
    assert a.proibido(f, {**livre, "so": [(1, 0, 11, "keldorn")]}) == ["so para outra pessoa"]
    assert a.proibido(f, {**livre, "so": [(1, 0, 11, "koshi"), (1, 0x10, 8, ""), (0, 2, 4, "")]}) == []
    assert a.proibido(f, {**livre, "so": [(0, 1, 4, "")]}) == ["proibido a esta pessoa"]
