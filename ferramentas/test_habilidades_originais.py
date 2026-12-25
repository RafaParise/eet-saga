"""Sem jogo: magias e tabelas falsas, montadas byte a byte."""
import struct
import tempfile
import unittest
from pathlib import Path

import habilidades_originais as h
import rastro_mods as r


def ef(op, a=0, b=0, dur=0, rec="", tempo=0, dados=(0, 0)):
    return struct.pack("<HBBiiBBiBB8siiiii", op, 2, 0, a, b, tempo, 0, dur, 100, 0, rec.encode().ljust(8, b"\0"), *dados, 0, 0, 0)


def spl(*formas, alvo=1):
    d = bytearray(0x72)
    d[:8] = b"SPL V1  "
    ho, eo = 0x72, 0x72 + 40 * len(formas)
    struct.pack_into("<IHIHH", d, 0x64, ho, len(formas), eo, 0, 0)
    cab, efs, k = b"", b"", 0
    for i, f in enumerate(formas):
        c = bytearray(40)
        c[0], c[0xC] = 1, alvo
        struct.pack_into("<HHH", c, 0xE, 1, i + 1, 1)
        struct.pack_into("<HH", c, 0x1E, len(f), k)
        cab, efs, k = cab + bytes(c), efs + b"".join(f), k + len(f)
    return bytes(d) + cab + efs


def clab(*cels):
    return ("2DA V1.0\n****\n  " + " ".join(str(i + 1) for i in range(len(cels))) + "\nABILITY1 " + " ".join(cels) + "\n").encode()


def fonte(**arq):
    return h.Fonte(lambda n, e: arq.get(f"{n}_{e}"))


def um(a, b, ta=("GA_X",), tb=("GA_X",)):
    o, f = fonte(x_spl=a), fonte(**(b if isinstance(b, dict) else {"x_spl": b}))
    ((k, nv),) = h.poderes(clab(*ta)).items()
    return h.comparar_poder(o, k, nv, f, h.poderes(clab(*tb)), len(ta))


class Comparar(unittest.TestCase):
    def test_igual(self):
        self.assertEqual(um(spl([ef(0, 2, 0, 60)]), spl([ef(0, 2, 0, 60)]))[0], "igual")

    def test_duracao_outra_e_diferenca(self):  # o caso da Proteção contra o Mal: 60 s contra 7200 s
        self.assertEqual(um(spl([ef(233, 1, 117, 60)]), spl([ef(233, 1, 117, 7200)]))[0], "difere")

    def test_cor_e_icone_nao_contam(self):
        self.assertEqual(um(spl([ef(0, 2, 0, 60)]), spl([ef(0, 2, 0, 60), ef(142, 0, 9, 60)]))[0], "visual")

    def test_marcador_e_tecnico(self):
        self.assertEqual(um(spl([ef(0, 2, 0, 60)]), spl([ef(0, 2, 0, 60), ef(328, 1, 80, 60)]))[0], "tecnico")

    def test_mesmo_poder_com_outro_nome(self):
        r_ = um(spl([ef(0, 2, 0, 60)]), {"y_spl": spl([ef(0, 2, 0, 60)])}, tb=("GA_Y",))
        self.assertEqual(r_[:2], ("igual", "y"))

    def test_mesmo_nome_outro_conteudo_nao_e_igual(self):  # o SPCL212 do IWD1 é outro poder
        self.assertNotIn(um(spl([ef(0, 2, 0, 60)]), spl([ef(12, 9, 0, 0)]))[0], h.BONS)

    def test_magia_chamada_conta(self):
        o = fonte(x_spl=spl([ef(146, 0, 1, rec="Z")]), z_spl=spl([ef(17, 8)]))
        f = fonte(x_spl=spl([ef(146, 0, 1, rec="Z")]), z_spl=spl([ef(17, 4)]))
        self.assertEqual(h.comparar_poder(o, ("GA", "x"), [1], f, {("GA", "x"): [1]})[0], "difere")

    def test_nivel_e_teto_da_tabela_original(self):
        a = spl([ef(0, 2, 0, 60)])
        self.assertEqual(um(a, a, ("GA_X", "****"), ("****", "GA_X"))[0], "nivel")
        self.assertEqual(um(a, a, ("GA_X",), ("GA_X", "GA_X"))[0], "igual")  # a extensão além do original não é erro

    def test_sumiu(self):
        self.assertEqual(um(spl([ef(0, 2)]), spl([ef(0, 2)]), tb=("****",))[0], "sumiu")

    def test_forma_a_menos_nao_e_igual(self):
        self.assertFalse(h.mesmos_numeros(fonte(x_spl=spl([ef(17, 2)], [ef(17, 4)])), "x", fonte(x_spl=spl([ef(17, 2)])), "x"))

    def test_magia_que_chama_a_si_mesma_nao_trava(self):
        f = fonte(x_spl=spl([ef(146, 0, 1, rec="X"), ef(0, 1)]))
        self.assertTrue(f.conteudo("x"))
        self.assertTrue(h.numeros(f, "x"))


class Fechar(unittest.TestCase):
    M = [{"kit": "K", "jogo": j, "poder": p, "resposta": r_} for j, p, r_ in
         (("BG2", "a", "igual"), ("BG2", "b", "difere"), ("IWD1", "a", "difere"), ("IWD1", "b", "sumiu"))]

    def test_vale_o_jogo_mais_proximo(self):
        ref, ruins, com = h.fechar(self.M, {})["K"]
        self.assertEqual((ref, [m["poder"] for m in ruins], com), ("BG2", ["b"], []))

    def test_motivo_escrito_tira_da_lista(self):
        self.assertEqual(h.fechar(self.M, {"b": "x"})["K"][1], [])
        self.assertEqual(len(h.fechar(self.M, {"OUTRO:b": "x"})["K"][1]), 1)


class Rastro(unittest.TestCase):
    def test_refaz_a_historia(self):
        with tempfile.TemporaryDirectory() as t:
            j = Path(t)
            (j / "WeiDU.log").write_text("// log\n~A/SETUP-A.TP2~ #0 #0 // Cria: v1\n~B/B.TP2~ #0 #5 // Muda: v2\n~C/C.TP2~ #0 #1 // sem cópia\n")
            for mod, comp in (("a", 0), ("b", 5)):
                (j / f"weidu_external/backup/{mod}/{comp}").mkdir(parents=True)
            (j / "weidu_external/backup/a/0/UNINSTALL.0").write_text("override/x.spl\n")
            (j / "weidu_external/backup/b/5/X.SPL").write_bytes(b"depois de A")
            i = r.Historia(j)
            v = i.versoes("x.spl", b"original", b"final")
            self.assertEqual([b for _, b in v], [b"original", b"depois de A", b"final"])
            self.assertEqual([i.rotulo(k)[:3] for k, _ in v[1:]], ["a 0", "b 5"])
            self.assertEqual(i.sem_copia, [("c", 1)])


if __name__ == "__main__":
    unittest.main()
