from funcao import escrever_tra

# Caso comum: entradas normais com e sem som
assert escrever_tra([(1, "Olá", "som1.wav"), (2, "Mundo", "")]) == "@1 = ~Olá~ som1.wav\n@2 = ~Mundo~\n"

# Lista vazia
assert escrever_tra([]) == "\n"

# Texto vazio (string vazia é permitida)
assert escrever_tra([(10, "", "som.wav")]) == "@10 = ~~ som.wav\n"

# Limite: texto com exatamente um ~ (deve levantar ValueError)
try:
    escrever_tra([(5, "Oi~", "")])
    assert False, "Deveria ter levantado ValueError"
except ValueError as e:
    assert str(e) == "@5: texto com ~"

# Limite: texto sem ~ (deve funcionar)
assert escrever_tra([(7, "Sem til", "")]) == "@7 = ~Sem til~\n"

# Limite: texto com múltiplos ~ (deve levantar ValueError)
try:
    escrever_tra([(8, "A~B~C", "")])
    assert False, "Deveria ter levantado ValueError"
except ValueError as e:
    assert str(e) == "@8: texto com ~"

# Som truthy (string não vazia)
assert escrever_tra([(3, "Teste", "audio.ogg")]) == "@3 = ~Teste~ audio.ogg\n"

# Som falsy (None)
assert escrever_tra([(4, "Teste", None)]) == "@4 = ~Teste~\n"

# Som falsy (0)
assert escrever_tra([(6, "Teste", 0)]) == "@6 = ~Teste~\n"

# Várias entradas misturadas
assert escrever_tra([
    (1, "Primeiro", "s1"),
    (2, "Segundo", ""),
    (3, "Terceiro", "s3"),
]) == "@1 = ~Primeiro~ s1\n@2 = ~Segundo~\n@3 = ~Terceiro~ s3\n"

print("CERTO")
