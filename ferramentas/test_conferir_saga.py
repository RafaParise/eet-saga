#!/usr/bin/env python3
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_saga as cs
import dificuldade_bg1 as df


def quieto(f, *a, **k):
    s = io.StringIO()
    with contextlib.redirect_stdout(s):
        r = f(*a, **k)
    return r, s.getvalue()


class ConferirSaga(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.base = Path(t.name)
        self.eet = self.base / "eet"
        (self.eet / "override").mkdir(parents=True)
        (self.eet / "chitin.key").write_text("")
        self.foto = self.base / "_fotos/eet-ANTES-eet-end-20261222-200000/override"
        self.foto.mkdir(parents=True)
        self.telbgt(1)

    def telbgt(self, passadas):
        (self.foto / "K#TELBGT.bcs").write_bytes(b"x" * 12175)
        (self.eet / cs.TELBGT).write_bytes(b"x" * 12175 + cs.ITEM * cs.UMA_PASSADA * passadas + b"o 1650 tambem escreve aqui" * 1500)

    def rodar(self, falta, *args, texto=lambda m, e: (True, "[PASS]")):
        with patch.object(cs, "componentes", return_value=falta):
            return quieto(cs.main, [str(self.base), *args], texto=texto)

    def test_completa_aprova(self):
        self.assertEqual(self.rodar({})[0], 0)

    def test_falta_reprova_e_no_parcial_avisa(self):
        self.assertEqual(self.rodar({"scs": [6500]})[0], 1)
        r, s = self.rodar({"scs": [6500]}, "--parcial")
        self.assertEqual(r, 0)
        self.assertIn("[AINDA NAO] scs", s)

    def test_eet_end_repetido_reprova(self):
        self.telbgt(2)
        r, s = self.rodar({})
        self.assertEqual(r, 1)
        self.assertIn("2 passada(s)", s)

    def test_texto_em_ingles_reprova(self):
        self.assertEqual(self.rodar({}, texto=lambda m, e: (m != "ub", "[FAIL]"))[0], 1)

    def test_aviso_so_do_ultimo_registro(self):
        (self.base / "weidu-mods-ub-20261222-100000.log").write_text("ERROR velho\n")
        (self.base / "weidu-mods-ub-20261222-110000.log").write_text("ok\nWARNING: novo\n")
        self.assertEqual(cs.avisos(self.base, "ub")[1], [(2, "WARNING: novo")])

    def test_passo_com_nome_que_comeca_igual(self):
        (self.base / "weidu-mods-univo-eet-20261222-110000.log").write_text("ERROR\n")
        self.assertEqual(cs.avisos(self.base, "univo"), (None, []))

    def test_pasta_errada(self):
        self.assertEqual(quieto(cs.main, [str(self.base / "nada")])[0], 2)

    def test_textos_so_de_passos_que_existem(self):
        self.assertLessEqual(set(cs.TEXTOS), set(cs.im.NOMES))


class Dificuldade(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.arq = Path(t.name) / "Baldur.lua"
        self.orig = "SetPrivateProfileString('Language','Text','pt_BR')\nSetPrivateProfileString('Game Options','Maximum HP','0')"
        self.arq.write_text(self.orig)

    def rodar(self, *args, aberto=False):
        return quieto(df.main, [str(self.arq), *args], aberto=lambda _a: aberto)[0]

    def test_ciclo(self):
        self.assertEqual(self.rodar(), 1)
        self.assertEqual(self.arq.read_text(), self.orig)
        self.assertEqual(self.rodar("--aplicar"), 0)
        t = self.arq.read_text()
        self.assertIn("'Maximum HP','1'", t)
        self.assertNotIn("'Maximum HP','0'", t)
        self.assertIn("'Difficulty Level','5'", t)
        self.assertIn("pt_BR", t)
        self.assertEqual(self.rodar("--aplicar"), 0)
        self.assertEqual(self.arq.read_text(), t)
        self.assertEqual(self.rodar("--desfazer"), 0)
        self.assertEqual(self.arq.read_text(), self.orig)

    def test_jogo_aberto_recusa(self):
        self.assertEqual(self.rodar("--aplicar", aberto=True), 2)
        self.assertEqual(self.arq.read_text(), self.orig)


if __name__ == "__main__":
    unittest.main()
