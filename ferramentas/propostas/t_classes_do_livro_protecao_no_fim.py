from funcao import protecao_no_fim

# Caso comum: efeitos normais, opcode 206 vai para o fim
corpo = b"\xce\0" + b"x" * 46 + b"\x01\0" + b"y" * 46
assert protecao_no_fim(corpo) == b"\x01\0" + b"y" * 46 + b"\xce\0" + b"x" * 46

# Lista vazia
assert protecao_no_fim(b"") == b""

# Um efeito só (não é 206)
assert protecao_no_fim(b"\x01\0" + b"z" * 46) == b"\x01\0" + b"z" * 46

# Um efeito só (é 206)
assert protecao_no_fim(b"\xce\0" + b"z" * 46) == b"\xce\0" + b"z" * 46

# Dois 206 seguidos: ordem relativa mantida (sort estável)
corpo2 = b"\xce\0" + b"a" * 46 + b"\xce\0" + b"b" * 46
assert protecao_no_fim(corpo2) == corpo2

# Limite do alvo == 5: alvo 4 não modifica
corpo_alvo4 = b"\xce\0\1" + b"w" * 45
assert protecao_no_fim(corpo_alvo4, alvo=4) == corpo_alvo4

# Alvo 5 modifica opcode 206 target 1 para target 2
corpo_alvo5 = b"\xce\0\1" + b"w" * 45
esperado = b"\xce\0\2" + b"w" * 45
assert protecao_no_fim(corpo_alvo5, alvo=5) == esperado

# Alvo 5 não modifica se não for opcode 206 target 1
corpo_outro = b"\xce\0\2" + b"w" * 45
assert protecao_no_fim(corpo_outro, alvo=5) == corpo_outro

# Alvo 5 não modifica se opcode diferente
corpo_opcode_outro = b"\x01\0\1" + b"w" * 45
assert protecao_no_fim(corpo_opcode_outro, alvo=5) == corpo_opcode_outro

# Múltiplos efeitos: 206 target 1 vira target 2 e vai para o fim
corpo_misto = b"\xce\0\1" + b"a" * 45 + b"\x01\0" + b"b" * 46 + b"\xce\0\2" + b"c" * 45
# Após alvo=5: primeiro vira \xce\0\2, depois sort coloca 206 no fim
# Ordem final: \x01\0..., \xce\0\2 (modificado, era o primeiro), \xce\0\2 (original, era o terceiro)
resultado = protecao_no_fim(corpo_misto, alvo=5)
assert resultado[:48] == b"\x01\0" + b"b" * 46
assert resultado[48:96] == b"\xce\0\2" + b"a" * 45
assert resultado[96:] == b"\xce\0\2" + b"c" * 45

# Tamanho não múltiplo de 48: último pedaço menor é mantido como efeito
corpo_curto = b"\x01\0" + b"z" * 10
assert protecao_no_fim(corpo_curto) == corpo_curto

print("CERTO")
