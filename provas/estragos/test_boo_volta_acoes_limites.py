import unittest
import struct
import boo_volta

def criar_dlg(acoes):
    # Estrutura:
    # 0x28: offset (4 bytes), n (4 bytes)
    # Tabela de acoes: n * 8 bytes (offset_acao, tamanho_acao)
    # Dados das acoes
    
    n = len(acoes)
    o = 0x30
    
    # Prepara os dados das acoes
    dados_acoes = b""
    tabela_acoes = b""
    
    offset_atual = o + n * 8
    
    for acao in acoes:
        acao_bytes = acao.encode("latin1")
        t = len(acao_bytes)
        tabela_acoes += struct.pack("<II", offset_atual, t)
        dados_acoes += acao_bytes
        offset_atual += t
        
    # Monta o arquivo
    b = bytearray(o + n * 8 + len(dados_acoes))
    struct.pack_into("<II", b, 0x28, o, n)
    b[o:o + n * 8] = tabela_acoes
    b[o + n * 8:] = dados_acoes
    
    return bytes(b)

class TestAcoes(unittest.TestCase):
    def test_acoes_correto(self):
        acoes = ["acao1", "acao2"]
        b = criar_dlg(acoes)
        self.assertEqual(boo_volta.acoes(b), acoes)

    def test_mutacao_b_a_a_menos_t(self):
        # Esta mutacao deve falhar ao ler o conteudo da acao
        acoes = ["acao1"]
        b = criar_dlg(acoes)
        self.assertEqual(boo_volta.acoes(b), acoes)

if __name__ == "__main__":
    unittest.main()
