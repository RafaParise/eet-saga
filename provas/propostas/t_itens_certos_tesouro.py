from funcao import tesouro

class MockL:
    def __init__(self, nomes_list, ler_bytes):
        self._nomes = nomes_list
        self._ler = ler_bytes
    def nomes(self, _):
        return self._nomes
    def ler(self, _, __):
        return self._ler

# Caso comum: rndtres presente, linhas válidas com referências
# A->B C, B->D, C->E, D,E itens (não em linhas)
l1 = MockL(["RNDTRES", "OUTRO"], b"2DA V1.0\n\n\nA\tB C\nB\tD\nC\tE\n")
assert tesouro(l1) == {"A": {"D", "E"}, "B": {"D"}, "C": {"E"}}

# rndtres ausente em nomes -> {}
l2 = MockL(["OUTRO", "MAIS"], b"")
assert tesouro(l2) == {}

# rndtres presente mas ler vazio (apenas cabeçalho) -> {}
l3 = MockL(["RNDTRES"], b"2DA V1.0\n\n\n")
assert tesouro(l3) == {}

# Linha vazia no meio é ignorada (if x no dict comprehension)
l4 = MockL(["RNDTRES"], b"2DA V1.0\n\n\nA\tB\n\nB\tC\n")
assert tesouro(l4) == {"A": {"C"}, "B": {"C"}}

# Referência circular: A->B, B->A não entra em loop (vistas)
l5 = MockL(["RNDTRES"], b"2DA V1.0\n\n\nA\tB\nB\tA\n")
assert tesouro(l5) == {"A": set(), "B": set()}

# Item que não está em linhas (folha) -> conjunto unitário
# A->B, B não em linhas
l6 = MockL(["RNDTRES"], b"2DA V1.0\n\n\nA\tB\n")
assert tesouro(l6) == {"A": {"B"}}

# Valor exato do limite: primeira linha de dados (índice 3 após splitlines)
l7 = MockL(["RNDTRES"], b"2DA V1.0\n\n\nA\tB\n")
assert tesouro(l7) == {"A": {"B"}}

# Um a menos: só cabeçalho, sem linha de dados -> {}
l8 = MockL(["RNDTRES"], b"2DA V1.0\n\n\n")
assert tesouro(l8) == {}

# Um a mais: duas linhas de dados
l9 = MockL(["RNDTRES"], b"2DA V1.0\n\n\nA\tB\nC\tD\n")
assert tesouro(l9) == {"A": {"B"}, "C": {"D"}}

# Split por * pega só a primeira parte
l10 = MockL(["RNDTRES"], b"2DA V1.0\n\n\nA\tB*extra\n")
assert tesouro(l10) == {"A": {"B"}}

# Referência vazia é filtrada por - {""}
l11 = MockL(["RNDTRES"], b"2DA V1.0\n\n\nA\t\n")
assert tesouro(l11) == {"A": set()}

# Auto-referência: A->A (vistas impede loop)
l12 = MockL(["RNDTRES"], b"2DA V1.0\n\n\nA\tA\n")
assert tesouro(l12) == {"A": set()}

# Tabela que referencia item e tabela vazia
l13 = MockL(["RNDTRES"], b"2DA V1.0\n\n\nA\tB C\nB\t\n")
assert tesouro(l13) == {"A": {"C"}, "B": set()}

# Múltiplas tabelas referenciam mesmo item
l14 = MockL(["RNDTRES"], b"2DA V1.0\n\n\nA\tX\nB\tX\n")
assert tesouro(l14) == {"A": {"X"}, "B": {"X"}}

# Cadeia longa: A->B->C->D (D item)
l15 = MockL(["RNDTRES"], b"2DA V1.0\n\n\nA\tB\nB\tC\nC\tD\n")
assert tesouro(l15) == {"A": {"D"}, "B": {"D"}, "C": {"D"}}

print("CERTO")
