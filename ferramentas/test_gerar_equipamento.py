"""A tabela de equipamento e o conferidor dela, com fichas falsas (sem o jogo)."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_equipamento as G  # noqa: E402
import provar_univo_eet as P  # noqa: E402

CAT = {"arow1": 5, "dart11": 24, "ohdart50": 24, "bull03": 14, "sw1h42": 20}
PILHA = {"arow1": 80, "dart11": 80, "ohdart50": 80, "bull03": 80, "potn08": 24}
ITENS = {"velho": {"flags": 0x2C, "pilha": 1, "nao_usa": 0}, "magico": {"flags": 0x6C, "pilha": 1, "nao_usa": 0},
         "novo": {"flags": 0x6C, "pilha": 1, "nao_usa": 0}, "proibido": {"flags": 0x6C, "pilha": 1, "nao_usa": 1 << 11}}


def cre(itens, prof, xp=100, magia=b"spwi101\0", outro=5):
    """ficha v2 de guerreiro com uma magia conhecida, um efeito que nao e proficiencia e os itens dados"""
    d = bytearray(0x2D4)
    d[:8], d[0x33], d[0x273] = b"CRE V1.0", 1, 2
    struct.pack_into("<I", d, 0x18, xp)
    efeitos = b""
    for op, p1, p2 in [(outro, 1, 1)] + [(233, n, t) for t, n in prof.items()]:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        struct.pack_into("<iI", e, 0x14, p1, p2)
        efeitos += e
    magias = magia + bytes(4)
    lista = b"".join(i.encode().ljust(8, b"\0") + struct.pack("<HHHHI", 0, q, 0, 0, 1) for i, q in itens.values())
    pos = b"".join(struct.pack("<h", list(itens).index(p) if p in itens else -1) for p in G.POSICOES) + bytes(6)
    o_efe = 0x2D4 + len(magias)
    o_it = o_efe + len(efeitos)
    struct.pack_into("<11I", d, 0x2A0, 0x2D4, 1, 0x2D4, 0, 0x2D4, 0, o_it + len(lista), o_it, len(itens), o_efe, 1 + len(prof))
    return bytes(d) + magias + efeitos + lista + pos


class Tabela(unittest.TestCase):
    def montar(self, nome, itens):
        return G.montar(nome, itens, lambda i: CAT.get(i, 0), lambda i: PILHA.get(i, 1))

    def test_municao_tem_teto_e_sobe_para_mais_2(self):
        r = self.montar("Ajantis", {"arma1": ("sw1h02", 1), **{f"aljava{k}": ("arow1", 80) for k in (1, 2, 3)}, "mochila1": ("arow1", 80)})
        self.assertEqual(r, {"arma1": ("sw1h42", 1), "aljava1": ("arow1", 80), "aljava2": ("arow1", 80)})

    def test_proprio_fica_fora_e_pocao_tem_teto(self):
        self.assertEqual(self.montar("Minsc", {"rapido1": ("potn17", 6), "rapido2": ("potn08", 24), "mochila1": ("misc84", 1)}),
                         {"rapido2": ("potn08", 6)})

    def test_edwin_sem_bala_e_skie_com_seta(self):
        self.assertNotIn("aljava1", self.montar("Edwin", {"aljava1": ("bull03", 80)}))
        self.assertEqual(self.montar("Skie", {"aljava1": ("arow05", 80)})["aljava1"], ("bolt04", 80))

    def test_gerado_volta_igual_e_as_partes_somam_o_todo(self):
        tab = {"A": (["a1", "a2"], {89: 2}, {"arma1": ("sw1h42", 1)}), "B": (["b1"], {96: 1}, {"armadura": ("rgclc14a", 1)})}
        t = G.tpa(tab, ["velho"])
        lida = P.tabela_equipamento(t)
        self.assertEqual(lida, {"a1": ({89: 2}, {"arma1": ("sw1h42", "", 1)}), "a2": ({89: 2}, {"arma1": ("sw1h42", "", 1)}),
                                "b1": ({96: 1}, {"armadura": ("rgclc14a", "clck14", 1)})})
        partes = [P.tabela_equipamento(P.fatiar(t, (k, 2))) for k in range(2)]
        self.assertEqual({**partes[0], **partes[1]}, lida)
        self.assertIn("~velho~", P.fatiar(t, (1, 2)))


class Fichas(unittest.TestCase):
    A = cre({"arma1": ("velho", 1), "manto": ("magico", 1)}, {89: 1})
    PEDE = ({89: 2}, {"arma1": ("novo", "", 1)})

    def erros(self, depois, pede=None):
        prof, itens = pede or self.PEDE
        return P.conferir_cre("x", self.A, depois, prof, itens, ITENS.get)

    def test_certo(self):
        self.assertEqual(self.erros(cre({"arma1": ("novo", 1), "manto": ("magico", 1)}, {89: 2}, magia=b"SPWI101\0")), [])

    def test_reprova(self):
        bom = {"arma1": ("novo", 1), "manto": ("magico", 1)}
        for nome, d in {"xp": cre(bom, {89: 2}, xp=1), "proficiencia": cre(bom, {89: 1}), "perdeu o magico": cre({"arma1": ("novo", 1)}, {89: 2}),
                        "arma errada": cre({"arma1": ("velho", 1), "manto": ("magico", 1)}, {89: 2}), "magia": cre(bom, {89: 2}, magia=b"spwi102\0"),
                        "outro efeito": cre(bom, {89: 2}, outro=6)}.items():
            self.assertTrue(self.erros(d), nome)
        self.assertTrue(self.erros(cre({"arma1": ("proibido", 1), "manto": ("magico", 1)}, {89: 2}), ({89: 2}, {"arma1": ("proibido", "", 1)})))

    def test_so_aceita_completar_magia_que_a_ficha_ja_declarava(self):
        a = [(0, 3, 3, 0, 2, [b"m1"])]
        self.assertTrue(P.mesmos_espacos(a, a) and P.mesmos_espacos(a, [(0, 3, 3, 0, 2, [b"m1", b"m1"])]))
        for ruim in ([(0, 3, 3, 0, 2, [b"m2"])], [(0, 3, 3, 0, 2, [])], [(0, 4, 3, 0, 2, [b"m1"])], [(0, 3, 3, 0, 3, [b"m1"] * 3)], []):
            self.assertFalse(P.mesmos_espacos(a, ruim), ruim)

    def test_cre_a_mais(self):
        self.assertTrue(P.conferir_equipamento({}, {}, {"y"}, {}, ITENS.get))


if __name__ == "__main__":
    unittest.main()
