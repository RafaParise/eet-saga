"""Provas dos 4 estragos: cada test_ reprova um estrago.
Compara apenas o retorno da funcao, nunca o texto do codigo."""
import pathlib
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import conferir_bif  # noqa: E402


def chave(bifs):
    """Monta um chitin.key V1 com a lista [(nome com \\, tamanho registrado)]."""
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


class TestesEstragos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = pathlib.Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_linha15_menor_que_25_rejeita_chave_de_24_bytes(self):
        # Estrago: "len(d) < 25" rejeita uma chave valida de exatamente 24 bytes.
        pasta = jogo(self.raiz, "X", [], {})
        self.assertEqual(
            conferir_bif.conferir_jogo(pasta, pasta / "chitin.key"), (0, 0, 0)
        )

    def test_linha17_retorna_0_1_1_inventa_total(self):
        # Estrago: "return 0, 1, 1" inventa total=1 numa chave com assinatura invalida.
        pasta = jogo(self.raiz, "X", [], {})
        (pasta / "chitin.key").write_bytes(b"NAO E KEY" + b"\0" * 20)
        self.assertEqual(
            conferir_bif.conferir_jogo(pasta, pasta / "chitin.key"), (0, 0, 1)
        )

if __name__ == "__main__":
    unittest.main()
