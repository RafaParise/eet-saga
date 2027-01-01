from funcao import ler_lista

# Caso comum: jogo válido + linhas de tabela válidas
md = "## BG1:\n| Loja A | x | Item 1 | arq1.itm | y | Classe1 | Onde 1 |\n| Loja B | x | Item 2 | arq2.itm | y | Classe2 | Onde 2 |"
assert ler_lista(md) == [("BG1", "Loja A", "Item 1", "arq1.itm", "Classe1", "Onde 1"), ("BG1", "Loja B", "Item 2", "arq2.itm", "Classe2", "Onde 2")]

# Texto vazio
assert ler_lista("") == []

# Apenas cabeçalho de jogo, sem tabela
assert ler_lista("## BG1:\n## SoD:") == []

# Cabeçalho não-jogo reseta jogo
md = "## BG1:\n| A | x | B | arq.itm | y | C | D |\n## Outro:\n| E | x | F | arq2.itm | y | G | H |"
assert ler_lista(md) == [("BG1", "A", "B", "arq.itm", "C", "D")]

# Linha com 6 colunas (não 7) é ignorada
md = "## BG1:\n| A | x | B | arq.itm | y | C |"
assert ler_lista(md) == []

# Linha com 8 colunas (não 7) é ignorada
md = "## BG1:\n| A | x | B | arq.itm | y | C | D | E |"
assert ler_lista(md) == []

# Cabeçalho da tabela (c[3] == "Arquivo") é ignorado
md = "## BG1:\n| Loja | x | Item | Arquivo | y | Classe | Onde |\n| A | x | B | arq.itm | y | C | D |"
assert ler_lista(md) == [("BG1", "A", "B", "arq.itm", "C", "D")]

# Linha separadora (--- no c[0]) é ignorada
md = "## BG1:\n| --- | x | B | arq.itm | y | C | D |\n| A | x | B | arq.itm | y | C | D |"
assert ler_lista(md) == [("BG1", "A", "B", "arq.itm", "C", "D")]

# Linha sem | no início é ignorada
md = "## BG1:\nLoja A | x | Item 1 | arq1.itm | y | Classe1 | Onde 1\n| Loja B | x | Item 2 | arq2.itm | y | Classe2 | Onde 2 |"
assert ler_lista(md) == [("BG1", "Loja B", "Item 2", "arq2.itm", "Classe2", "Onde 2")]

# Múltiplos jogos
md = "## BG1:\n| A | x | B | arq1.itm | y | C | D |\n## BG2:\n| E | x | F | arq2.itm | y | G | H |"
assert ler_lista(md) == [("BG1", "A", "B", "arq1.itm", "C", "D"), ("BG2", "E", "F", "arq2.itm", "G", "H")]

# SoD e ToB também funcionam
md = "## SoD:\n| A | x | B | arq.itm | y | C | D |\n## ToB:\n| E | x | F | arq2.itm | y | G | H |"
assert ler_lista(md) == [("SoD", "A", "B", "arq.itm", "C", "D"), ("ToB", "E", "F", "arq2.itm", "G", "H")]

# Espaços extras nas colunas são removidos pelo strip
md = "## BG1:\n|  Loja A  | x |  Item 1  |  arq1.itm  | y |  Classe1  |  Onde 1  |"
assert ler_lista(md) == [("BG1", "Loja A", "Item 1", "arq1.itm", "Classe1", "Onde 1")]

print("CERTO")
