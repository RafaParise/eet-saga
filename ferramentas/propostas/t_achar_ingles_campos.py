from funcao import campos

# Caso comum: ext desconhecida -> conjunto vazio
assert campos(b"", "xyz") == set()
assert campos(b"\x00" * 100, "xyz") == set()

# ext == "dlg": tab(u(12), u(8), 16, 0) + loop u(16)
# u(8)=2 (count), u(12)=100 (offset), u(16)=0 (sem loop)
d = b"\x00" * 8 + (2).to_bytes(4, "little") + (100).to_bytes(4, "little") + (0).to_bytes(4, "little") + (200).to_bytes(4, "little")
d += b"\x00" * (100 - len(d))
d += (11).to_bytes(4, "little") + b"\x00" * 12
d += (22).to_bytes(4, "little") + b"\x00" * 12
assert campos(d, "dlg") == {11, 22}

# dlg: u(16)=1, p=u(20)+32*0, bit 1 e 16 set (17) -> add u(p+4) e u(p+8)
d = b"\x00" * 8 + (2).to_bytes(4, "little") + (100).to_bytes(4, "little") + (1).to_bytes(4, "little") + (200).to_bytes(4, "little")
d += b"\x00" * (100 - len(d))
d += (11).to_bytes(4, "little") + b"\x00" * 12
d += (22).to_bytes(4, "little") + b"\x00" * 12
# p=200, u(p)=17 (bit 1 e 16), u(p+4)=111, u(p+8)=222
d += b"\x00" * (200 - len(d)) + (17).to_bytes(4, "little") + (111).to_bytes(4, "little") + (222).to_bytes(4, "little") + b"\x00" * 24
assert campos(d, "dlg") == {11, 22, 111, 222}

# dlg: bit 1 nao set, bit 16 set (16)
d = b"\x00" * 8 + (2).to_bytes(4, "little") + (100).to_bytes(4, "little") + (1).to_bytes(4, "little") + (200).to_bytes(4, "little")
d += b"\x00" * (100 - len(d))
d += (11).to_bytes(4, "little") + b"\x00" * 12
d += (22).to_bytes(4, "little") + b"\x00" * 12
d += b"\x00" * (200 - len(d)) + (16).to_bytes(4, "little") + (111).to_bytes(4, "little") + (222).to_bytes(4, "little") + b"\x00" * 24
assert campos(d, "dlg") == {11, 22, 222}

# dlg: p+32 > len(d) -> nao adiciona
d = b"\x00" * 8 + (2).to_bytes(4, "little") + (100).to_bytes(4, "little") + (1).to_bytes(4, "little") + (200).to_bytes(4, "little")
d += b"\x00" * (100 - len(d))
d += (11).to_bytes(4, "little") + b"\x00" * 12
d += (22).to_bytes(4, "little") + b"\x00" * 12
# p=200 mas dados so vao ate 150
assert campos(d, "dlg") == {11, 22}

# dlg: u(12) >= len(d) -> tab nao entra
d = b"\x00" * 20
assert campos(d, "dlg") == set()

# ext == "cre": u(8), u(12), range(0xA4, 0x234, 4)
d = b"\x00" * 8 + (10).to_bytes(4, "little") + (20).to_bytes(4, "little") + b"\x00" * (0xA4 - 16)
for x in range(0xA4, 0x234, 4):
    d += (x).to_bytes(4, "little")
assert campos(d, "cre") == {10, 20, *range(0xA4, 0x234, 4)}

# cre: dados curtos -> u(8) e u(12) leem 0, range retorna 0xFFFFFFFF
d = b"\x00" * 20
assert campos(d, "cre") == {0, 0xFFFFFFFF}

# ext in ("itm", "spl"): u(8), u(12), u(0x50), u(0x54) + loop OPS
# u(0x6A) = offset of first entry (0x70 = 112)
# Each entry is 48 bytes: OPS at p (2 bytes), u(p+4) at p+4
d = b"\x00" * 8 + (1).to_bytes(4, "little") + (2).to_bytes(4, "little") + b"\x00" * (0x50 - 16)
d += (3).to_bytes(4, "little") + (4).to_bytes(4, "little")
d += b"\x00" * (0x6A - 0x58) + (0x70).to_bytes(2, "little")
# Pad to 0x70
d += b"\x00" * (0x70 - len(d))
# Entry 1 at 0x70 (112): 48 bytes
d += (103).to_bytes(2, "little") + b"\x00" * 2 + (100).to_bytes(4, "little") + b"\x00" * 40
# Entry 2 at 0xA0 (160): 48 bytes
d += (139).to_bytes(2, "little") + b"\x00" * 2 + (200).to_bytes(4, "little") + b"\x00" * 40
# Need len(d) - 47 > 208 for loop to include p=208, so len > 255
d += b"\x00" * 50
assert campos(d, "itm") == {1, 2, 3, 4, 100, 200}
assert campos(d, "spl") == {1, 2, 3, 4, 100, 200}

# itm/spl: OPS nao bate -> nao adiciona u(p+4)
d = b"\x00" * 8 + (1).to_bytes(4, "little") + (2).to_bytes(4, "little") + b"\x00" * (0x50 - 16)
d += (3).to_bytes(4, "little") + (4).to_bytes(4, "little")
d += b"\x00" * (0x6A - 0x58) + (0x70).to_bytes(2, "little")
d += b"\x00" * (0x70 - len(d))
d += (999).to_bytes(2, "little") + b"\x00" * 2 + (999).to_bytes(4, "little") + b"\x00" * 40
d += b"\x00" * 50
assert campos(d, "itm") == {1, 2, 3, 4}

# itm/spl: u(0x6A) grande mas dados curtos -> loop nao roda
d = b"\x00" * 8 + (1).to_bytes(4, "little") + (2).to_bytes(4, "little") + b"\x00" * (0x50 - 16)
d += (3).to_bytes(4, "little") + (4).to_bytes(4, "little")
d += b"\x00" * (0x6A - 0x58) + (10).to_bytes(2, "little")
assert campos(d, "itm") == {1, 2, 3, 4}

# ext == "eff" and u(0x10) in OPS: add u(0x1C)
d = b"\x00" * 0x10 + (103).to_bytes(4, "little") + b"\x00" * (0x1C - 0x14) + (42).to_bytes(4, "little")
assert campos(d, "eff") == {42}

# eff: u(0x10) nao em OPS -> vazio
d = b"\x00" * 0x10 + (999).to_bytes(4, "little") + b"\x00" * (0x1C - 0x14) + (42).to_bytes(4, "little")
assert campos(d, "eff") == set()

# eff: dados curtos -> u(0x10) retorna 0xFFFFFFFF (nao em OPS)
d = b"\x00" * 20
assert campos(d, "eff") == set()

# ext == "sto": u(12) + tab(u(0x4C), u(0x50), 20, 8)
# tab reads from offset u(0x4C) = 10, entry size 20, offset 8 within entry = absolute offset 18
d = bytearray(200)
d[12:16] = (5).to_bytes(4, "little")
d[0x4C:0x50] = (10).to_bytes(4, "little")
d[0x50:0x54] = (1).to_bytes(4, "little")
d[18:22] = (99).to_bytes(4, "little")
assert campos(bytes(d), "sto") == {5, 99}

# sto: tab boundary o + tam*q <= len(d) + tam
# o=100, q=1, tam=20 -> 120 <= len+20, need len >= 100
d = bytearray(200)
d[12:16] = (5).to_bytes(4, "little")
d[0x4C:0x50] = (100).to_bytes(4, "little")
d[0x50:0x54] = (1).to_bytes(4, "little")
d[108:112] = (88).to_bytes(4, "little")  # offset 100 + 8 = 108
assert campos(bytes(d), "sto") == {5, 88}

# sto: o >= len(d) -> tab nao entra
d = bytearray(200)
d[12:16] = (5).to_bytes(4, "little")
d[0x4C:0x50] = (9999).to_bytes(4, "little")
d[0x50:0x54] = (1).to_bytes(4, "little")
assert campos(bytes(d), "sto") == {5}

# ext == "wmp": u(8) count, u(12) base, loop 184*k
# k=0: m=200, u(m+0x10)=u(216)=10, u(m+0x20)=u(232)=q=1, u(m+0x24)=u(236)=o=300
# tab reads from o=300, q=1, tam=240, offs 0x40, 0x44 -> u(364), u(368)
d = b"\x00" * 8 + (1).to_bytes(4, "little") + (200).to_bytes(4, "little")
d += b"\x00" * (200 - len(d))
d += b"\x00" * 0x10 + (10).to_bytes(4, "little")  # u(216)=10
d += b"\x00" * (0x20 - 0x14) + (1).to_bytes(4, "little")  # u(232)=q=1
d += (300).to_bytes(4, "little")  # u(236)=o=300
d += b"\x00" * (300 - len(d))
# Table data at 300: 240 bytes, offsets 0x40=64 and 0x44=68
d += b"\x00" * 0x40 + (20).to_bytes(4, "little") + (30).to_bytes(4, "little") + b"\x00" * (240 - 0x48)
assert campos(d, "wmp") == {10, 20, 30}

# wmp: count=0 -> vazio
d = b"\x00" * 8 + (0).to_bytes(4, "little") + (200).to_bytes(4, "little")
assert campos(d, "wmp") == set()

# wmp: m+0x24 >= len(d) -> tab nao entra
d = b"\x00" * 8 + (1).to_bytes(4, "little") + (200).to_bytes(4, "little")
d += b"\x00" * (200 - len(d)) + b"\x00" * 0x10 + (10).to_bytes(4, "little")
d += b"\x00" * (0x24 - 0x14) + (1).to_bytes(4, "little") + (1).to_bytes(4, "little")
# sem os 240 bytes da tab
assert campos(d, "wmp") == {10}

# ext == "are": 5 tabs + u(u(0xC0)+x) + tab
# Use o values that put tab reads beyond header area (ends at 203)
d = bytearray(600)
# Tab data first
# Tab 1: o=200, reads u(200+0x64)=u(300)
d[300:304] = (10).to_bytes(4, "little")
# Tab 2: o=250, reads u(250+0x84)=u(382)
d[382:386] = (20).to_bytes(4, "little")
# Tab 3: o=300, reads u(300+0xB8)=u(484)
d[484:488] = (30).to_bytes(4, "little")
# u(0xC0)+x: u(400+x) for x in 0x20..0x48 step 4
for x in range(0x20, 0x48, 4):
    d[400+x:400+x+4] = (x).to_bytes(4, "little")
# Tab 4: o=50, reads u(54)
d[54:58] = (50).to_bytes(4, "little")

# Header (written last)
d[0x5C:0x60] = (200).to_bytes(4, "little")   # u(0x5C)=200
d[0x5A:0x5C] = (1).to_bytes(2, "little")     # u(0x5A)=1
d[0x70:0x74] = (250).to_bytes(4, "little")   # u(0x70)=250
d[0x74:0x76] = (1).to_bytes(2, "little")     # u(0x74)=1
d[0xA8:0xAC] = (300).to_bytes(4, "little")   # u(0xA8)=300
d[0xA4:0xA8] = (1).to_bytes(4, "little")     # u(0xA4)=1
d[0xC0:0xC4] = (400).to_bytes(4, "little")   # u(0xC0)=400
d[0xC4:0xC8] = (50).to_bytes(4, "little")    # u(0xC4)=50
d[0xC8:0xCC] = (1).to_bytes(4, "little")     # u(0xC8)=1

expected_are = {10, 20, 30, *range(0x20, 0x48, 4), 50}
assert campos(bytes(d), "are") == expected_are

# are: u(0xC0) aponta fora -> u retorna 0xFFFFFFFF
d = b"\x00" * 0x5C + (10).to_bytes(4, "little") + b"\x00" * (0x5A - 0x60) + (1).to_bytes(2, "little")
d += b"\x00" * (0x70 - len(d)) + (20).to_bytes(4, "little") + b"\x00" * (0x74 - 0x74) + (1).to_bytes(2, "little")
d += b"\x00" * (0xA8 - len(d)) + (30).to_bytes(4, "little") + b"\x00" * (0xA4 - 0xAC) + (1).to_bytes(4, "little")
d += b"\x00" * (0xC0 - len(d)) + (9999).to_bytes(4, "little")  # u(0xC0) grande
d += b"\x00" * (0xC4 - len(d)) + (40).to_bytes(4, "little") + (1).to_bytes(4, "little")
assert 0xFFFFFFFF in campos(d, "are")

# are: tab boundary checks - all tabs o >= len -> nao entram, only u(0xC0)+x runs
d = b"\x00" * 0x5C + (9999).to_bytes(4, "little") + b"\x00" * (0x5A - 0x60) + (1).to_bytes(2, "little")
d += b"\x00" * (0x70 - len(d)) + (9999).to_bytes(4, "little") + b"\x00" * (0x74 - 0x74) + (1).to_bytes(2, "little")
d += b"\x00" * (0xA8 - len(d)) + (9999).to_bytes(4, "little") + b"\x00" * (0xA4 - 0xAC) + (1).to_bytes(4, "little")
d += b"\x00" * (0xC0 - len(d)) + (100).to_bytes(4, "little")
d += b"\x00" * (0xC4 - len(d)) + (9999).to_bytes(4, "little") + (1).to_bytes(4, "little")
# u(0xC0)=100, u(100+x) for x in 0x20..0x48 step 4 -> mostly 0, but u(168)=30 from u(0xA8) write
# Actually u(0xA8) is at offset 168, value 9999. u(100+68)=u(168)=9999.
# But we want 0xFFFFFFFF for out of bounds. Need u(0xC0) to point beyond buffer.
# Let's use u(0xC0)=9999 so all u(0xC0)+x are out of bounds -> 0xFFFFFFFF
d = b"\x00" * 0x5C + (9999).to_bytes(4, "little") + b"\x00" * (0x5A - 0x60) + (1).to_bytes(2, "little")
d += b"\x00" * (0x70 - len(d)) + (9999).to_bytes(4, "little") + b"\x00" * (0x74 - 0x74) + (1).to_bytes(2, "little")
d += b"\x00" * (0xA8 - len(d)) + (9999).to_bytes(4, "little") + b"\x00" * (0xA4 - 0xAC) + (1).to_bytes(4, "little")
d += b"\x00" * (0xC0 - len(d)) + (9999).to_bytes(4, "little")
d += b"\x00" * (0xC4 - len(d)) + (9999).to_bytes(4, "little") + (1).to_bytes(4, "little")
assert campos(d, "are") == {0xFFFFFFFF}

print("CERTO")
