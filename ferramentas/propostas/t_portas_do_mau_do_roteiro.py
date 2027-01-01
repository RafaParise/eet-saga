from funcao import do_roteiro

# Caso comum: alinhamentos basicos com mascara (n <= 15, n & 15 em {1,2,3})
assert do_roteiro("Alignment(#21,1)") == "Alignment(Player1,MASK_GOOD)"
assert do_roteiro("Alignment(#21,2)") == "Alignment(Player1,MASK_GENEUTRAL)"
assert do_roteiro("Alignment(#21,3)") == "Alignment(Player1,MASK_EVIL)"

# Limite: n == 15 (15 & 15 = 15 nao mapeia -> True)
assert do_roteiro("Alignment(#21,15)") == "True()"

# Limite: n == 16 (16 & 15 = 0 nao mapeia -> True)
assert do_roteiro("Alignment(#21,16)") == "True()"

# Caso comum sem mascara (n > 15, n & 15 em {1,2,3})
assert do_roteiro("Alignment(#21,17)") == "Alignment(Player1,GOOD)"
assert do_roteiro("Alignment(#21,18)") == "Alignment(Player1,NEUTRAL)"
assert do_roteiro("Alignment(#21,19)") == "Alignment(Player1,EVIL)"

# Limite: n == 31 (31 & 15 = 15 nao mapeia -> True)
assert do_roteiro("Alignment(#21,31)") == "True()"

# Limite: n == 32 (32 & 15 = 0 nao mapeia -> True)
assert do_roteiro("Alignment(#21,32)") == "True()"

# Valores que nao mapeiam (n & 15 nao em {1,2,3}) -> True()
assert do_roteiro("Alignment(#21,0)") == "True()"
assert do_roteiro("Alignment(#21,4)") == "True()"
assert do_roteiro("Alignment(#21,5)") == "True()"

# Texto vazio
assert do_roteiro("") == ""

# Texto sem Alignment
assert do_roteiro("OutraCoisa(#21,1)") == "OutraCoisa(Player1,1)"

# Substituicao final de (#21 solto
assert do_roteiro("Teste(#21") == "Teste(Player1"

# Multiplas ocorrencias
assert do_roteiro("Alignment(#21,1) e Alignment(#21,17)") == "Alignment(Player1,MASK_GOOD) e Alignment(Player1,GOOD)"

print("CERTO")
