from funcao import tabela_do_estouro


class MockLer:
    def __init__(self, dados):
        self.dados = dados

    def ler(self, n, tipo):
        return self.dados.get((n, tipo), b"")


class MockG:
    def __init__(self, ler_dados):
        self.l = MockLer(ler_dados)


# Caso comum: uma ficha com valor errado (byte no lugar bate com 'esta')
g = MockG({("1", "cre"): b"x" * 800 + (5).to_bytes(1, "little", signed=True) + b"y" * 100})
dados = [{"fichas": ["1"], "lugar": 800, "esta": 5, "campo": "HP", "original": 10, "certo": 5, "fonte": "teste"}]
assert tabela_do_estouro(g, dados) == ["| 1 | HP | 5 | 10 | 5 | teste |"]

# Limite: tamanho exato 0x2D4 (724) -> nao entra (precisa ser > 724)
g = MockG({("2", "cre"): b"x" * 724})
dados = [{"fichas": ["2"], "lugar": 0, "esta": 0, "campo": "MP", "original": 0, "certo": 0, "fonte": "teste"}]
assert tabela_do_estouro(g, dados) == []

# Limite: tamanho 725 (um a mais que 0x2D4) e byte bate
g = MockG({("3", "cre"): b"x" * 725 + (7).to_bytes(1, "little", signed=True)})
dados = [{"fichas": ["3"], "lugar": 725, "esta": 7, "campo": "SP", "original": 3, "certo": 7, "fonte": "teste"}]
assert tabela_do_estouro(g, dados) == ["| 3 | SP | 7 | 3 | 7 | teste |"]

# Limite: tamanho 723 (um a menos que 0x2D4) -> nao entra
g = MockG({("4", "cre"): b"x" * 723 + (9).to_bytes(1, "little", signed=True)})
dados = [{"fichas": ["4"], "lugar": 723, "esta": 9, "campo": "ATK", "original": 1, "certo": 9, "fonte": "teste"}]
assert tabela_do_estouro(g, dados) == []

# Byte nao bate com 'esta' -> ficha nao entra em erradas
g = MockG({("5", "cre"): b"x" * 800 + (3).to_bytes(1, "little", signed=True)})
dados = [{"fichas": ["5"], "lugar": 800, "esta": 4, "campo": "DEF", "original": 2, "certo": 4, "fonte": "teste"}]
assert tabela_do_estouro(g, dados) == []

# Lista de fichas vazia -> out vazio
g = MockG({})
dados = [{"fichas": [], "lugar": 0, "esta": 0, "campo": "X", "original": 0, "certo": 0, "fonte": "teste"}]
assert tabela_do_estouro(g, dados) == []

# Dados vazio (lista de dicionarios vazia) -> out vazio
g = MockG({})
dados = []
assert tabela_do_estouro(g, dados) == []

# Multiplas fichas: so a que bate entra
g = MockG({
    ("10", "cre"): b"x" * 800 + (1).to_bytes(1, "little", signed=True),
    ("11", "cre"): b"x" * 800 + (2).to_bytes(1, "little", signed=True),
})
dados = [{"fichas": ["10", "11"], "lugar": 800, "esta": 1, "campo": "MULTI", "original": 0, "certo": 1, "fonte": "teste"}]
assert tabela_do_estouro(g, dados) == ["| 10 | MULTI | 1 | 0 | 1 | teste |"]

# Byte negativo (signed) bate
g = MockG({("20", "cre"): b"x" * 800 + (-5).to_bytes(1, "little", signed=True)})
dados = [{"fichas": ["20"], "lugar": 800, "esta": -5, "campo": "NEG", "original": 0, "certo": -5, "fonte": "teste"}]
assert tabela_do_estouro(g, dados) == ["| 20 | NEG | -5 | 0 | -5 | teste |"]

# Lugar alem do tamanho dos dados -> struct.unpack_from nao lanca, devolve lixo; mas len(d) > 724 passa
# Aqui o lugar 900 existe (dados tem 1000 bytes), byte 0 != esta 1 -> nao entra
g = MockG({("30", "cre"): b"x" * 1000})
dados = [{"fichas": ["30"], "lugar": 900, "esta": 1, "campo": "FORA", "original": 0, "certo": 1, "fonte": "teste"}]
assert tabela_do_estouro(g, dados) == []

# Duas entradas em dados: so a primeira tem erradas
g = MockG({
    ("40", "cre"): b"x" * 800 + (8).to_bytes(1, "little", signed=True),
    ("41", "cre"): b"x" * 800 + (9).to_bytes(1, "little", signed=True),
})
dados = [
    {"fichas": ["40"], "lugar": 800, "esta": 8, "campo": "A", "original": 0, "certo": 8, "fonte": "t1"},
    {"fichas": ["41"], "lugar": 800, "esta": 7, "campo": "B", "original": 0, "certo": 7, "fonte": "t2"},
]
assert tabela_do_estouro(g, dados) == ["| 40 | A | 8 | 0 | 8 | t1 |"]

print("CERTO")
