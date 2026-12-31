from funcao import tabela_xp

# Caso comum: linhas válidas com e sem prefixo P_
assert tabela_xp("h1\nh2\nh3\nA 1 P_600\nB 2 300\nC 3 P_1200") == {"a": 100.0, "b": 300.0, "c": 200.0}

# Texto vazio
assert tabela_xp("") == {}

# Apenas 3 linhas (índice 3: vazio)
assert tabela_xp("l1\nl2\nl3") == {}

# Linha com exatamente 2 colunas (len(c) > 2 falha)
assert tabela_xp("l1\nl2\nl3\nA 1") == {}

# Linha com 3 colunas mas 3ª não casa com regex
assert tabela_xp("l1\nl2\nl3\nA 1 X") == {}

# Limite: 3ª coluna casa com P_ (divide por 6)
assert tabela_xp("l1\nl2\nl3\nA 1 P_6") == {"a": 1.0}

# Limite: 3ª coluna casa sem P_ (não divide)
assert tabela_xp("l1\nl2\nl3\nA 1 6") == {"a": 6.0}

# Case insensitive no P_
assert tabela_xp("l1\nl2\nl3\nA 1 p_600") == {"a": 100.0}

# Múltiplas linhas válidas
assert tabela_xp("l1\nl2\nl3\nA 1 P_600\nB 2 300\nC 3 P_1200\nD 4 900") == {"a": 100.0, "b": 300.0, "c": 200.0, "d": 900.0}

# Chave em minúsculo (c[0].lower())
assert tabela_xp("l1\nl2\nl3\nNOME 1 100") == {"nome": 100.0}

# Valor zero válido
assert tabela_xp("l1\nl2\nl3\nA 1 0") == {"a": 0.0}

# P_ com zero
assert tabela_xp("l1\nl2\nl3\nA 1 P_0") == {"a": 0.0}

print("CERTO")
