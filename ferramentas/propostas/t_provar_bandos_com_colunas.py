from funcao import com_colunas

# Caso comum: 2da com índices numéricos e difficulty
texto = "2DA V1.0\n\nNAME COL1 COL2\n1 a b\n2 c d\ndifficulty x y\n"
novas = {"NEW1": (10, ["A", "B"]), "NEW2": (20, ["C", "D"])}
esperado = "2DA V1.0\n\nNAME COL1 COL2 NEW1 NEW2\n1 a b A C\n2 c d B D\ndifficulty x y 10 20\n"
assert com_colunas(texto, novas) == esperado

# Lista vazia de novas colunas
assert com_colunas("2DA V1.0\n\nNAME\n1\n", {}) == "2DA V1.0\n\nNAME\n1\n"

# Texto vazio (apenas cabeçalho mínimo)
assert com_colunas("2DA V1.0\n\nNAME\n", {"X": (1, ["Y"])}) == "2DA V1.0\n\nNAME X\n"

# Limite: índice exato no tamanho da lista de fichas (int(r) == len(f))
novas_limite = {"COL": (5, ["A", "B"])}  # len=2
texto_limite = "2DA V1.0\n\nNAME\n1\n2\n"  # índice 2 == len(f) -> pega f[1] = "B"
assert com_colunas(texto_limite, novas_limite) == "2DA V1.0\n\nNAME COL\n1 A\n2 B\n"

# Limite: índice um a mais que o tamanho (int(r) == len(f) + 1 -> '*')
texto_mais = "2DA V1.0\n\nNAME\n1\n3\n"  # índice 3 > len(f)=2 -> '*'
assert com_colunas(texto_mais, novas_limite) == "2DA V1.0\n\nNAME COL\n1 A\n3 *\n"

# Limite: índice um a menos (int(r) == len(f) - 1 -> pega f[0])
texto_menos = "2DA V1.0\n\nNAME\n1\n"  # índice 1 -> f[0] = "A"
assert com_colunas(texto_menos, novas_limite) == "2DA V1.0\n\nNAME COL\n1 A\n"

# Branch if: linha com "difficulty" (case insensitive) usa difficulty
texto_diff = "2DA V1.0\n\nNAME\n1\nDIFFICULTY\n"
novas_diff = {"C1": (99, ["X"]), "C2": (88, ["Y"])}
assert com_colunas(texto_diff, novas_diff) == "2DA V1.0\n\nNAME C1 C2\n1 X Y\nDIFFICULTY 99 88\n"

# Branch if: linha vazia é ignorada (não vai para out)
texto_vazio_linha = "2DA V1.0\n\nNAME\n1\n\n2\n"
assert com_colunas(texto_vazio_linha, {"X": (1, ["A"])}) == "2DA V1.0\n\nNAME X\n1 A\n2 *\n"

# Múltiplas colunas novas, cada uma com sua lista de fichas
novas_multi = {"A": (1, ["a1", "a2"]), "B": (2, ["b1", "b2", "b3"]), "C": (3, ["c1"])}
texto_multi = "2DA V1.0\n\nNAME\n1\n2\n3\ndifficulty\n"
res = com_colunas(texto_multi, novas_multi)
assert "A B C" in res.splitlines()[2]
assert res.splitlines()[3].endswith("a1 b1 c1")
assert res.splitlines()[4].endswith("a2 b2 *")
assert res.splitlines()[5].endswith("* b3 *")
assert res.splitlines()[6].endswith("1 2 3")

# Valor difficulty negativo (ainda é int, só passa direto)
assert com_colunas("2DA V1.0\n\nNAME\ndifficulty\n", {"X": (-5, ["Y"])}) == "2DA V1.0\n\nNAME X\ndifficulty -5\n"

# Índice 0 (int(r) == 0 -> int(r) - 1 = -1 -> pega último da lista em Python)
texto_zero = "2DA V1.0\n\nNAME\n0\n"
assert com_colunas(texto_zero, {"X": (1, ["A", "B"])}) == "2DA V1.0\n\nNAME X\n0 B\n"

print("CERTO")
