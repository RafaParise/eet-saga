from funcao import que_faltam

# Caso comum: itens novos com ícones, lista com entradas existentes (3 palavras por linha: nome UVUSXXXX dummy)
its = {
    ("novo1", "ic1", "ty1", "q1"): b"dados1",
    ("novo2", "ic2", "ty2", "q2"): b"dados2",
}
lista = "existe1 UVUS0001 x\nexiste2 UVUS0002 y\n"
def desenhar(ic, ty, q):
    return f"{ic}-{ty}-{q}".encode()
out, linhas = que_faltam(its, lista, desenhar)
assert out == {"UVUS0003.BAM": b"ic1-ty1-q1", "UVUS0004.BAM": b"ic2-ty2-q2"}
assert linhas == ["novo1 UVUS0003 q1", "novo2 UVUS0004 q2"]

# Lista vazia: num começa em 0
its = {("a", "ic", "ty", "q"): b"x"}
lista = ""
out, linhas = que_faltam(its, lista, desenhar)
assert out == {"UVUS0000.BAM": b"ic-ty-q"}
assert linhas == ["a UVUS0000 q"]

# its vazio: retorna dicts/listas vazias (3 palavras por linha)
its = {}
lista = "existe UVUS0005 x\n"
out, linhas = que_faltam(its, lista, desenhar)
assert out == {}
assert linhas == []

# Item já em tem: pula (3 palavras por linha)
its = {("existe1", "ic", "ty", "q"): b"x"}
lista = "existe1 UVUS0001 x\n"
out, linhas = que_faltam(its, lista, desenhar)
assert out == {}
assert linhas == []

# Ícone já em nomes (mesmo ic, ty, q): reaproveita UVUS
its = {
    ("novo1", "ic1", "ty1", "q1"): b"x",
    ("novo2", "ic1", "ty1", "q1"): b"y",
}
lista = ""
out, linhas = que_faltam(its, lista, desenhar)
assert out == {"UVUS0000.BAM": b"ic1-ty1-q1"}
assert linhas == ["novo1 UVUS0000 q1", "novo2 UVUS0000 q1"]

# ic falsy (string vazia): usa '-' e não chama desenhar
its = {("sem_ic", "", "ty", "q"): b"x"}
lista = ""
out, linhas = que_faltam(its, lista, desenhar)
assert out == {}
assert linhas == ["sem_ic - q"]

# Limite do max: UVUS9999 existente -> próximo é UVUS10000 (3 palavras por linha)
its = {("novo", "ic", "ty", "q"): b"x"}
lista = "existe UVUS9999 x\n"
out, linhas = que_faltam(its, lista, desenhar)
assert out == {"UVUS10000.BAM": b"ic-ty-q"}
assert linhas == ["novo UVUS10000 q"]

# Vários UVUS na lista: pega o maior (3 palavras por linha)
its = {("novo", "ic", "ty", "q"): b"x"}
lista = "a UVUS0001 x\nb UVUS0005 y\nc UVUS0003 z\n"
out, linhas = que_faltam(its, lista, desenhar)
assert out == {"UVUS0006.BAM": b"ic-ty-q"}
assert linhas == ["novo UVUS0006 q"]

# UVUS com hífen na lista: ignora (f != "-") (3 palavras por linha)
its = {("novo", "ic", "ty", "q"): b"x"}
lista = "existe - x\n"
out, linhas = que_faltam(its, lista, desenhar)
assert out == {"UVUS0000.BAM": b"ic-ty-q"}
assert linhas == ["novo UVUS0000 q"]

# Linhas vazias na lista: ignoradas (3 palavras por linha)
its = {("novo", "ic", "ty", "q"): b"x"}
lista = "\n\nexiste UVUS0002 x\n\n"
out, linhas = que_faltam(its, lista, desenhar)
assert out == {"UVUS0003.BAM": b"ic-ty-q"}
assert linhas == ["novo UVUS0003 q"]

# Item em tem: pula (mesmo com ícone '-') (3 palavras por linha)
its = {("existe", "", "ty", "q"): b"x"}
lista = "existe - x\n"
out, linhas = que_faltam(its, lista, desenhar)
assert out == {}
assert linhas == []

print("CERTO")
