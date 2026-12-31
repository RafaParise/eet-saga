from funcao import baus

def u32(v): return v.to_bytes(4, "little")
def u16(v): return v.to_bytes(2, "little")
def nome32(s): return s.encode("latin1")[:32].ljust(32, b"\0")
def item8(s): return s.encode("latin1")[:8].ljust(8, b"\0")

# Caso comum: 1 baú, 1 item
b = bytearray(1024)
b[0x70:0x70+10] = u32(0x100) + u16(1) + u16(1) + u32(0x300)  # oc, nc, ni, oi
b[0x100:0x120] = nome32("BAU_TESTE")
b[0x100+32:0x100+32+4] = u16(10) + u16(20)  # posição
b[0x100+0x40:0x100+0x40+8] = u32(0) + u32(1)  # de, n
b[0x300:0x308] = item8("ESPADA")
assert baus(bytes(b)) == [("BAU_TESTE", (10, 20), ["ESPADA"])]

# 2 baús, 3 itens no total
b = bytearray(1024)
b[0x70:0x70+10] = u32(0x100) + u16(2) + u16(3) + u32(0x300)
b[0x100:0x120] = nome32("BAU_UM")
b[0x100+32:0x100+32+4] = u16(5) + u16(5)
b[0x100+0x40:0x100+0x40+8] = u32(0) + u32(2)
b[0x100+192:0x100+192+32] = nome32("BAU_DOIS")
b[0x100+192+32:0x100+192+32+4] = u16(15) + u16(25)
b[0x100+192+0x40:0x100+192+0x40+8] = u32(2) + u32(1)
b[0x300:0x308] = item8("ESPADA")
b[0x300+20:0x300+28] = item8("POCAO")
b[0x300+40:0x300+48] = item8("ARCO")
assert baus(bytes(b)) == [("BAU_UM", (5, 5), ["ESPADA", "POCAO"]), ("BAU_DOIS", (15, 25), ["ARCO"])]

# Lista vazia de baús (nc=0)
b = bytearray(1024)
b[0x70:0x70+10] = u32(0x100) + u16(0) + u16(1) + u32(0x300)
b[0x300:0x308] = item8("ITEM")
assert baus(bytes(b)) == []

# Lista vazia de itens (ni=0)
b = bytearray(1024)
b[0x70:0x70+10] = u32(0x100) + u16(1) + u16(0) + u32(0x300)
b[0x100:0x120] = nome32("BAU_VAZIO")
b[0x100+32:0x100+32+4] = u16(1) + u16(1)
b[0x100+0x40:0x100+0x40+8] = u32(0) + u32(0)
assert baus(bytes(b)) == [("BAU_VAZIO", (1, 1), [])]

# Item com nome vazio (filtro if i remove)
b = bytearray(1024)
b[0x70:0x70+10] = u32(0x100) + u16(1) + u16(2) + u32(0x300)
b[0x100:0x120] = nome32("BAU_FILTRO")
b[0x100+32:0x100+32+4] = u16(0) + u16(0)
b[0x100+0x40:0x100+0x40+8] = u32(0) + u32(2)
b[0x300:0x308] = b"\0" * 8  # item vazio
b[0x300+20:0x300+28] = item8("VALIDO")
assert baus(bytes(b)) == [("BAU_FILTRO", (0, 0), ["VALIDO"])]

# Limite: de=0, n=1 (exato)
b = bytearray(1024)
b[0x70:0x70+10] = u32(0x100) + u16(1) + u16(1) + u32(0x300)
b[0x100:0x120] = nome32("BAU_LIMITE")
b[0x100+32:0x100+32+4] = u16(100) + u16(200)
b[0x100+0x40:0x100+0x40+8] = u32(0) + u32(1)
b[0x300:0x308] = item8("ITEM")
assert baus(bytes(b)) == [("BAU_LIMITE", (100, 200), ["ITEM"])]

# Limite: de=ni-1, n=1 (último item)
b = bytearray(1024)
b[0x70:0x70+10] = u32(0x100) + u16(1) + u16(3) + u32(0x300)
b[0x100:0x120] = nome32("BAU_ULTIMO")
b[0x100+32:0x100+32+4] = u16(7) + u16(8)
b[0x100+0x40:0x100+0x40+8] = u32(2) + u32(1)
b[0x300:0x308] = item8("ITEM1")
b[0x300+20:0x300+28] = item8("ITEM2")
b[0x300+40:0x300+48] = item8("ITEM3")
assert baus(bytes(b)) == [("BAU_ULTIMO", (7, 8), ["ITEM3"])]

# Nome do baú com 32 chars (sem null no meio)
b = bytearray(1024)
b[0x70:0x70+10] = u32(0x100) + u16(1) + u16(1) + u32(0x300)
b[0x100:0x120] = b"B" * 32
b[0x100+32:0x100+32+4] = u16(0) + u16(0)
b[0x100+0x40:0x100+0x40+8] = u32(0) + u32(0)
assert baus(bytes(b)) == [("B" * 32, (0, 0), [])]

# Posição com valores máximos de uint16 (65535)
b = bytearray(1024)
b[0x70:0x70+10] = u32(0x100) + u16(1) + u16(1) + u32(0x300)
b[0x100:0x120] = nome32("BAU_MAX")
b[0x100+32:0x100+32+4] = u16(65535) + u16(65535)
b[0x100+0x40:0x100+0x40+8] = u32(0) + u32(1)
b[0x300:0x308] = item8("ITEM")
assert baus(bytes(b)) == [("BAU_MAX", (65535, 65535), ["ITEM"])]

print("CERTO")
