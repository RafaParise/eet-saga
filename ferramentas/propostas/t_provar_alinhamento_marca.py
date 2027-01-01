from funcao import marca, struct

# Caso comum: entrada válida com 139 no offset correto (tamanho 60, o=12)
base = bytearray(60)
base[12:14] = (139).to_bytes(2, "little")
base[16:20] = (42).to_bytes(4, "little")
out = marca(bytes(base))
assert out[12:14] == (206).to_bytes(2, "little")
assert out[16:20] == (-1).to_bytes(4, "little", signed=True)
assert out[20:24] == (0).to_bytes(4, "little")
assert out[24] == 0
assert out[26:30] == (300).to_bytes(4, "little")
assert out[32:38] == b"UVAL42"

# Limite inferior: exatamente 48 bytes (o=0)
base48 = bytearray(48)
base48[0:2] = (139).to_bytes(2, "little")
base48[4:8] = (7).to_bytes(4, "little")
out48 = marca(bytes(base48))
assert out48[0:2] == (206).to_bytes(2, "little")
assert out48[4:8] == (-1).to_bytes(4, "little", signed=True)
assert out48[8:12] == (0).to_bytes(4, "little")
assert out48[12] == 0
assert out48[14:18] == (300).to_bytes(4, "little")
assert out48[20:25] == b"UVAL7"

# Tamanho intermediário: 50 bytes (o=2)
base50 = bytearray(50)
base50[2:4] = (139).to_bytes(2, "little")
base50[6:10] = (999).to_bytes(4, "little")
out50 = marca(bytes(base50))
assert out50[2:4] == (206).to_bytes(2, "little")
assert out50[6:10] == (-1).to_bytes(4, "little", signed=True)
assert out50[10:14] == (0).to_bytes(4, "little")
assert out50[14] == 0
assert out50[16:20] == (300).to_bytes(4, "little")
assert out50[22:29] == b"UVAL999"

# Valor s = 0
base_zero = bytearray(55)
base_zero[7:9] = (139).to_bytes(2, "little")
base_zero[11:15] = (0).to_bytes(4, "little")
out_zero = marca(bytes(base_zero))
assert out_zero[7:9] == (206).to_bytes(2, "little")
assert out_zero[27:32] == b"UVAL0"

# Valor s grande (próximo ao limite de 32 bits)
base_max = bytearray(52)
base_max[4:6] = (139).to_bytes(2, "little")
base_max[8:12] = (0x7FFFFFFF).to_bytes(4, "little")
out_max = marca(bytes(base_max))
assert out_max[4:6] == (206).to_bytes(2, "little")
assert out_max[24:38] == b"UVAL2147483647"

# Entrada vazia: struct.error (offset negativo)
falhou = False
try:
    marca(b"")
except struct.error:
    falhou = True
assert falhou

# Entrada menor que 48 bytes: struct.error
falhou = False
try:
    marca(b"abc")
except struct.error:
    falhou = True
assert falhou

# Entrada de 47 bytes: struct.error (offset -1)
falhou = False
try:
    marca(bytes(47))
except struct.error:
    falhou = True
assert falhou

print("CERTO")
