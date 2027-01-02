"""Testes para estragos da função comparar - para teste_mutante.py"""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desenho_da_magia as d


def criar_spl(titulo, projetil=95, efeitos=None):
    """Cria um arquivo .spl válido para a função comparar"""
    if efeitos is None:
        efeitos = []
    titulo_bytes = titulo.encode("latin-1")
    num_cabecas = 1
    offset_cabecas = 0x72
    tamanho_total = offset_cabecas + 40 * num_cabecas + 48 * len(efeitos)
    b = bytearray(tamanho_total)
    struct.pack_into("<IHI", b, 0x64, offset_cabecas, num_cabecas, tamanho_total)
    offset_titulo = offset_cabecas + 40 * num_cabecas + 48 * len(efeitos)
    struct.pack_into("<i", b, 8, offset_titulo)
    b[offset_titulo:offset_titulo + len(titulo_bytes)] = titulo_bytes
    struct.pack_into("<HH", b, offset_cabecas + 0x1E, len(efeitos), 0)
    struct.pack_into("<H", b, offset_cabecas + 0x26, projetil)
    for k, op in enumerate(efeitos):
        offset_efeito = offset_cabecas + 40 * num_cabecas + 48 * k
        struct.pack_into("<H", b, offset_efeito, op)
    return bytes(b)


class MockLeitor:
    """Mock para Leitor que controla os dados de entrada"""
    def __init__(self, nomes_spl, titulos, dados_proj):
        self.nomes_spl = nomes_spl
        self.titulos = titulos
        self.dados_proj = dados_proj
    
    def nomes(self, ext):
        if ext == "spl":
            return self.nomes_spl
        return []
    
    def ler(self, nome, ext):
        if ext == "spl" and nome in self.dados_proj:
            projetil, efeitos = self.dados_proj[nome]
            titulo = self.titulos.get(nome, "Magia")
            return criar_spl(titulo, projetil, efeitos)
        if ext == "ids" and nome == "projectl":
            return b"95 fogo\n"
        if ext == "vvc" or ext == "bam":
            return b""
        return b""
    
    def txt(self, i):
        if i > 0 and self.titulos:
            return next(iter(self.titulos.values()))
        return ""


class TestEstragoLinha55(unittest.TestCase):
    """Testa o estragado na linha 55: != em vez de =="""
    
    def test_emparelhamento_mesmo_nome_mesmo_titulo(self):
        """Quando magia tem mesmo nome em a e i e mesmo titulo, par deve ser o nome"""
        # Linha 55 original: par = n if n in la.values() and titulo(i, n).lower() == t.lower() else la.get(t.lower())
        # Linha 55 estragada: par = n if n in la.values() and titulo(i, n).lower() != t.lower() else la.get(t.lower())
        
        # Entrada: mesma magia 'spwi101' em a e i, mesmo titulo 'Fogo'
        # Com original: par = 'spwi101' (n in la.values() e titulos iguais)
        # Com estragado: par = None (titulos iguais -> != False -> la.get('fogo') = None)
        
        titulos_a = {"spwi101": "Fogo"}
        titulos_i = {"spwi101": "Fogo"}
        dados_a = {"spwi101": (95, [215])}
        dados_i = {"spwi101": (95, [215])}
        
        leitor_a = MockLeitor(["spwi101"], titulos_a, dados_a)
        leitor_i = MockLeitor(["spwi101"], titulos_i, dados_i)
        
        resultado = d.comparar(leitor_a, leitor_i)
        
        # Com código original: par deve ser 'spwi101'
        # Com código estragado: par seria None
        self.assertEqual(len(resultado), 1, "Deve ter uma magia")
        t, n, par, situacao, aqui, ali, falta = resultado[0]
        self.assertEqual(par, "spwi101", "Par deve ser spwi101 com código original")


class TestEstragoLinha61_ali2(unittest.TestCase):
    """Testa o estragado na linha 61: ali[2] em vez de ali[1]"""
    
    def test_falta_nao_da_indexerror(self):
        """ali[1] existe, ali[2] causa IndexError"""
        # Linha 61 original: falta = [] if not ali else [x for x in sorted(ali[1]) if ...]
        # Linha 61 estragada: falta = [] if not ali else [x for x in sorted(ali[2]) if ...]
        
        # ali = (projetil, frozenset(desenhos)) - tem apenas 2 elementos
        # ali[1] = frozenset(desenhos) - existe
        # ali[2] = IndexError - não existe
        
        titulos_a = {"spwi101": "Magia Um"}
        titulos_i = {"sppr201": "Magia Um"}
        dados_a = {"spwi101": (95, [215])}
        dados_i = {"sppr201": (95, [215, 141])}
        
        leitor_a = MockLeitor(["spwi101"], titulos_a, dados_a)
        leitor_i = MockLeitor(["sppr201"], titulos_i, dados_i)
        
        resultado = d.comparar(leitor_a, leitor_i)
        
        # Com código original: falta deve ser uma lista (não lança exceção)
        # Com código estragado: IndexError ao acessar ali[2]
        self.assertEqual(len(resultado), 1, "Deve ter uma magia")
        t, n, par, situacao, aqui, ali, falta = resultado[0]
        self.assertIsInstance(falta, list, "falta deve ser uma lista sem exceção")


class TestEstragoLinha61_or(unittest.TestCase):
    """Testa o estragado na linha 61: or em vez de and"""
    


class TestEstragoLinha62(unittest.TestCase):
    """Testa o estragado na linha 62: != em vez de =="""
    
    def test_situacao_igual_quando_mesmos_desenhos(self):
        """Quando aqui == ali, situação deve ser 'igual'"""
        # Linha 62 original: "igual" if aqui == ali else "diferente"
        # Linha 62 estragada: "igual" if aqui != ali else "diferente"
        
        # Entrada: magias idênticas, aqui == ali
        # Com original: situacao = "igual"
        # Com estragado: situacao = "diferente"
        
        titulos_a = {"spwi101": "Fogo"}
        titulos_i = {"sppr201": "Fogo"}
        dados_a = {"spwi101": (95, [215])}
        dados_i = {"sppr201": (95, [215])}
        
        leitor_a = MockLeitor(["spwi101"], titulos_a, dados_a)
        leitor_i = MockLeitor(["sppr201"], titulos_i, dados_i)
        
        resultado = d.comparar(leitor_a, leitor_i)
        
        # Com código original: situacao deve ser "igual"
        # Com código estragado: situacao seria "diferente"
        self.assertEqual(len(resultado), 1, "Deve ter uma magia")
        t, n, par, situacao, aqui, ali, falta = resultado[0]
        self.assertEqual(situacao, "igual", "Situação deve ser 'igual' com código original")


if __name__ == "__main__":
    unittest.main()
