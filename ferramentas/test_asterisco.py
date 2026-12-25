"""Testes do asterisco.py com fichas e mods inventados (nenhum arquivo do jogo)."""
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asterisco as a  # noqa: E402

TXT = ["", "Imoen", "Haldamir", "* Haldamir", "* Imoen", "Solaufein", "Lobo"]


def cre(quem, longo, curto=None, dlg=""):
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    struct.pack_into("<ii", d, 8, longo, longo if curto is None else curto)
    d[0x280:0x280 + len(quem)] = quem.encode()
    d[0x2CC:0x2CC + len(dlg)] = dlg.encode()
    return bytes(d)


def dlg(acao):
    b = acao.encode()
    d = bytearray(0x38)
    d[:8] = b"DLG V1.0"
    struct.pack_into("<II", d, 0x28, 0x30, 1)
    struct.pack_into("<II", d, 0x30, 0x38, len(b))
    return bytes(d) + b


class Falso:
    """o bastante do Leitor: {(nome, ext): bytes}"""
    def __init__(self, tabela="", **arqs):
        self.a = {tuple(k.rsplit("_", 1)): v for k, v in arqs.items()}
        self.a["pdialog", "2da"] = ("2DA V1.0\n0\n POST JOIN\n" + tabela).encode()

    def nomes(self, ext):
        return sorted(n for n, e in self.a if e == ext)

    def ler(self, n, ext):
        return self.a.get((n, ext), b"")

    def txt(self, i):
        return TXT[i] if 0 <= i < len(TXT) else ""


TAB = "IMOEN IMOENP IMOENJ\nB!HALDAMIR B!HALP B!HALJ\n"


class Conferir(unittest.TestCase):
    def ver(self, l, conhecidas=None):
        return a.conferir(l, {"imoen"}, conhecidas or {"imoen": {"imoen"}})

    def test_mod_sem_asterisco_e_falta(self):
        de_mod, faltas, sobras, duv = self.ver(Falso(TAB, imoen_cre=cre("imoen", 1), hal_cre=cre("B!HALDAMIR", 2)))
        self.assertEqual((set(de_mod), faltas, sobras, duv), ({"b!haldamir"}, [("hal", "b!haldamir", "Haldamir", "Haldamir")], [], []))

    def test_so_um_dos_dois_nomes_marcado_ainda_e_falta(self):
        self.assertEqual(len(self.ver(Falso(TAB, hal_cre=cre("b!haldamir", 3, 2)))[1]), 1)
        self.assertEqual(len(self.ver(Falso(TAB, hal_cre=cre("b!haldamir", 3)))[1]), 0)
        self.assertEqual(len(self.ver(Falso(TAB, hal_cre=cre("b!haldamir", 3, -1)))[1]), 0)

    def test_original_com_asterisco_e_sobra(self):
        self.assertEqual(self.ver(Falso(TAB, imoen_cre=cre("imoen", 4)))[2], [("imoen", "imoen", "* Imoen")])

    def test_ficha_original_com_o_roteiro_do_mod_fica_como_esta(self):
        l = Falso("SOLA SOLAP SOLAJ\n", sola7_cre=cre("sola", 5), udsola01_cre=cre("sola", 5))
        _, faltas, sobras, duv = self.ver(l, {"udsola01": {"udsola"}})
        self.assertEqual(([f[0] for f in faltas], sobras, len(duv)), (["sola7"], [], 1))

    def test_entra_por_joinparty_sem_tabela(self):
        l = Falso("", x_cre=cre("bicho", 6, dlg="xd"), xd_dlg=dlg("JoinParty()"), y_dlg=dlg('ActionOverride("outro",JoinParty())'))
        de_mod, faltas, _, duv = self.ver(l)
        self.assertEqual((set(de_mod), [f[0] for f in faltas]), ({"bicho", "outro"}, ["x"]))
        self.assertIn("outro", duv[0])  # sem ficha

    def test_familiar_de_mod_e_duvida_e_o_original_nao(self):
        l = Falso("", x_cre=cre("bicho", 6, dlg="xd"), xd_dlg=dlg("AddFamiliar()"))
        self.assertEqual(len(self.ver(l)[3]), 1)
        self.assertEqual(self.ver(l, {"fam": {"bicho"}})[3], [])


class Remendo(unittest.TestCase):
    def test_escreve_os_nomes_que_faltam_e_so_eles(self):
        t = a.remendo([("hal", "b!haldamir", "Haldamir", "* Haldamir")])
        self.assertIn("COPY_EXISTING ~hal.cre~", t)
        self.assertIn("SAY 0x8 ~* Haldamir~", t)
        self.assertNotIn("SAY 0xC", t)

    def test_til_no_nome_usa_outra_aspa(self):
        self.assertIn("~~~~~* A~B~~~~~", a.remendo([("x", "x", "A~B", "")]))


class Pacote(unittest.TestCase):
    def mod(self, tp2, tra="@1 = ~Brage~\n@2 = ~Where are we going?~", d="", ficha=cre("c#brage", 0)):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        p = Path(t.name)
        (p / "english").mkdir()
        (p / "m.tp2").write_text(tp2)
        (p / "english/setup.tra").write_text(tra)
        (p / "m.d").write_text(d)
        (p / "c#brage.cre").write_bytes(ficha)
        return a.do_pacote(p, lambda n: {6225: "Brage"}.get(n, ""))

    def test_nome_pelo_tra_e_varias_pessoas_na_mesma_tabela(self):
        g, _ = self.mod('LANGUAGE ~E~ ~english~ ~english/setup.tra~\nCOPY ~m/c#brage.cre~ ~override~\n SAY NAME1 @001\n'
                        'APPEND ~%file%.2da~\n~C#BRAGE A B C%extra%\nOUTRO A B C%extra%~')
        self.assertEqual((set(g), list(g["c#brage"]["nomes"])), ({"c#brage", "outro"}, ["Brage"]))

    def test_numero_do_jogo_e_fala_no_lugar_do_nome(self):
        tab = "APPEND ~pdialog.2da~ ~C#BRAGE A B~\nCOPY ~m/c#brage.cre~ ~override~\n SAY NAME1 "
        self.assertEqual(list(self.mod(tab + "#6225")[0]["c#brage"]["nomes"]), ["Brage"])
        self.assertEqual(list(self.mod(tab + "@2")[0]["c#brage"]["nomes"]), [])

    def test_comentario_e_mensagem_nao_sao_pessoa(self):
        self.assertEqual(self.mod("PRINT ~APPEND pdialog.2da for EET~\n// APPEND ~pdialog.2da~ ~X A B~\n")[0], {})

    def test_acoes_de_acompanhar(self):
        self.assertEqual(self.mod("", d="DO ~AddFamiliar()~")[1], {"AddFamiliar"})
        self.assertEqual(self.mod("", d='~Global("XNaoJoinParty","GLOBAL",1)~')[1], set())


if __name__ == "__main__":
    unittest.main()
