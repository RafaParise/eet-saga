import struct
import sys
import tempfile
import unittest
from pathlib import Path

# Importa o modulo a ser testado
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vozes_jogador as V

def tlk(falas):
    ent, txt = b"", b""
    for som, t in falas:
        t_bytes = t.encode("utf-8")
        # TLK V1 entry: flags(H), sound(8s), volume(I), pitch(I), offset(I), length(I)
        ent += struct.pack("<H8sIIII", 3, som.encode("latin1").ljust(8, b"\0"), 0, 0, len(txt), len(t_bytes))
        txt += t_bytes
    # Header: "TLK V1  ", flags(H), count(I), offset(I)
    return b"TLK V1  \0\0" + struct.pack("<II", len(falas), 18 + len(ent)) + ent + txt

def criar_iwd_minimo(raiz):
    # Charsnd com 1 voz: MALE1. Linha 1: ref 0.
    charsnd = b"2DA V1.0\r\n-1\r\n MALE1\r\n1 0\r\n"
    lua = b"filenames_stringrefs['MALE1'] = {1, 2}\n"
    dados = [(b"CHARSND", 0x3F4, charsnd), (b"BGEE", 0x409, lua)]
    
    # Monta BIF e KEY
    pos_corpo = 20 + 16 * len(dados)
    tab, corpo = b"", b""
    for i, (n, t, d) in enumerate(dados):
        tab += struct.pack("<IIIHH", i, pos_corpo + len(corpo), len(d), t, 0)
        corpo += d
    (raiz / "data").mkdir(parents=True)
    (raiz / "data/default.bif").write_bytes(b"BIFFV1  " + struct.pack("<III", len(dados), 0, 20) + tab + corpo)
    
    nome_bif = b"data\\default.bif\0"
    num_bifs, num_res = 1, len(dados)
    off_bifs, off_res = 24, 24 + 12 * 1
    off_names = off_res + 14 * num_res
    
    k = b"KEY V1  " + struct.pack("<IIII", num_bifs, num_res, off_bifs, off_res)
    # BIF entry
    k += struct.pack("<IIHH", 0, off_names, len(nome_bif), 0)
    # RES entries
    for i, (n, t, _) in enumerate(dados):
        k += struct.pack("<8sHI", n.ljust(8, b"\0"), t, i) # loc = i (bif 0, index i)
    (raiz / "chitin.key").write_bytes(k + nome_bif)
    
    # TLKs
    # Ref 0: som MALE1A, texto "Original"
    # Ref 1: som "", texto "Voz 1"
    for lingua in ("en_US", "pt_BR"):
        (raiz / "lang" / lingua).mkdir(parents=True)
        (raiz / "lang" / lingua / "dialog.tlk").write_bytes(tlk([("MALE1A", "Original"), ("", "Voz 1")]))
    
    # Sons
    s = raiz / "lang/en_US/sounds"
    s.mkdir(parents=True)
    (s / "male1a.wav").write_bytes(b"wav")
    return raiz

class TestNovo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        self.iwd = criar_iwd_minimo(self.raiz / "iwd")
        self.plano = V.planejar(self.iwd)
        
        # Setup do jogo base
        self.jogo = self.raiz / "jogo"
        (self.jogo / "lang/en_US/sounds").mkdir(parents=True)
        (self.jogo / "lang/pt_BR").mkdir(parents=True)
        (self.jogo / "override").mkdir(parents=True)
        
        # Copia som
        (self.jogo / "lang/en_US/sounds/iwmale1a.wav").write_bytes(b"wav")
        # 2DA
        (self.jogo / "override/charsnd.2da").write_text("2DA V1.0\n-1\n IWMALE1\n1 0\n", "latin1")
        # LUA
        (self.jogo / "override/bgee.lua").write_text("filenames_stringrefs['IWMALE1'] = {1, 2}\n")
        # TLK (Ref 0: som IWMALE1A, texto Original; Ref 1: IWD: Voz 1)
        self.tlk_jogo = [("IWMALE1A", "Original"), ("", "IWD: Voz 1")]

    def test_bug_188_or(self):
        # Estrago: and -> or. 
        # Se quer is not None (planejado) mas som comeca com I2V, o bug da continue (ignora erro).
        self.tlk_jogo[0] = ("I2V_ERR", "Texto Errado")
        (self.jogo / "lang/pt_BR/dialog.tlk").write_bytes(tlk(self.tlk_jogo))
        
        erros = V.conferir(self.plano, self.iwd, self.jogo)
        self.assertNotEqual(erros, [], "Deveria detectar erro no som/texto mesmo se comecar com I2V")

    def test_bug_188_ref_1(self):
        # Estrago: ref >= 0 -> ref >= 1.
        # Se quer is None e ref == 0 e som I2V, o original da continue (ignora). O bug nao (ref >= 1 e falso).
        # Preciso de um ref que NAO seja I2V para testar o bug.
        (self.jogo / "override/charsnd.2da").write_text("2DA V1.0\n-1\n IWMALE1\n1 0\n", "latin1")
        self.tlk_jogo[0] = ("SOM_ERRADO", "Ignorar")  # Nao e I2V, entao deve dar erro
        (self.jogo / "lang/pt_BR/dialog.tlk").write_bytes(tlk(self.tlk_jogo))
        
        erros = V.conferir(self.plano, self.iwd, self.jogo)
        self.assertNotEqual(erros, [], f"Deveria detectar erro quando ref 0 nao e I2V. Erros: {erros}")

    def test_bug_193_logic(self):
        # Estrago: == -> !=.
        # Caso: la == original (Ingles), aqui tem traducao.
        self.tlk_jogo[0] = ("iwmale1a", "Traduzido")
        (self.jogo / "lang/pt_BR/dialog.tlk").write_bytes(tlk(self.tlk_jogo))
        
        erros = V.conferir(self.plano, self.iwd, self.jogo)
        self.assertEqual(erros, [], f"Deveria aceitar traducao se IWD original era ingles. Erros: {erros}")

    def tearDown(self):
        self.tmp.cleanup()

if __name__ == "__main__":
    unittest.main()
