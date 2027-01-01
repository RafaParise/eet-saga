from funcao import prazo

def p32(v, o, b):
    b[o:o+4] = v.to_bytes(4, "little")
def p16(v, o, b):
    b[o:o+2] = v.to_bytes(2, "little")

# Caso comum: 1 header (level 1), 2 efeitos, pega o maior duration
spl = bytearray(0x200)
p32(0x100, 0x64, spl); p16(1, 0x68, spl); p32(0x140, 0x6A, spl)
p16(1, 0x100 + 0x10, spl)
p16(2, 0x100 + 0x1E, spl); p16(0, 0x100 + 0x20, spl)
p32(100, 0x140 + 0xE, spl)
p32(200, 0x140 + 48 + 0xE, spl)
assert prazo(bytes(spl), 1) == 200

# Nível exato no header (limite inferior)
spl = bytearray(0x200)
p32(0x100, 0x64, spl); p16(1, 0x68, spl); p32(0x140, 0x6A, spl)
p16(5, 0x100 + 0x10, spl)
p16(1, 0x100 + 0x1E, spl); p16(0, 0x100 + 0x20, spl)
p32(300, 0x140 + 0xE, spl)
assert prazo(bytes(spl), 5) == 300

# Nível um a menos que o header -> ValueError (lista vazia no max)
# sem forma para o nível a prova cai com ValueError, à vista
spl = bytearray(0x200)
p32(0x100, 0x64, spl); p16(1, 0x68, spl); p32(0x140, 0x6A, spl)
p16(5, 0x100 + 0x10, spl)
p16(1, 0x100 + 0x1E, spl); p16(0, 0x100 + 0x20, spl)
p32(300, 0x140 + 0xE, spl)
try:
    r = prazo(bytes(spl), 4)
except ValueError:
    r = "ValueError"
assert r == "ValueError"

# Nível um a mais que o header (limite superior)
spl = bytearray(0x200)
p32(0x100, 0x64, spl); p16(1, 0x68, spl); p32(0x140, 0x6A, spl)
p16(5, 0x100 + 0x10, spl)
p16(1, 0x100 + 0x1E, spl); p16(0, 0x100 + 0x20, spl)
p32(300, 0x140 + 0xE, spl)
assert prazo(bytes(spl), 6) == 300

# 2 headers: level 1 e level 3, nivel=2 -> pega level 1 (max <= 2)
spl = bytearray(0x200)
p32(0x100, 0x64, spl); p16(2, 0x68, spl); p32(0x140, 0x6A, spl)
p16(1, 0x100 + 0x10, spl)
p16(1, 0x100 + 0x1E, spl); p16(0, 0x100 + 0x20, spl)
p32(100, 0x140 + 0xE, spl)
p16(3, 0x100 + 40 + 0x10, spl)
p16(1, 0x100 + 40 + 0x1E, spl); p16(1, 0x100 + 40 + 0x20, spl)
p32(500, 0x140 + 48 + 0xE, spl)
assert prazo(bytes(spl), 2) == 100

# 2 headers: level 1 e level 3, nivel=3 -> pega level 3 (max <= 3)
spl = bytearray(0x200)
p32(0x100, 0x64, spl); p16(2, 0x68, spl); p32(0x140, 0x6A, spl)
p16(1, 0x100 + 0x10, spl)
p16(1, 0x100 + 0x1E, spl); p16(0, 0x100 + 0x20, spl)
p32(100, 0x140 + 0xE, spl)
p16(3, 0x100 + 40 + 0x10, spl)
p16(1, 0x100 + 40 + 0x1E, spl); p16(1, 0x100 + 40 + 0x20, spl)
p32(500, 0x140 + 48 + 0xE, spl)
assert prazo(bytes(spl), 3) == 500

# Múltiplos efeitos no header escolhido: pega o maior duration
spl = bytearray(0x200)
p32(0x100, 0x64, spl); p16(1, 0x68, spl); p32(0x140, 0x6A, spl)
p16(1, 0x100 + 0x10, spl)
p16(3, 0x100 + 0x1E, spl); p16(0, 0x100 + 0x20, spl)
p32(50, 0x140 + 0xE, spl)
p32(400, 0x140 + 48 + 0xE, spl)
p32(200, 0x140 + 96 + 0xE, spl)
assert prazo(bytes(spl), 1) == 400

# j > 0: começa do efeito j, não do 0
spl = bytearray(0x200)
p32(0x100, 0x64, spl); p16(1, 0x68, spl); p32(0x140, 0x6A, spl)
p16(1, 0x100 + 0x10, spl)
p16(2, 0x100 + 0x1E, spl); p16(1, 0x100 + 0x20, spl)
p32(999, 0x140 + 0xE, spl)
p32(150, 0x140 + 48 + 0xE, spl)
p32(250, 0x140 + 96 + 0xE, spl)
assert prazo(bytes(spl), 1) == 250

# n=0 (sem efeitos no header escolhido) -> ValueError no max
# sem forma para o nível a prova cai com ValueError, à vista
spl = bytearray(0x200)
p32(0x100, 0x64, spl); p16(1, 0x68, spl); p32(0x140, 0x6A, spl)
p16(1, 0x100 + 0x10, spl)
p16(0, 0x100 + 0x1E, spl); p16(0, 0x100 + 0x20, spl)
try:
    r = prazo(bytes(spl), 1)
except ValueError:
    r = "ValueError"
assert r == "ValueError"

# nh=0 (sem headers) -> ValueError no max
# sem forma para o nível a prova cai com ValueError, à vista
spl = bytearray(0x200)
p32(0x100, 0x64, spl); p16(0, 0x68, spl); p32(0x140, 0x6A, spl)
try:
    r = prazo(bytes(spl), 1)
except ValueError:
    r = "ValueError"
assert r == "ValueError"

print("CERTO")
