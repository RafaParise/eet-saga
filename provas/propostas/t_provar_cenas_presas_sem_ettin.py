from funcao import sem_ettin

def u32_le(x):
    return x.to_bytes(4, "little")

def u16_le(x):
    return x.to_bytes(2, "little")

def build_are(entries, entry_offset=0x1000):
    header_size = max(0x1000, entry_offset + 8)
    header = bytearray(header_size)
    header[0x54:0x58] = u32_le(entry_offset)
    header[0x58:0x5A] = u16_le(len(entries))
    data = bytearray(header)
    for i, (name, val40) in enumerate(entries):
        off = entry_offset + i * 0x110
        if off + 0x110 > len(data):
            data.extend(b"\0" * (off + 0x110 - len(data)))
        data[off:off+0x110] = b"\0" * 0x110
        data[off+0x80:off+0x88] = name.ljust(8, b"\0")[:8]
        data[off+0x40:off+0x44] = u32_le(val40)
    return bytes(data)

def read_u32(data, off):
    return int.from_bytes(data[off:off+4], "little")

# 1) Caso comum: 1 entrada, ettin achado, valor em 0x40 zera
are1 = build_are([(b"ohnettin", 0x12345678)])
out1 = sem_ettin(are1)
assert read_u32(out1, 0x1000+0x40) == 0

# 2) Múltiplas entradas, ettin na primeira
are2 = build_are([(b"ohnettin", 1), (b"outro", 2), (b"terceiro", 3)])
out2 = sem_ettin(are2)
assert read_u32(out2, 0x1000+0x40) == 0
assert read_u32(out2, 0x1000+0x110+0x40) == 2
assert read_u32(out2, 0x1000+2*0x110+0x40) == 3

# 3) Múltiplas entradas, ettin no meio
are3 = build_are([(b"aaa", 10), (b"ohnettin", 20), (b"bbb", 30)])
out3 = sem_ettin(are3)
assert read_u32(out3, 0x1000+0x40) == 10
assert read_u32(out3, 0x1000+0x110+0x40) == 0
assert read_u32(out3, 0x1000+2*0x110+0x40) == 30

# 4) Múltiplas entradas, ettin na última
are4 = build_are([(b"aaa", 1), (b"bbb", 2), (b"ohnettin", 3)])
out4 = sem_ettin(are4)
assert read_u32(out4, 0x1000+2*0x110+0x40) == 0

# 5) Nome exato "ohnettin" (8 bytes, sem null interno)
are5 = build_are([(b"ohnettin", 999)])
out5 = sem_ettin(are5)
assert read_u32(out5, 0x1000+0x40) == 0

# 6) Nome maiúsculo "OHNETTIN" (lowercase no teste)
are6 = build_are([(b"OHNETTIN", 888)])
out6 = sem_ettin(are6)
assert read_u32(out6, 0x1000+0x40) == 0

# 7) Nome com null no meio: "ohnettin\0lixo" -> split pega "ohnettin"
are7 = build_are([(b"ohnettin\0lixo", 777)])
out7 = sem_ettin(are7)
assert read_u32(out7, 0x1000+0x40) == 0

# 8) Limite: nome "ohnetti" (7 chars, um a menos) NÃO casa
are8 = build_are([(b"ohnetti", 1), (b"ohnettin", 2)])
out8 = sem_ettin(are8)
assert read_u32(out8, 0x1000+0x40) == 1
assert read_u32(out8, 0x1000+0x110+0x40) == 0

# 9) Limite: nome "xohnettin" (não começa com ohnettin) NÃO casa
are9 = build_are([(b"xohnettin", 1), (b"ohnettin", 2)])
out9 = sem_ettin(are9)
assert read_u32(out9, 0x1000+0x40) == 1
assert read_u32(out9, 0x1000+0x110+0x40) == 0

# 10) Entrada com valor 0 em 0x40 já (idempotência)
are10 = build_are([(b"ohnettin", 0)])
out10 = sem_ettin(are10)
assert read_u32(out10, 0x1000+0x40) == 0

# 11) Offset de entradas não padrão (entry_offset diferente)
are11 = build_are([(b"ohnettin", 555)], entry_offset=0x2000)
out11 = sem_ettin(are11)
assert read_u32(out11, 0x2000+0x40) == 0

print("CERTO")
