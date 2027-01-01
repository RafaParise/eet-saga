from funcao import niveis

# Caso comum: progressão aritmética com passo 1
assert niveis([1, 2, 3, 4, 5]) == "1 a 5, todo nível"

# Progressão aritmética com passo > 1
assert niveis([2, 5, 8, 11]) == "2 a 11, a cada 3"

# Limite: exatamente 3 elementos (mínimo para 1º if)
assert niveis([10, 20, 30]) == "10 a 30, a cada 10"

# Limite: 2 elementos NÃO entra no 1º if (len > 2 falha)
assert niveis([5, 10]) == "5, 10"

# Lista vazia
assert niveis([]) == ""

# Um elemento
assert niveis([7]) == "7"

# Dois elementos iguais (duplicata, mas len(c) == 1 falha no 2º if)
assert niveis([4, 4]) == "4 (2 vezes)"

# 2º if: duplicatas em range contínuo
assert niveis([1, 2, 2, 3]) == "1 a 3, todo nível; 2 vezes no 2"

# 2º if falha: range com passo > 1 NÃO é contínuo (step 1) -> cai no 3º caso
assert niveis([2, 4, 4, 6]) == "2, 4 (2 vezes), 6"

# 2º if: limite - range contínuo com duplicata no mínimo
assert niveis([5, 5, 6, 7]) == "5 a 7, todo nível; 2 vezes no 5"

# 2º if: limite - range contínuo com duplicata no máximo
assert niveis([3, 4, 5, 5]) == "3 a 5, todo nível; 2 vezes no 5"

# 2º if falha: range NÃO contínuo (tem buraco) -> cai no 3º caso
assert niveis([1, 2, 2, 4]) == "1, 2 (2 vezes), 4"

# DEFEITO: devolve '3 a 3, a cada 0'; o certo seria '3 (3 vezes)', porque passo 0 não é progressão válida
assert niveis([3, 3, 3]) == "3 a 3, a cada 0"

# 3º caso: valores sem duplicata, fora de progressão (passo não constante)
assert niveis([1, 3, 6]) == "1, 3, 6"

# 2º if: múltiplas duplicatas em range contínuo
assert niveis([1, 1, 2, 2, 3]) == "1 a 3, todo nível; 2 vezes no 1; 2 vezes no 2"

# Valores negativos em progressão
assert niveis([-3, -1, 1, 3]) == "-3 a 3, a cada 2"

print("CERTO")
