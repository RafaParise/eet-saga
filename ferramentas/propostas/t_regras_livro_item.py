from funcao import item, struct

def u32(v): return v.to_bytes(4, "little")
def u16(v): return v.to_bytes(2, "little")
def i16(v): return v.to_bytes(2, "little", signed=True)

# Caso comum: item com habilidade e efeitos
b = bytearray(500)
b[0x4C:0x50] = u32(10)          # peso
b[0x64:0x6A] = u32(0x80) + u16(1)  # oa=0x80, na=1
b[0x6A:0x6E] = u32(0xC0)        # oe=0xC0
# Habilidade em 0x80
b[0x80+0x12:0x80+0x14] = u16(5)   # velocidade
b[0x80+0x16] = 6                  # lados
b[0x80+0x18] = 2                  # dados
b[0x80+0x1A:0x80+0x1C] = i16(3)   # bônus
# Efeito 0: op=0, tipo=1 (impacto), valor=4
b[0xC0:0xC0+8] = u16(0) + u16(0) + (4).to_bytes(4, "little", signed=True) + u32(1)
# Efeito 1: op=0, tipo=4 (perfuração), valor=5
b[0xC0+48:0xC0+56] = u16(0) + u16(0) + (5).to_bytes(4, "little", signed=True) + u32(4)
# Efeito 2: op=0, tipo=8 (corte), valor=6
b[0xC0+96:0xC0+104] = u16(0) + u16(0) + (6).to_bytes(4, "little", signed=True) + u32(8)
# Efeito 3: op=1, tipo=1 (tiros), valor=3
b[0xC0+144:0xC0+152] = u16(1) + u16(0) + (3).to_bytes(4, "little", signed=True) + u32(1)
# Efeito 4: op=0, tipo=16 (classe), valor=2
b[0xC0+192:0xC0+200] = u16(0) + u16(0) + (2).to_bytes(4, "little", signed=True) + u32(16)
# Efeito 5: op=0, tipo=0 (escudo), valor=1
b[0xC0+240:0xC0+248] = u16(0) + u16(0) + (1).to_bytes(4, "little", signed=True) + u32(0)
# Efeito 6: op=0, tipo=99 (outra), valor=7
b[0xC0+288:0xC0+296] = u16(0) + u16(0) + (7).to_bytes(4, "little", signed=True) + u32(99)
r = item(bytes(b))
assert r["peso"] == 10
assert r["velocidade"] == 5
assert r["lados"] == 6
assert r["dados"] == 2
assert r["bônus"] == 3
assert r["impacto"] == 4
assert r["perfuração"] == 5
assert r["corte"] == 6
assert r["tiros"] == 3
assert r["classe"] == 2
assert r["escudo"] == 1
assert r["outra"] == 7

# Sem habilidade (na=0)
b2 = bytearray(500)
b2[0x4C:0x50] = u32(5)
b2[0x64:0x6A] = u32(0x80) + u16(0)  # na=0
b2[0x6A:0x6E] = u32(0xC0)
b2[0xC0:0xC0+8] = u16(0) + u16(0) + (8).to_bytes(4, "little", signed=True) + u32(1)
r2 = item(bytes(b2))
assert r2["peso"] == 5
assert "velocidade" not in r2
assert r2["impacto"] == 8

# Sem efeitos (oe aponta pro fim)
b3 = bytearray(500)
b3[0x4C:0x50] = u32(7)
b3[0x64:0x6A] = u32(0x80) + u16(1)
b3[0x6A:0x6E] = u32(500)  # oe = len(b) -> loop zero
b3[0x80+0x12:0x80+0x14] = u16(4)
b3[0x80+0x16] = 8
b3[0x80+0x18] = 1
b3[0x80+0x1A:0x80+0x1C] = i16(0)
r3 = item(bytes(b3))
assert r3["peso"] == 7
assert r3["velocidade"] == 4
assert r3["tiros"] == 1  # default

# Limites: tipo exato 1, 4, 8, 16, 0 e fora
b4 = bytearray(500)
b4[0x4C:0x50] = u32(1)
b4[0x64:0x6A] = u32(0x80) + u16(0)
b4[0x6A:0x6E] = u32(0xC0)
# tipo=1 (impacto)
b4[0xC0:0xC0+8] = u16(0) + u16(0) + (10).to_bytes(4, "little", signed=True) + u32(1)
# tipo=4 (perfuração)
b4[0xC0+48:0xC0+56] = u16(0) + u16(0) + (20).to_bytes(4, "little", signed=True) + u32(4)
# tipo=8 (corte)
b4[0xC0+96:0xC0+104] = u16(0) + u16(0) + (30).to_bytes(4, "little", signed=True) + u32(8)
# tipo=16 (classe)
b4[0xC0+144:0xC0+152] = u16(0) + u16(0) + (40).to_bytes(4, "little", signed=True) + u32(16)
# tipo=0 (escudo)
b4[0xC0+192:0xC0+200] = u16(0) + u16(0) + (50).to_bytes(4, "little", signed=True) + u32(0)
# tipo=99 (outra)
b4[0xC0+240:0xC0+248] = u16(0) + u16(0) + (60).to_bytes(4, "little", signed=True) + u32(99)
r4 = item(bytes(b4))
assert r4["impacto"] == 10
assert r4["perfuração"] == 20
assert r4["corte"] == 30
assert r4["classe"] == 40
assert r4["escudo"] == 50
assert r4["outra"] == 60

# op=1 tipo=1 define tiros (sobrescreve default)
b5 = bytearray(500)
b5[0x4C:0x50] = u32(2)
b5[0x64:0x6A] = u32(0x80) + u16(0)
b5[0x6A:0x6E] = u32(0xC0)
b5[0xC0:0xC0+8] = u16(1) + u16(0) + (9).to_bytes(4, "little", signed=True) + u32(1)
r5 = item(bytes(b5))
assert r5["tiros"] == 9

# op=0 tipo=1 NÃO mexe em tiros
b6 = bytearray(500)
b6[0x4C:0x50] = u32(3)
b6[0x64:0x6A] = u32(0x80) + u16(0)
b6[0x6A:0x6E] = u32(0xC0)
b6[0xC0:0xC0+8] = u16(0) + u16(0) + (99).to_bytes(4, "little", signed=True) + u32(1)
r6 = item(bytes(b6))
assert r6["tiros"] == 1
assert r6["impacto"] == 99

# Bytes curtos: struct.unpack_from levanta struct.error
try:
    item(b"curto")
    assert False, "esperava struct.error"
except struct.error:
    pass

print("CERTO")
