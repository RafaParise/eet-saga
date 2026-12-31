from funcao import scs

class Tab:
    def __init__(self):
        self.classe = {0: "?", 1: "fighter", 2: "mage", 3: "cleric", 4: "thief", 5: "skeleton", 6: "skeleton_warrior"}
        self.tac0 = {
            "fighter": [0] + [20 - i for i in range(21)],
            "mage": [0] + [20 - i//2 for i in range(21)],
            "cleric": [0] + [20 - i//2 for i in range(21)],
            "thief": [0] + [20 - i//3 for i in range(21)],
            "skeleton": [0] + [20 - i for i in range(21)],
            "skeleton_warrior": [0] + [20 - i for i in range(21)],
        }
        self.SALVA = {"fighter": "war", "mage": "wiz", "cleric": "pri", "thief": "rog", "skeleton": "war", "skeleton_warrior": "war"}
        self.salva = {
            "war": [[max(0, 14 - i//2) for _ in range(41)] for i in range(5)],
            "wiz": [[max(0, 14 - i//2) for _ in range(41)] for i in range(5)],
            "pri": [[max(0, 14 - i//2) for _ in range(41)] for i in range(5)],
            "rog": [[max(0, 14 - i//2) for _ in range(41)] for i in range(5)],
        }

tab = Tab()

# Caso comum: fighter nivel 5, TAC0 = 16, salvaguardas = 14,14,13,13,12
b = bytearray(1600)
b[0x234] = 5
b[0x235] = 0
b[0x273] = 1
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x235] == 0
assert r[0x52] == 16
assert r[0x54 + 0] == 14
assert r[0x54 + 1] == 14
assert r[0x54 + 2] == 13
assert r[0x54 + 3] == 13
assert r[0x54 + 4] == 12

# b[0x235] == 30 e b[0x234] <= 15: zera para 1 (limite exato 15)
b = bytearray(1600)
b[0x234] = 15
b[0x235] = 30
b[0x273] = 1
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x235] == 1

# b[0x235] == 30 e b[0x234] == 16: nao zera (um a mais do limite)
b = bytearray(1600)
b[0x234] = 16
b[0x235] = 30
b[0x273] = 1
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x235] == 30

# b[0x235] == 29: nao zera (um a menos do gatilho)
b = bytearray(1600)
b[0x234] = 15
b[0x235] = 29
b[0x273] = 1
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x235] == 29

# classe sem simbolo (0): usa "?" -> partes vazio -> v vazio -> max(20 - b[0x234], 0)
b = bytearray(1600)
b[0x234] = 10
b[0x235] = 0
b[0x273] = 0
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x52] == 10

# simbolo com underscore: "skeleton_warrior" -> partes = [("skeleton", n), ("warrior", n)]
# mas "warrior" nao esta em tac0, so "skeleton" conta
b = bytearray(1600)
b[0x234] = 5
b[0x235] = 0
b[0x273] = 6
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x52] == 16
assert r[0x54 + 0] == 14
assert r[0x54 + 1] == 14
assert r[0x54 + 2] == 13
assert r[0x54 + 3] == 13
assert r[0x54 + 4] == 12

# skeleton: aplica minimos de resistencia (0x5A, 0x5B, 0x5F, 0x60, 0x62, 0x63)
b = bytearray(1600)
b[0x234] = 5
b[0x235] = 0
b[0x273] = 5
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
b[0x5A] = 0
b[0x5B] = 0
b[0x5F] = 0
b[0x60] = 0
b[0x62] = 0
b[0x63] = 0
r = scs(bytes(b), tab)
assert r[0x5A] == 100
assert r[0x5B] == 100
assert r[0x5F] == 100
assert r[0x60] == 100
assert r[0x62] == 50
assert r[0x63] == 50

# skeleton_warrior: mesmo bloco de resistencias
b = bytearray(1600)
b[0x234] = 5
b[0x235] = 0
b[0x273] = 6
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
b[0x5A] = 0
b[0x5B] = 0
b[0x5F] = 0
b[0x60] = 0
b[0x62] = 0
b[0x63] = 0
r = scs(bytes(b), tab)
assert r[0x5A] == 100
assert r[0x5B] == 100
assert r[0x5F] == 100
assert r[0x60] == 100
assert r[0x62] == 50
assert r[0x63] == 50

# TAC0 ja melhor que o calculado: min mantem o original
b = bytearray(1600)
b[0x234] = 5
b[0x235] = 0
b[0x273] = 1
b[0x52] = 10
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x52] == 10

# Salvaguarda ja melhor que o calculado: min mantem o original
b = bytearray(1600)
b[0x234] = 5
b[0x235] = 0
b[0x273] = 1
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 5
r = scs(bytes(b), tab)
for i in range(5):
    assert r[0x54 + i] == 5

# Nivel alto (21): min(max(n,1),21) limita em 21 -> tac0[fighter][21] = 0
b = bytearray(1600)
b[0x234] = 21
b[0x235] = 0
b[0x273] = 1
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x52] == 0

# Nivel 0: min(max(n,1),21) vira 1 -> tac0[fighter][1] = 20
b = bytearray(1600)
b[0x234] = 0
b[0x235] = 0
b[0x273] = 1
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x52] == 20

# Salvaguarda nivel alto (40): min(max(n,1),40) limita em 40 -> salva[war][i][40] = max(0, 14 - i//2)
b = bytearray(1600)
b[0x234] = 40
b[0x235] = 0
b[0x273] = 1
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x54 + 0] == 14
assert r[0x54 + 1] == 14
assert r[0x54 + 2] == 13
assert r[0x54 + 3] == 13
assert r[0x54 + 4] == 12

# Mage: tac0 diferente (20 - i//2), nivel 5 -> 20 - 2 = 18
b = bytearray(1600)
b[0x234] = 5
b[0x235] = 0
b[0x273] = 2
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x52] == 18

# Thief: tac0 diferente (20 - i//3), nivel 5 -> 20 - 1 = 19
b = bytearray(1600)
b[0x234] = 5
b[0x235] = 0
b[0x273] = 4
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x52] == 19

# Cleric: tac0 como mage, nivel 5 -> 18
b = bytearray(1600)
b[0x234] = 5
b[0x235] = 0
b[0x273] = 3
b[0x52] = 20
for i in range(5):
    b[0x54 + i] = 20
r = scs(bytes(b), tab)
assert r[0x52] == 18

print("CERTO")
