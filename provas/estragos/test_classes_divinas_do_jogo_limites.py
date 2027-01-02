import struct
import tempfile
import unittest
from pathlib import Path

from classes_divinas import do_jogo


def _criar_chitin_key():
    """Cria um chitin.key mínimo válido (KEY V1, 0 bifs, 0 recursos)."""
    return b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24)


def _criar_spl(tipo, nivel, nome_strref, proibicoes):
    """Cria um arquivo .spl mínimo válido."""
    # Monta o header byte a byte nas posições exatas do .spl
    header = bytearray(0x100)
    header[0:4] = b"SPL "
    # Offset 0x1C: tipo (WORD)
    header[0x1C:0x1E] = struct.pack("<H", tipo)
    # Offset 0x1E: flags (DWORD) - bits 30 e 31 = proibido clérigo/druida
    header[0x1E:0x22] = struct.pack("<I", proibicoes)
    # Offset 0x34: nível (DWORD)
    header[0x34:0x38] = struct.pack("<I", nivel)
    # Offset 8: nome (strref) - 4 bytes (conferir_magias lê no offset 8)
    header[8:12] = struct.pack("<i", nome_strref)
    return bytes(header)


def _criar_tlk(strings):
    """Cria um dialog.tlk mínimo com as strings dadas."""
    # Header TLK V1
    header = b"TLK V1  "
    total = len(strings)
    inicio = 18 + 26 * total
    header += struct.pack("<HII", 0, total, inicio)  # lingua, total, inicio
    # Entradas (26 bytes cada)
    desloc = 0
    entradas = b""
    for s in strings:
        b = s.encode("utf-8")
        tam = len(b)
        entradas += struct.pack("<H8sIIII", 0, b"\0" * 8, 0, 0, desloc, tam)
        desloc += tam
    # Strings
    corpo = b"".join(s.encode("utf-8") for s in strings)
    return header + entradas + corpo


def _criar_jogo_minimo(tmpdir, spls, tlk_strings):
    """Cria estrutura de jogo mínima em tmpdir."""
    jogo = Path(tmpdir)
    (jogo / "override").mkdir()
    (jogo / "lang" / "en_US").mkdir(parents=True)
    (jogo / "lang" / "pt_BR").mkdir(parents=True)
    # Cria chitin.key
    (jogo / "chitin.key").write_bytes(_criar_chitin_key())
    # TLK inglês (usado por do_jogo)
    (jogo / "lang" / "en_US" / "dialog.tlk").write_bytes(_criar_tlk(tlk_strings))
    # TLK pt_BR (usado por Leitor)
    (jogo / "lang" / "pt_BR" / "dialog.tlk").write_bytes(_criar_tlk(tlk_strings))
    # Arquivos .spl
    for nome, dados in spls.items():
        (jogo / "override" / nome).write_bytes(dados)
    return jogo


class TestDoJogo(unittest.TestCase):
    def test_estrago_linha_26_indice_sacerdote(self):
        """Estrago linha 26: [0][2] -> [0][3] pega chave errada do dict de levantar.
        Com magia de sacerdote, a certa acha (chave 2), a estragada não acha (chave 3 inexistente)."""
        # SPL: sacerdote, nível 1, strref 0, sem proibições
        spl = _criar_spl(tipo=2, nivel=1, nome_strref=0, proibicoes=0)
        tlk = ["Cura Ferimentos"]  # índice 0
        with tempfile.TemporaryDirectory() as d:
            jogo = _criar_jogo_minimo(d, {"sppr101.spl": spl}, tlk)
            resultado = do_jogo(jogo)
            # Deve achar a magia
            self.assertIn("curaferimentos", resultado)
            self.assertEqual(len(resultado["curaferimentos"]), 1)
            self.assertEqual(resultado["curaferimentos"][0][1], 1)  # nível 1

    def test_estrago_linha_28_indice_zero_tlk(self):
        """Estrago linha 28: 0 <= i -> 1 <= i exclui strref 0.
        Com magia no strref 0, a certa inclui, a estragada pula."""
        spl = _criar_spl(tipo=2, nivel=1, nome_strref=0, proibicoes=0)
        tlk = ["Cura Ferimentos"]  # índice 0
        with tempfile.TemporaryDirectory() as d:
            jogo = _criar_jogo_minimo(d, {"sppr101.spl": spl}, tlk)
            resultado = do_jogo(jogo)
            # Deve achar a magia no índice 0
            self.assertIn("curaferimentos", resultado)
            self.assertEqual(resultado["curaferimentos"][0][3], "Cura Ferimentos")

    def test_estrago_linha_29_shift_proibicoes(self):
        """Estrago linha 29: >> 30 -> >> 31 perde o bit do clérigo (bit 30).
        Magia proibida só ao clérigo (bit 30=1, bit 31=0): certa detecta, estragada não."""
        # proibicoes: bit 30 = 1 (proibido clérigo), bit 31 = 0 (druida ok)
        proib_clerigo = 1 << 30
        spl = _criar_spl(tipo=2, nivel=1, nome_strref=0, proibicoes=proib_clerigo)
        tlk = ["Magia So Druida"]
        with tempfile.TemporaryDirectory() as d:
            jogo = _criar_jogo_minimo(d, {"sppr101.spl": spl}, tlk)
            resultado = do_jogo(jogo)
            # Deve detectar proibição ao clérigo (bit 30 setado -> valor 1 após >> 30)
            self.assertIn("magiasodruida", resultado)
            # proibicoes = m[n][3] >> 30 -> bit 30 vira bit 0 = 1, bit 31 vira bit 1 = 0
            # tupla: (arquivo, circulo, proibicoes, nome)
            self.assertEqual(resultado["magiasodruida"][0][2], 1)  # proibido clérigo

    def test_estrago_linha_27_unpack_indice(self):
        """Estrago linha 27: [0] -> [1] no unpack_from dá IndexError (tupla tem 1 elemento).
        A certa lê o strref, a estragada falha."""
        spl = _criar_spl(tipo=2, nivel=1, nome_strref=5, proibicoes=0)
        tlk = ["A", "B", "C", "D", "E", "Nome Correto"]  # índice 5
        with tempfile.TemporaryDirectory() as d:
            jogo = _criar_jogo_minimo(d, {"sppr101.spl": spl}, tlk)
            resultado = do_jogo(jogo)
            self.assertIn("nomecorreto", resultado)
            self.assertEqual(resultado["nomecorreto"][0][3], "Nome Correto")


if __name__ == "__main__":
    unittest.main()
