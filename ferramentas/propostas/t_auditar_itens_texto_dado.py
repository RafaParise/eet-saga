from funcao import dado

# Caso comum: item não-arma (nh=0), atributos básicos
b = bytearray(200)
b[0x4C:0x50] = (100).to_bytes(4, "little")  # Peso
b[0x64:0x6A] = (0x80).to_bytes(4, "little") + (0).to_bytes(2, "little")  # oh=0x80, nh=0
for n, o in {"Força": 0x26, "Inteligência": 0x2A, "Destreza": 0x2C, "Sabedoria": 0x2E, "Constituição": 0x30, "Carisma": 0x32}.items():
    if n in {"Inteligência", "Destreza", "Sabedoria", "Constituição"}:
        b[o] = 10
    else:
        b[o:o+2] = (15).to_bytes(2, "little")
r = dado(b)
assert r["Peso"] == 100
assert r["Força"] == 15
assert r["Inteligência"] == 10
assert r["Destreza"] == 10
assert r["Sabedoria"] == 10
assert r["Constituição"] == 10
assert r["Carisma"] == 15
assert "Velocidade" not in r

# Limite: nh != 0 mas item em 0x1C NÃO está em ARMA -> sem bloco de arma
b2 = bytearray(200)
b2[0x4C:0x50] = (50).to_bytes(4, "little")
b2[0x64:0x6A] = (0x90).to_bytes(4, "little") + (1).to_bytes(2, "little")  # nh=1
b2[0x1C:0x1E] = (99).to_bytes(2, "little")  # não está em ARMA
for n, o in {"Força": 0x26, "Inteligência": 0x2A, "Destreza": 0x2C, "Sabedoria": 0x2E, "Constituição": 0x30, "Carisma": 0x32}.items():
    if n in {"Inteligência", "Destreza", "Sabedoria", "Constituição"}:
        b2[o] = 5
    else:
        b2[o:o+2] = (8).to_bytes(2, "little")
r2 = dado(b2)
assert r2["Peso"] == 50
assert "Velocidade" not in r2

# Arma válida: nh != 0 e item em 0x1C está em ARMA (5 ∈ ARMA)
b3 = bytearray(300)
b3[0x4C:0x50] = (200).to_bytes(4, "little")
b3[0x64:0x6A] = (0xA0).to_bytes(4, "little") + (1).to_bytes(2, "little")  # oh=0xA0, nh=1
b3[0x1C:0x1E] = (5).to_bytes(2, "little")  # 5 ∈ ARMA
for n, o in {"Força": 0x26, "Inteligência": 0x2A, "Destreza": 0x2C, "Sabedoria": 0x2E, "Constituição": 0x30, "Carisma": 0x32}.items():
    if n in {"Inteligência", "Destreza", "Sabedoria", "Constituição"}:
        b3[o] = 12
    else:
        b3[o:o+2] = (18).to_bytes(2, "little")
# Dados da arma em h=0xA0
b3[0xA0 + 0x12] = 7  # Velocidade
b3[0xA0 + 0x14:0xA0 + 0x16] = (4).to_bytes(2, "little", signed=True)  # Acerto
b3[0xA0 + 0x18] = 6  # Dano: lados do dado
b3[0xA0 + 0x16] = 3  # Dano: bônus (só conta se lados > 0)
b3[0xA0 + 0x1A:0xA0 + 0x1C] = (-2).to_bytes(2, "little", signed=True)  # Dano: extra (signed)
r3 = dado(b3)
assert r3["Velocidade"] == 7
assert r3["Acerto"] == 4
assert r3["Dano"] == (6, 3, -2)

# Limite Dano: lados = 0 -> bônus zera
b4 = bytearray(300)
b4[0x4C:0x50] = (10).to_bytes(4, "little")
b4[0x64:0x6A] = (0xB0).to_bytes(4, "little") + (1).to_bytes(2, "little")
b4[0x1C:0x1E] = (14).to_bytes(2, "little")  # 14 ∈ ARMA
for n, o in {"Força": 0x26, "Inteligência": 0x2A, "Destreza": 0x2C, "Sabedoria": 0x2E, "Constituição": 0x30, "Carisma": 0x32}.items():
    if n in {"Inteligência", "Destreza", "Sabedoria", "Constituição"}:
        b4[o] = 0
    else:
        b4[o:o+2] = (0).to_bytes(2, "little")
b4[0xB0 + 0x12] = 0
b4[0xB0 + 0x14:0xB0 + 0x16] = (0).to_bytes(2, "little", signed=True)
b4[0xB0 + 0x18] = 0  # lados = 0
b4[0xB0 + 0x16] = 99  # bônus ignorado
b4[0xB0 + 0x1A:0xB0 + 0x1C] = (0).to_bytes(2, "little", signed=True)
r4 = dado(b4)
assert r4["Dano"] == (0, 0, 0)

# Limites de byte (0 e 255) nos atributos de 1 byte
b5 = bytearray(200)
b5[0x4C:0x50] = (1).to_bytes(4, "little")
b5[0x64:0x6A] = (0xC0).to_bytes(4, "little") + (0).to_bytes(2, "little")
b5[0x2A] = 0  # Inteligência
b5[0x2C] = 255  # Destreza
b5[0x2E] = 0  # Sabedoria
b5[0x30] = 255  # Constituição
b5[0x26:0x28] = (0).to_bytes(2, "little")  # Força
b5[0x32:0x34] = (65535).to_bytes(2, "little")  # Carisma
r5 = dado(b5)
assert r5["Inteligência"] == 0
assert r5["Destreza"] == 255
assert r5["Sabedoria"] == 0
assert r5["Constituição"] == 255
assert r5["Força"] == 0
assert r5["Carisma"] == 65535

# Limites de signed short no Acerto e Dano.extra (-32768, 32767)
b6 = bytearray(300)
b6[0x4C:0x50] = (1).to_bytes(4, "little")
b6[0x64:0x6A] = (0xD0).to_bytes(4, "little") + (1).to_bytes(2, "little")
b6[0x1C:0x1E] = (15).to_bytes(2, "little")  # 15 ∈ ARMA
for n, o in {"Força": 0x26, "Inteligência": 0x2A, "Destreza": 0x2C, "Sabedoria": 0x2E, "Constituição": 0x30, "Carisma": 0x32}.items():
    if n in {"Inteligência", "Destreza", "Sabedoria", "Constituição"}:
        b6[o] = 1
    else:
        b6[o:o+2] = (1).to_bytes(2, "little")
b6[0xD0 + 0x12] = 1
b6[0xD0 + 0x14:0xD0 + 0x16] = (-32768).to_bytes(2, "little", signed=True)  # Acerto mínimo
b6[0xD0 + 0x18] = 1
b6[0xD0 + 0x16] = 1
b6[0xD0 + 0x1A:0xD0 + 0x1C] = (32767).to_bytes(2, "little", signed=True)  # Dano.extra máximo
r6 = dado(b6)
assert r6["Acerto"] == -32768
assert r6["Dano"][2] == 32767

# nh = 65535 (max unsigned short) ainda é truthy
b7 = bytearray(300)
b7[0x4C:0x50] = (1).to_bytes(4, "little")
b7[0x64:0x6A] = (0xE0).to_bytes(4, "little") + (65535).to_bytes(2, "little")
b7[0x1C:0x1E] = (16).to_bytes(2, "little")  # 16 ∈ ARMA
for n, o in {"Força": 0x26, "Inteligência": 0x2A, "Destreza": 0x2C, "Sabedoria": 0x2E, "Constituição": 0x30, "Carisma": 0x32}.items():
    if n in {"Inteligência", "Destreza", "Sabedoria", "Constituição"}:
        b7[o] = 1
    else:
        b7[o:o+2] = (1).to_bytes(2, "little")
b7[0xE0 + 0x12] = 1
b7[0xE0 + 0x14:0xE0 + 0x16] = (1).to_bytes(2, "little", signed=True)
b7[0xE0 + 0x18] = 1
b7[0xE0 + 0x16] = 1
b7[0xE0 + 0x1A:0xE0 + 0x1C] = (1).to_bytes(2, "little", signed=True)
r7 = dado(b7)
assert r7["Velocidade"] == 1

print("CERTO")
