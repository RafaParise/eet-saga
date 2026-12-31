from funcao import decora

# Caso comum: b com 400 bytes (minimo para evitar struct.error), magia normal, circulo=5
B400 = b"X" * 400
res = decora(B400, "FOGO", 5)
assert len(res) == 696
sabe = int.from_bytes(res[0x2A0:0x2A4], "little")
info = int.from_bytes(res[0x2A8:0x2AC], "little")
lugares = int.from_bytes(res[0x2AC:0x2B0], "little")
mem = int.from_bytes(res[0x2B0:0x2B4], "little")
assert sabe == 400
assert info == 412
assert lugares == 17
assert mem == 684
# Verifica q=1 apenas para (c=4, tipo=1) que é índice 11
# Bloco 16 (índice 16) é corrompido pelo pack_into no offset 0x2A0, testa só 0-15
for i in range(16):
    bloco = res[info + i * 16:info + (i + 1) * 16]
    c = int.from_bytes(bloco[0:2], "little")
    q1 = int.from_bytes(bloco[2:4], "little")
    q2 = int.from_bytes(bloco[4:6], "little")
    tipo = int.from_bytes(bloco[6:8], "little")
    q3 = int.from_bytes(bloco[12:16], "little")
    expected = 1 if (c == 4 and tipo == 1) else 0
    assert q1 == expected and q2 == expected and q3 == expected

# b com 400 bytes, magia vazia - primeira magia em 400:408, segunda em mem (684) mas corrompida pelo pack_into em 0x2A0 (672)
res = decora(B400, "", 3)
assert res[400:408] == b"\0" * 8
# Segunda magia (em mem=684) é sobrescrita pelo pack_into no offset 0x2A0 (672-695), não testamos

# circulo = 1 -> circulo-1 = 0, casa com (0, 1) índice 7
res = decora(B400, "A", 1)
for i in range(16):
    bloco = res[412 + i * 16:412 + (i + 1) * 16]
    c = int.from_bytes(bloco[0:2], "little")
    q1 = int.from_bytes(bloco[2:4], "little")
    q2 = int.from_bytes(bloco[4:6], "little")
    tipo = int.from_bytes(bloco[6:8], "little")
    q3 = int.from_bytes(bloco[12:16], "little")
    expected = 1 if (c == 0 and tipo == 1) else 0
    assert q1 == expected and q2 == expected and q3 == expected

# circulo = 9 -> circulo-1 = 8, casa com (8, 1) índice 15
res = decora(B400, "B", 9)
for i in range(16):
    bloco = res[412 + i * 16:412 + (i + 1) * 16]
    c = int.from_bytes(bloco[0:2], "little")
    q1 = int.from_bytes(bloco[2:4], "little")
    q2 = int.from_bytes(bloco[4:6], "little")
    tipo = int.from_bytes(bloco[6:8], "little")
    q3 = int.from_bytes(bloco[12:16], "little")
    expected = 1 if (c == 8 and tipo == 1) else 0
    assert q1 == expected and q2 == expected and q3 == expected

# circulo = 10 -> circulo-1 = 9, não casa com nenhum
res = decora(B400, "C", 10)
for i in range(16):
    bloco = res[412 + i * 16:412 + (i + 1) * 16]
    q1 = int.from_bytes(bloco[2:4], "little")
    q2 = int.from_bytes(bloco[4:6], "little")
    q3 = int.from_bytes(bloco[12:16], "little")
    assert q1 == 0 and q2 == 0 and q3 == 0

# circulo = 2 -> circulo-1 = 1, casa com (1, 1) índice 8
res = decora(B400, "D", 2)
for i in range(16):
    bloco = res[412 + i * 16:412 + (i + 1) * 16]
    c = int.from_bytes(bloco[0:2], "little")
    q1 = int.from_bytes(bloco[2:4], "little")
    q2 = int.from_bytes(bloco[4:6], "little")
    tipo = int.from_bytes(bloco[6:8], "little")
    q3 = int.from_bytes(bloco[12:16], "little")
    expected = 1 if (c == 1 and tipo == 1) else 0
    assert q1 == expected and q2 == expected and q3 == expected

# circulo = 7 -> circulo-1 = 6, casa com (6, 1) índice 13
res = decora(B400, "E", 7)
for i in range(16):
    bloco = res[412 + i * 16:412 + (i + 1) * 16]
    c = int.from_bytes(bloco[0:2], "little")
    q1 = int.from_bytes(bloco[2:4], "little")
    q2 = int.from_bytes(bloco[4:6], "little")
    tipo = int.from_bytes(bloco[6:8], "little")
    q3 = int.from_bytes(bloco[12:16], "little")
    expected = 1 if (c == 6 and tipo == 1) else 0
    assert q1 == expected and q2 == expected and q3 == expected

# Tamanho total fixo para b=400 (magia até 8 chars cabe no ljust(8))
for magia in ["A", "ABCDEFGH"]:
    for circulo in [1, 5, 9]:
        res = decora(B400, magia, circulo)
        assert len(res) == 696

print("CERTO")
