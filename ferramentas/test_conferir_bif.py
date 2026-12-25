"""Testes do conferir_bif.py com um chitin.key FALSO montado aqui (nenhum arquivo do jogo, que é comprado).
Rodar: python3 -m unittest -q   (dentro de ferramentas/)"""
import io
import pathlib
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import conferir_bif  # noqa: E402


def chave(bifs):
    """Monta um chitin.key V1 com a lista [(nome com \\, tamanho registrado)]: cabeçalho de 24 bytes, entradas de 12, nomes."""
    obif = 24
    onomes = obif + 12 * len(bifs)
    entradas, nomes = b"", b""
    for nome, tam in bifs:
        bruto = nome.encode("latin-1") + b"\0"
        entradas += struct.pack("<IIHH", tam, onomes + len(nomes), len(bruto), 0)
        nomes += bruto
    return b"KEY V1  " + struct.pack("<IIII", len(bifs), 0, obif, 0) + entradas + nomes


def jogo(raiz, nome, bifs, arquivos):
    pasta = raiz / nome
    (pasta / "data").mkdir(parents=True)
    (pasta / "chitin.key").write_bytes(chave(bifs))
    for rel, conteudo in arquivos.items():
        (pasta / rel).parent.mkdir(parents=True, exist_ok=True)
        (pasta / rel).write_bytes(conteudo)
    return pasta


class TesteConferir(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = pathlib.Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def rodar(self):
        saida = io.StringIO()
        with redirect_stdout(saida):
            r = conferir_bif.conferir(self.raiz)
        return r, saida.getvalue()

    def test_tudo_certo(self):
        jogo(self.raiz, "BG", [("data\\a.bif", 8), ("\\data\\B.BIF", 6)],
             {"data/a.bif": b"BIFFV1  ", "data/b.bif": b"BIFC12"})      # maiúscula e \ inicial não importam
        r, saida = self.rodar()
        self.assertEqual(r, {"BG": (2, 2, 0)})
        self.assertIn("BG: 2 de 2 .bif ok, 0 com problema", saida)

    def test_falta_tamanho_e_cabecalho(self):
        jogo(self.raiz, "BG2", [("data\\falta.bif", 4), ("data\\curto.bif", 9), ("data\\lixo.bif", 4), ("data\\ok.bif", 4)],
             {"data/curto.bif": b"BIFF", "data/lixo.bif": b"\0\0\0\0", "data/ok.bif": b"BIFF"})
        r, saida = self.rodar()
        self.assertEqual(r, {"BG2": (1, 4, 3)})
        self.assertIn("FALTA", saida)
        self.assertIn("RUIM", saida)

    def test_chave_com_assinatura_errada_vira_problema_e_nao_derruba(self):
        jogo(self.raiz, "Torto", [], {})
        (self.raiz / "Torto" / "chitin.key").write_bytes(b"NAO E KEY" + b"\0" * 20)
        jogo(self.raiz, "IWD", [("data\\x.bif", 4)], {"data/x.bif": b"BIFF"})
        r, saida = self.rodar()
        self.assertEqual(r["IWD"], (1, 1, 0))                 # o outro jogo ainda é conferido
        self.assertEqual(r["Torto"][2], 1)
        self.assertIn("Torto", saida)

    def test_principal_sai_1_com_problema_e_0_sem(self):
        jogo(self.raiz, "BG", [("data\\a.bif", 4)], {"data/a.bif": b"BIFF"})
        with redirect_stdout(io.StringIO()):
            self.assertEqual(conferir_bif.principal([str(self.raiz)]), 0)
        (self.raiz / "BG" / "data" / "a.bif").write_bytes(b"BIF")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(conferir_bif.principal([str(self.raiz)]), 1)

    def test_importar_nao_roda_nada(self):
        self.assertTrue(callable(conferir_bif.conferir))   # o módulo carregou sem sys.argv (antes rodava no import)


if __name__ == "__main__":
    unittest.main()
