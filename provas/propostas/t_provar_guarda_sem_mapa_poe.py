from funcao import poe

# Caso comum: roteiro já tem o miolo no início (após SC\n) → retorna roteiro inalterado
miolo = b"CR\nmeio\nCR\n"
bloco = b"SC\n" + miolo + b"SC"
roteiro = b"SC\n" + miolo + b"resto"
assert poe(roteiro, bloco) == roteiro

# Caso comum: roteiro NÃO tem o miolo → prepende miolo
roteiro2 = b"SC\noutro"
esperado = b"SC\n" + miolo + b"outro"
assert poe(roteiro2, bloco) == esperado

# Limite: miolo mínimo válido (CR\nCR\n = 6 bytes)
miolo_min = b"CR\nCR\n"
bloco_min = b"SC\n" + miolo_min + b"SC"
roteiro_min = b"SC\n" + miolo_min + b"x"
assert poe(roteiro_min, bloco_min) == roteiro_min

# Limite: roteiro[3:] exatamente igual ao miolo (borda do startswith)
roteiro_exato = b"SC\n" + miolo
assert poe(roteiro_exato, bloco) == roteiro_exato

# Limite: roteiro[3:] um byte a menos que miolo → não começa com miolo
roteiro_curto = b"SC\nCR\nmeio\nCR"
assert poe(roteiro_curto, bloco) == b"SC\n" + miolo + b"CR\nmeio\nCR"

# Limite: roteiro[3:] um byte a mais que miolo → começa com miolo
roteiro_longo = b"SC\n" + miolo + b"z"
assert poe(roteiro_longo, bloco) == roteiro_longo

# Bloco com espaços ANTES do miolo (inválido: bloco deve começar com SC\n)
# Bloco com \n entre miolo e SC final → miolo extraído inclui \n → falha no assert miolo.endswith(b"CR\n")
# A função só aceita bloco = SC\n + miolo + SC (nada entre miolo e SC final)

print("CERTO")
