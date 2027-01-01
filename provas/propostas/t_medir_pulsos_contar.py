from funcao import contar

# Caso comum: 3 efeitos, 2 donos diferentes
cre = bytearray(0x2C4 + 8 + 3 * 0x108)
cre[0x2C4:0x2C8] = (0x2CC).to_bytes(4, "little")  # offset dos efeitos (o)
cre[0x2C8:0x2CC] = (3).to_bytes(4, "little")       # n = 3
# Efeito 0: dono "MAGE"
cre[0x2CC + 0x8C:0x2CC + 0x94] = b"MAGE\0\0\0\0"
# Efeito 1: dono "CLERIC"
cre[0x2CC + 0x108 + 0x8C:0x2CC + 0x108 + 0x94] = b"CLERIC\0\0"
# Efeito 2: dono "MAGE" (outro do mesmo dono)
cre[0x2CC + 2 * 0x108 + 0x8C:0x2CC + 2 * 0x108 + 0x94] = b"MAGE\0\0\0\0"
assert contar(bytes(cre)) == {"MAGE": 2, "CLERIC": 1}

# Lista vazia (n = 0)
cre_vazio = bytearray(0x2C4 + 8)
cre_vazio[0x2C4:0x2C8] = (0x2CC).to_bytes(4, "little")
cre_vazio[0x2C8:0x2CC] = (0).to_bytes(4, "little")
assert contar(bytes(cre_vazio)) == {}

# Um efeito só
cre_um = bytearray(0x2C4 + 8 + 0x108)
cre_um[0x2C4:0x2C8] = (0x2CC).to_bytes(4, "little")
cre_um[0x2C8:0x2CC] = (1).to_bytes(4, "little")
cre_um[0x2CC + 0x8C:0x2CC + 0x94] = b"DRUID\0\0\0"
assert contar(bytes(cre_um)) == {"DRUID": 1}

# Dono com lowercase vira uppercase
cre_low = bytearray(0x2C4 + 8 + 0x108)
cre_low[0x2C4:0x2C8] = (0x2CC).to_bytes(4, "little")
cre_low[0x2C8:0x2CC] = (1).to_bytes(4, "little")
cre_low[0x2CC + 0x8C:0x2CC + 0x94] = b"mage\0\0\0\0"
assert contar(bytes(cre_low)) == {"MAGE": 1}

# Dono com null no meio: so pega ate o primeiro \0
cre_null = bytearray(0x2C4 + 8 + 0x108)
cre_null[0x2C4:0x2C8] = (0x2CC).to_bytes(4, "little")
cre_null[0x2C8:0x2CC] = (1).to_bytes(4, "little")
cre_null[0x2CC + 0x8C:0x2CC + 0x94] = b"AB\0CD\0\0\0"
assert contar(bytes(cre_null)) == {"AB": 1}

# Limite: offset no inicio dos efeitos (0x2CC)
cre_off = bytearray(0x2C4 + 8 + 0x108)
cre_off[0x2C4:0x2C8] = (0x2CC).to_bytes(4, "little")
cre_off[0x2C8:0x2CC] = (1).to_bytes(4, "little")
cre_off[0x2CC + 0x8C:0x2CC + 0x94] = b"TEST\0\0\0\0"
assert contar(bytes(cre_off)) == {"TEST": 1}

# Limite: offset um a mais (0x2CD) - efeito desalinhado, mas funcao le o que la estiver
cre_off1 = bytearray(0x2C4 + 8 + 0x108 + 1)
cre_off1[0x2C4:0x2C8] = (0x2CD).to_bytes(4, "little")
cre_off1[0x2C8:0x2CC] = (1).to_bytes(4, "little")
cre_off1[0x2CD + 0x8C:0x2CD + 0x94] = b"OFF1\0\0\0\0"
assert contar(bytes(cre_off1)) == {"OFF1": 1}

# Limite: offset um a menos (0x2CB) - le de dentro do header
cre_offm1 = bytearray(0x2C4 + 8 + 0x108)
cre_offm1[0x2C4:0x2C8] = (0x2CB).to_bytes(4, "little")
cre_offm1[0x2C8:0x2CC] = (1).to_bytes(4, "little")
cre_offm1[0x2CB + 0x8C:0x2CB + 0x94] = b"OFFM\0\0\0\0"
assert contar(bytes(cre_offm1)) == {"OFFM": 1}

# n = 1 (limite inferior do loop)
cre_n1 = bytearray(0x2C4 + 8 + 0x108)
cre_n1[0x2C4:0x2C8] = (0x2CC).to_bytes(4, "little")
cre_n1[0x2C8:0x2CC] = (1).to_bytes(4, "little")
cre_n1[0x2CC + 0x8C:0x2CC + 0x94] = b"N1\0\0\0\0\0"
assert contar(bytes(cre_n1)) == {"N1": 1}

# n = 2 (limite: loop roda 2 vezes)
cre_n2 = bytearray(0x2C4 + 8 + 2 * 0x108)
cre_n2[0x2C4:0x2C8] = (0x2CC).to_bytes(4, "little")
cre_n2[0x2C8:0x2CC] = (2).to_bytes(4, "little")
cre_n2[0x2CC + 0x8C:0x2CC + 0x94] = b"A\0\0\0\0\0\0\0"
cre_n2[0x2CC + 0x108 + 0x8C:0x2CC + 0x108 + 0x94] = b"B\0\0\0\0\0\0\0"
assert contar(bytes(cre_n2)) == {"A": 1, "B": 1}

print("CERTO")
