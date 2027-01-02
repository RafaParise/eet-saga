import unittest

import poderes_bhaal as b


def acao(n, num=0, nome=""):
    v = "0 0 0 0 0 0 0 0 0 0 0 0 0 \"\"OB\n"
    return f"AC\n{n}OB\n{v}OB\n{v}OB\n{v}{num} 0 0 0 0\"{nome}\" \"\" AC\n"


def bloco(acoes, cond="16399 1 0 0 0 \"GLOBALX\" \"\" OB\n"):
    return f"CR\nCO\nTR\n{cond}TR\nCO\nRS\nRE\n100{acoes}RE\nRS\nCR\n"


class TestEstragoLinha67Descansa(unittest.TestCase):
    """Prova que o 'and' em linha 67 é necessário para detectar a cena UVBHCON com AC 96OB."""

    def test_uvbhcon_sem_96ob_nao_faz_descansa(self):
        """Bloco uvbhcon sem AC 96OB: descansa deve ser False, CONTA nao se aplica."""
        uvbhcon_sem_96 = ("uvbhcon", bloco(acao(147, 0, "SPIN101")))
        tira_sonho = ("cut41c", bloco(acao(147, 0, "SPIN101") + acao(30, 0, "UVBHCON")))
        m = {"spin101": (set(), {"spin101"})}
        r = b.julgar(m, [tira_sonho, uvbhcon_sem_96])
        self.assertEqual(r[0][2], "")

    def test_uvbhcon_com_96ob_faz_descansa(self):
        """Bloco uvbhcon com AC 96OB: descansa deve ser True, CONTA se aplica."""
        uvbhcon_com_96 = ("uvbhcon", bloco(acao(96)))
        tira_sonho = ("cut41c", bloco(acao(147, 0, "SPIN101") + acao(30, 0, "UVBHCON")))
        m = {}
        r = b.julgar(m, [tira_sonho, uvbhcon_com_96])
        self.assertEqual(r[0][2], "CONTA")


class TestEstragoLinha68Volta(unittest.TestCase):
    """Prova que o [0] em linha 68 é necessário para detectar o plano de bolso devolvido."""

    def test_volta_so_passa_se_spin649_estiver_em_da(self):
        """Se baldur25 lança magia que dá spin649 (está em da), volta deve ser True."""
        tira = ("cut248a", bloco(acao(147, 3649)))
        volta_certo = ("baldur25", bloco(acao(181, 0, "K#IN649")))
        m = {"k#in649": ({"spin649"}, set())}
        r = b.julgar(m, [tira, volta_certo])
        devolvido = [x for x in r if "tira" in x[0] and x[2] == "DEVOLVIDO"]
        self.assertEqual(len(devolvido), 1)

    def test_volta_nao_passa_se_spin649_so_em_tira(self):
        """Se baldur25 lança magia que só tira spin649 (não está em da), volta deve ser False."""
        tira = ("cut248a", bloco(acao(147, 3649)))
        volta_errado = ("baldur25", bloco(acao(181, 0, "K#OUTRO")))
        m = {"k#in649": (set(), {"spin649"})}
        r = b.julgar(m, [tira, volta_errado])
        devolvido = [x for x in r if "tira" in x[0] and x[2] == "DEVOLVIDO"]
        self.assertEqual(len(devolvido), 0)


class TestEstragoLinha88Tirar(unittest.TestCase):
    """Prova que o 'and' em linha 88 é necessário para detectar quem tira poderes."""

    def test_dar_nao_reporta_como_tirador(self):
        """Acao 279 (DAR) com poder nao deve reportar como tirador (nao esta em TIRAR)."""
        acao_dar = ("outro", bloco(acao(279, 0, "SPIN101")))
        m = {"spin101": (set(), {"spin101"})}
        r = b.julgar(m, [acao_dar])
        self.assertEqual(len(r), 0)

    def test_tirar_reporta_como_tirador(self):
        """Acao 147 (TIRAR) com poder deve reportar como tirador."""
        acao_tirar = ("outro", bloco(acao(147, 0, "SPIN101")))
        m = {"spin101": (set(), {"spin101"})}
        r = b.julgar(m, [acao_tirar])
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0][0], "outro tira")
        self.assertEqual(r[0][1], {"spin101"})


if __name__ == "__main__":
    unittest.main()
