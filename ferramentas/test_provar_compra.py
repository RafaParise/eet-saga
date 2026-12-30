import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_compra as P  # noqa: E402


class Testes(unittest.TestCase):
    C = {"highhedg": [("clck30", "Capa")], "ribald": [("blun23", "Maça")]}

    def test_comparar(self):
        self.assertEqual(P.comparar((10, set()), (5, {"clck30", "blun23", "z1gengle", "z1gengol"}), self.C), [])
        self.assertEqual(len(P.comparar((10, {"clck30"}), (10, {"clck30"}), self.C)), 5)

    def test_fases(self):
        f = P.fases(self.C)
        self.assertEqual(len(f), 2 + 5 * 2 + 4)
        self.assertIn('StartStore("ribald"', f[7][1])
        self.assertEqual(len(P.fases(self.C, carta=False)), 2 + 5 * 2 + 2)

    def test_soltos_nao_pedem_a_carta(self):
        self.assertEqual(P.comparar((10, set()), (5, {"clck30", "blun23"}), self.C, carta=False), [])

    def test_arremesso_uma_loja_por_jogo_e_todos_os_tipos(self):
        letras = "abcdefghi"
        prateleira = {f"uvr{c}{n}{e}": 0 for c in letras for n in (1, 2) for e in "gf"}
        vende = {j: {i: {f"loja{k}": True, "taverna": True, "fraca": False} for i in prateleira} for k, j in enumerate(P.av.JOGOS)}
        tipo = lambda s: 1 if s == "taverna" else 0  # noqa: E731
        um, dois = (P.escolher_arremesso(vende, tipo, m) for m in (1, 2))
        self.assertEqual((list(um), list(dois)), ([f"loja{k}" for k in range(4)], [f"loja{k}" for k in range(4, 8)]))
        self.assertEqual({i[3] for x in (um, dois) for it in x.values() for i in it}, set(letras))
        self.assertTrue(all(len({i[3] for i in it}) == 3 for it in um.values()))

    def test_malho_o_melhor_de_cada_jogo_e_a_prateleira(self):
        prat, de = {"a": [0, 1], "b": [0, 1, 2], "t": [0, 4], "c": [0, 1, 2]}, {"a": "bg1", "b": "bg1", "t": "bg1", "c": "bg2"}
        self.assertEqual(P.escolher_malho(prat, de, lambda s: int(s == "t")), {"b": ["uvmal2"], "c": ["uvmal2"]})
        c = {"b": [("uvmal2", "M")], "c": [("uvmal2", "M")]}
        from collections import Counter
        self.assertEqual(P.comparar((10, Counter()), (5, Counter(uvmal2=2)), c, carta=False), [])
        self.assertEqual(len(P.comparar((10, Counter()), (5, Counter(uvmal2=1)), c, carta=False)), 1)  # uma das lojas falhou
        self.assertEqual(P.comparar((10, Counter(), Counter()), (5, Counter(uvmal2=1), Counter(uvmal2=2)), c, carta=False), [])  # os dois na mesma pilha

    def test_estoque_que_acaba_reprova(self):
        import struct
        def loja(infinito):
            return b"STORV1.0" + struct.pack("<Ii", 0, 0) + bytes(0x24) + struct.pack("<II", 0x9C, 1) + bytes(0x9C - 0x3C) + b"clck30\0\0" + bytes(12) + struct.pack("<II", 1, infinito)
        c = {"highhedg": self.C["highhedg"]}
        self.assertEqual(P.acabou({"HIGHHEDG.STO": loja(1)}, c), [])
        self.assertEqual(len(P.acabou({"HIGHHEDG.STO": loja(0)}, c)), 1)
        self.assertEqual(len(P.acabou({}, c)), 1)

    DOC = """# x
## BG1: 4

| Loja | Tipo | Item | Arquivo | Preço | Classe | Onde ainda se acha |
|---|---|---|---|---|---|---|
| boa | anel | Anel A | aa | 100 | único | BG1 |
| boa | anel | Anel | ab | 100 | único | BG1 |
| boa | anel | Anel C | ac | 100 | único | BG1 |
| boa | pocao | Poção | pp | 10 | comum | ? |
| bar | pocao | Cerveja | ce | 10 | comum | ? |
"""

    def test_resto_dois_unicos_e_um_comum_de_nome_que_nao_se_repete(self):
        lista = P.ler_resto(self.DOC)
        self.assertEqual(len(lista["BG1"]), 5)
        prat = {"boa": [("aa", "Anel A"), ("ab", "Anel"), ("ac", "Anel C"), ("pp", "Poção")], "bar": [("ce", "Cerveja")]}
        self.assertEqual(P.escolher_resto(lista, prat, lambda s: int(s == "bar")), ({"boa": [("aa", "Anel A"), ("pp", "Poção")]}, {"boa": "ac"}, {("boa", "aa")}))
        with self.assertRaises(SystemExit):
            P.escolher_resto(lista, prat, lambda s: 1)

    def test_resto_loja_com_um_unico_so_ou_nenhum(self):
        dois = [("dois", "ua", "Anel", True), ("dois", "ub", "Elmo", True), ("dois", "cc", "Dardo", False)]
        um = [("um", "vaca", "Invocar Vaca", True), ("um", "flecha", "Flecha", False)] + [("cheia", f"m{k}", f"Malha {k}", False) for k in range(9)]
        prat = lambda xs: {s: [(i, n) for t, i, n, _u in xs if t == s] for s in {x[0] for x in xs}}  # noqa: E731
        # BG1 da leva 13: um unico so; a loja com os dois tipos ganha da que tem mais itens, e nela nao ha trava a provar
        c, ja, unico = P.escolher_resto({"BG1": um, "BG2": dois}, prat(um + dois), lambda s: 0)
        self.assertEqual(c, {"um": [("vaca", "Invocar Vaca"), ("flecha", "Flecha")], "dois": [("ua", "Anel"), ("cc", "Dardo")]})
        self.assertEqual((ja, unico), ({"dois": "ub"}, {("um", "vaca"), ("dois", "ua")}))
        c, ja, unico = P.escolher_resto({"BG1": um[2:], "BG2": dois}, prat(um[2:] + dois), lambda s: 0)
        self.assertEqual((c["cheia"], ja, unico), ([("m0", "Malha 0")], {"dois": "ub"}, {("dois", "ua")}))
        with self.assertRaises(SystemExit):  # sem dois unicos em lugar nenhum a trava ficaria sem prova
            P.escolher_resto({"BG1": um}, prat(um), lambda s: 0)

    def test_resto_prateleira_do_save(self):
        import struct
        def loja(*xs):
            corpo = b"".join(i.encode().ljust(8, b"\0") + bytes(12) + struct.pack("<II", q, 0) for i, q in xs)
            return b"STORV1.0" + struct.pack("<Ii", 0, 0) + bytes(0x24) + struct.pack("<II", 0x9C, len(xs)) + bytes(0x9C - 0x3C) + corpo
        c, ja, havia = {"boa": [("aa", "Anel A"), ("pp", "Poção")]}, {"boa": "ac"}, {("boa", "pp"): 5}
        u = {("boa", "aa")}
        falhas = lambda *xs: len(P.prateleira_do_resto({"BOA.STO": loja(*xs)}, c, ja, havia, u))  # noqa: E731
        self.assertEqual(falhas(("pp", 4)), 0)
        self.assertEqual(falhas(("pp", 5)), 1)  # comprado sem baixar o estoque
        self.assertEqual(falhas(("pp", 4), ("aa", 1)), 1)  # o unico nao saiu
        self.assertEqual(falhas(("pp", 4), ("ac", 1)), 1)  # a trava nao tirou o que a equipe ja tem
        self.assertEqual(P.prateleira_do_resto({"BOA.STO": loja(("pp", 4), ("ac", 1))}, c, {}, havia, u), [])  # sem trava combinada, nada a cobrar
        self.assertEqual(len(P.prateleira_do_resto({}, c, ja, havia, u)), 1)


if __name__ == "__main__":
    unittest.main()
