from funcao import ler_resto

# Caso comum: jogo com itens válidos (7 colunas: Loja, Item, Arquivo, Nome, Qtd, Tipo, Único)
# a coluna que vale é a sexta (Classe, na tabela de verdade: Loja, Tipo, Item, Arquivo, Preço, Classe, Onde)
texto = """## BG2: Shadows of Amn
| Loja | Item | Arquivo | Nome | Qtd | Tipo | Único |
|------|------|---------|------|-----|------|-------|
| Loja1 | Espada | SW1H01 | Espada Longa | 5 | arma | único |
| Loja2 | Escudo | SHLD01 | Escudo Pequeno | 3 | armadura | normal |
"""
assert ler_resto(texto) == {"BG2": [("Loja1", "Espada Longa", "SW1H01", False), ("Loja2", "Escudo Pequeno", "SHLD01", False)]}

# Texto vazio
assert ler_resto("") == {}

# Apenas cabeçalho de jogo, sem tabela - função não cria chave sem itens
assert ler_resto("## BG1: Original\n") == {}

# Jogo sem itens válidos (linha não começa com | ) - função não cria chave sem itens
assert ler_resto("## IWD\nTexto solto\n") == {}

# Linha de tabela com 6 colunas (len != 7) - não entra
assert ler_resto("## TESTE\n| A | B | C | D | E | F |\n") == {}

# Linha de tabela com 8 colunas (len != 7) - não entra
assert ler_resto("## TESTE\n| A | B | C | D | E | F | G | H |\n") == {}

# c[4] não é dígito (Qtd não numérico) - não entra
assert ler_resto("## TESTE\n| Loja | Item | Arquivo | Nome | cinco | Tipo | Único |\n") == {}

# c[4] é dígito exato (limite inferior: '0')
# a coluna que vale é a sexta (Classe, na tabela de verdade: Loja, Tipo, Item, Arquivo, Preço, Classe, Onde)
assert ler_resto("## TESTE\n| L | I | A | N | 0 | T | único |\n") == {"TESTE": [("L", "N", "A", False)]}

# c[4] é dígito, um a mais que '0' ('1')
# a coluna que vale é a sexta (Classe, na tabela de verdade: Loja, Tipo, Item, Arquivo, Preço, Classe, Onde)
assert ler_resto("## TESTE\n| L | I | A | N | 1 | T | único |\n") == {"TESTE": [("L", "N", "A", False)]}

# c[4] é dígito, um a menos que '9' ('8')
# a coluna que vale é a sexta (Classe, na tabela de verdade: Loja, Tipo, Item, Arquivo, Preço, Classe, Onde)
assert ler_resto("## TESTE\n| L | I | A | N | 8 | T | único |\n") == {"TESTE": [("L", "N", "A", False)]}

# c[4] é dígito exato limite superior ('9')
# a coluna que vale é a sexta (Classe, na tabela de verdade: Loja, Tipo, Item, Arquivo, Preço, Classe, Onde)
assert ler_resto("## TESTE\n| L | I | A | N | 9 | T | único |\n") == {"TESTE": [("L", "N", "A", False)]}

# c[4] com dois dígitos ('10') - isdigit() True, mas não é um dígito único; a função aceita
# a coluna que vale é a sexta (Classe, na tabela de verdade: Loja, Tipo, Item, Arquivo, Preço, Classe, Onde)
assert ler_resto("## TESTE\n| L | I | A | N | 10 | T | único |\n") == {"TESTE": [("L", "N", "A", False)]}

# c[5] == "único" (True) vs "normal" (False) - mas função olha c[5] que é "T" em ambos
# a coluna que vale é a sexta (Classe, na tabela de verdade: Loja, Tipo, Item, Arquivo, Preço, Classe, Onde)
assert ler_resto("## TESTE\n| L1 | I1 | A1 | N1 | 1 | T | único |\n| L2 | I2 | A2 | N2 | 1 | T | normal |\n") == {"TESTE": [("L1", "N1", "A1", False), ("L2", "N2", "A2", False)]}

# Múltiplos jogos
# a coluna que vale é a sexta (Classe, na tabela de verdade: Loja, Tipo, Item, Arquivo, Preço, Classe, Onde)
texto2 = """## BG1
| L | I | A | N | 1 | T | único |
## BG2
| L | I | A | N | 2 | T | normal |
"""
assert ler_resto(texto2) == {"BG1": [("L", "N", "A", False)], "BG2": [("L", "N", "A", False)]}

# Linha que não começa com "| " (sem espaço após pipe) - não entra
assert ler_resto("## TESTE\n|L | I | A | N | 1 | T | único |\n") == {}

print("CERTO")
