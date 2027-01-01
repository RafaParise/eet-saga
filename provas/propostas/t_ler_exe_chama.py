from funcao import chama

# Caso comum: função chama alvo uma vez
assert chama("<foo>:\n  call bar\n", "bar") == {"foo": 1}

# Caso comum: função chama alvo múltiplas vezes
assert chama("<foo>:\n  call bar\n  jmp bar\n", "bar") == {"foo": 2}

# Múltiplas funções chamam o mesmo alvo
assert chama("<foo>:\n  call bar\n<baz>:\n  call bar\n", "bar") == {"foo": 1, "baz": 1}

# Alvo vazio: não deve encontrar nada (regex \b falha com string vazia)
assert chama("<foo>:\n  call bar\n", "") == {}

# ASM vazio
assert chama("", "bar") == {}

# Função chamando a si mesma: não conta (alvo not in dentro)
assert chama("<bar>:\n  call bar\n", "bar") == {}

# Linha com call/jmp mas sem o alvo
assert chama("<foo>:\n  call baz\n", "bar") == {}

# Alvo aparece mas não como call/jmp
assert chama("<foo>:\n  mov bar, 1\n", "bar") == {}

# Limite regex: call no início da linha
assert chama("<foo>:\ncall bar\n", "bar") == {"foo": 1}

# Limite regex: jmp no final da linha
assert chama("<foo>:\n  jmp bar\n", "bar") == {"foo": 1}

# Limite regex: call dentro de palavra não conta (word boundary)
assert chama("<foo>:\n  recall bar\n", "bar") == {}

# Limite regex: jmp dentro de palavra não conta
assert chama("<foo>:\n  jump bar\n", "bar") == {}

# Função com nome que contém o alvo: não conta (alvo in dentro -> False)
assert chama("<barbaz>:\n  call bar\n", "bar") == {}

# Várias linhas, só uma com call/jmp alvo
assert chama("<foo>:\n  nop\n  call bar\n  nop\n", "bar") == {"foo": 1}

# Alvo com caracteres especiais de regex (escape não feito na função)
assert chama("<foo>:\n  call bar.baz\n", "bar.baz") == {"foo": 1}

print("CERTO")
