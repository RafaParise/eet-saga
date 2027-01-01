from funcao import bloco

# Caso comum: dados válidos com criaturas
d = bytearray(400)
d[0xC0:0xC4] = (200).to_bytes(4, "little")  # z = 200
d[200+0x98:200+0x9A] = (2).to_bytes(2, "little")  # k = 2
d[200+0xA4:200+0xAC] = (1).to_bytes(2, "little") * 4  # mx=1, liga=1, dia=1, noite=1
d[200+0x48:200+0x50] = b"GOBLIN\0\0"  # criatura 1
d[200+0x50:200+0x58] = b"ORC\0\0\0\0\0"  # criatura 2
assert bloco(d) == (200, ["goblin", "orc"])

# Dados muito curtos (< 0x11C)
assert bloco(bytearray(283)) is None

# Limite: len(d) == 0x11C (284) - z=0 porque não há espaço para z+0xB8
d = bytearray(284)
d[0xC0:0xC4] = (100).to_bytes(4, "little")
assert bloco(d) is None

# z = 0
d = bytearray(400)
d[0xC0:0xC4] = (0).to_bytes(4, "little")
assert bloco(d) is None

# z + 0xB8 > len(d) (um a mais que o limite)
d = bytearray(384)  # z=200, z+0xB8=384, len=384 -> OK
d[0xC0:0xC4] = (200).to_bytes(4, "little")
d[200+0x98:200+0x9A] = (1).to_bytes(2, "little")
d[200+0xA4:200+0xAC] = (1).to_bytes(2, "little") * 4
d[200+0x48:200+0x50] = b"GOBLIN\0\0"
assert bloco(d) == (200, ["goblin"])

d = bytearray(383)  # z=200, z+0xB8=384 > 383 -> None
d[0xC0:0xC4] = (200).to_bytes(4, "little")
d[200+0x98:200+0x9A] = (1).to_bytes(2, "little")
d[200+0xA4:200+0xAC] = (1).to_bytes(2, "little") * 4
d[200+0x48:200+0x50] = b"GOBLIN\0\0"
assert bloco(d) is None

# k = 0 -> lista vazia -> None
d = bytearray(400)
d[0xC0:0xC4] = (200).to_bytes(4, "little")
d[200+0x98:200+0x9A] = (0).to_bytes(2, "little")
d[200+0xA4:200+0xAC] = (1).to_bytes(2, "little") * 4
assert bloco(d) is None

# k > 0 mas nomes vazios -> cr vazio -> None
d = bytearray(400)
d[0xC0:0xC4] = (200).to_bytes(4, "little")
d[200+0x98:200+0x9A] = (2).to_bytes(2, "little")
d[200+0xA4:200+0xAC] = (1).to_bytes(2, "little") * 4
d[200+0x48:200+0x58] = b"\0" * 16
assert bloco(d) is None

# mx = 0 -> None
d = bytearray(400)
d[0xC0:0xC4] = (200).to_bytes(4, "little")
d[200+0x98:200+0x9A] = (1).to_bytes(2, "little")
d[200+0xA4:200+0xAC] = (0).to_bytes(2, "little") + (1).to_bytes(2, "little") * 3
d[200+0x48:200+0x50] = b"GOBLIN\0\0"
assert bloco(d) is None

# liga = 0 -> None
d = bytearray(400)
d[0xC0:0xC4] = (200).to_bytes(4, "little")
d[200+0x98:200+0x9A] = (1).to_bytes(2, "little")
d[200+0xA4:200+0xAC] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little") * 2
d[200+0x48:200+0x50] = b"GOBLIN\0\0"
assert bloco(d) is None

# dia = 0 e noite = 0 -> None
d = bytearray(400)
d[0xC0:0xC4] = (200).to_bytes(4, "little")
d[200+0x98:200+0x9A] = (1).to_bytes(2, "little")
d[200+0xA4:200+0xAC] = (1).to_bytes(2, "little") * 2 + (0).to_bytes(2, "little") * 2
d[200+0x48:200+0x50] = b"GOBLIN\0\0"
assert bloco(d) is None

# dia = 1, noite = 0 -> OK
d = bytearray(400)
d[0xC0:0xC4] = (200).to_bytes(4, "little")
d[200+0x98:200+0x9A] = (1).to_bytes(2, "little")
d[200+0xA4:200+0xAC] = (1).to_bytes(2, "little") * 2 + (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d[200+0x48:200+0x50] = b"GOBLIN\0\0"
assert bloco(d) == (200, ["goblin"])

# dia = 0, noite = 1 -> OK
d = bytearray(400)
d[0xC0:0xC4] = (200).to_bytes(4, "little")
d[200+0x98:200+0x9A] = (1).to_bytes(2, "little")
d[200+0xA4:200+0xAC] = (1).to_bytes(2, "little") * 2 + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
d[200+0x48:200+0x50] = b"GOBLIN\0\0"
assert bloco(d) == (200, ["goblin"])

# k = 10 (limite do min)
d = bytearray(400)
d[0xC0:0xC4] = (200).to_bytes(4, "little")
d[200+0x98:200+0x9A] = (10).to_bytes(2, "little")
d[200+0xA4:200+0xAC] = (1).to_bytes(2, "little") * 4
for i in range(10):
    d[200+0x48+8*i:200+0x50+8*i] = f"C{i}\0\0\0\0\0\0".encode()
assert bloco(d) == (200, [f"c{i}" for i in range(10)])

# k = 11 (deve ler só 10)
d = bytearray(400)
d[0xC0:0xC4] = (200).to_bytes(4, "little")
d[200+0x98:200+0x9A] = (11).to_bytes(2, "little")
d[200+0xA4:200+0xAC] = (1).to_bytes(2, "little") * 4
for i in range(11):
    d[200+0x48+8*i:200+0x50+8*i] = f"C{i}\0\0\0\0\0\0".encode()
assert bloco(d) == (200, [f"c{i}" for i in range(10)])

print("CERTO")
