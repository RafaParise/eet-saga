from funcao import motivo

# Caso comum: classe REPETIDO, 1 arquivo fora do padrao (limite permitido)
assert motivo("REPETIDO", ["a.txt", "b.txt", "c.log"], [{"classe": "REPETIDO", "item": r".*\.txt", "motivo": "sao txt"}]) == "sao txt"

# Classe nao REPETIDO: 0 arquivos fora do padrao (limite 0)
assert motivo("OUTRO", ["a.txt", "b.txt"], [{"classe": "OUTRO", "item": r".*\.txt", "motivo": "todos txt"}]) == "todos txt"

# REPETIDO: 0 arquivos fora (abaixo do limite 1)
assert motivo("REPETIDO", ["a.txt", "b.txt"], [{"classe": "REPETIDO", "item": r".*\.txt", "motivo": "zero fora"}]) == "zero fora"

# REPETIDO: 2 arquivos fora (acima do limite 1) -> nao casa, passa pro proximo
assert motivo("REPETIDO", ["a.txt", "b.log", "c.log"], [{"classe": "REPETIDO", "item": r".*\.txt", "motivo": "dois fora"}, {"classe": "REPETIDO", "item": r".*\.log", "motivo": "sao log"}]) == "sao log"

# OUTRO: 1 arquivo fora (acima do limite 0) -> nao casa nenhum, retorna None
assert motivo("OUTRO", ["a.txt", "b.log"], [{"classe": "OUTRO", "item": r".*\.txt", "motivo": "um fora"}, {"classe": "OUTRO", "item": r".*\.log", "motivo": "sao log"}]) is None

# Todos arquivos fora do padrao (len(fora) == len(arquivos)) -> falha a terceira condicao
assert motivo("REPETIDO", ["a.log", "b.log"], [{"classe": "REPETIDO", "item": r".*\.txt", "motivo": "todos fora"}]) is None

# Lista de arquivos vazia -> len(fora) < len(arquivos) e 0 < 0 = False
assert motivo("REPETIDO", [], [{"classe": "REPETIDO", "item": r".*", "motivo": "vazio"}]) is None

# Lista de motivos vazia -> retorna None
assert motivo("REPETIDO", ["a.txt"], []) is None

# Classe nao casa com nenhum motivo -> retorna None
assert motivo("NAO_EXISTE", ["a.txt"], [{"classe": "REPETIDO", "item": r".*", "motivo": "x"}]) is None

# Padrao regex: fullmatch exige correspondencia total
assert motivo("REPETIDO", ["arquivo.txt"], [{"classe": "REPETIDO", "item": r"arquivo\.txt", "motivo": "exato"}]) == "exato"
assert motivo("REPETIDO", ["arquivo.txt"], [{"classe": "REPETIDO", "item": r"arquivo", "motivo": "parcial"}]) is None

# Multiplos motivos: retorna o primeiro que casa
assert motivo("REPETIDO", ["a.txt", "b.log"], [{"classe": "REPETIDO", "item": r".*\.log", "motivo": "primeiro"}, {"classe": "REPETIDO", "item": r".*\.txt", "motivo": "segundo"}]) == "primeiro"

# Limite REPETIDO: exatamente 1 fora (valor exato do limite)
assert motivo("REPETIDO", ["a.txt", "b.log"], [{"classe": "REPETIDO", "item": r".*\.txt", "motivo": "um fora exato"}]) == "um fora exato"

# Limite OUTRO: exatamente 0 fora (valor exato do limite)
assert motivo("OUTRO", ["a.txt", "b.txt"], [{"classe": "OUTRO", "item": r".*\.txt", "motivo": "zero fora exato"}]) == "zero fora exato"

print("CERTO")
