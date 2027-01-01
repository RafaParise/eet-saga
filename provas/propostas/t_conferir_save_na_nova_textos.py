from funcao import textos

# Caso comum: 3 textos, misto f&1=1 e f&1=0
# n=3, o=100
# Entry 0: f=1, q=0, t=5 -> "first" em o+0
# Entry 1: f=0, q=5, t=6 -> "" (f&1=0)
# Entry 2: f=3, q=11, t=5 -> "third" em o+11
buf = bytearray(100 + 16)
buf[10:14] = (3).to_bytes(4, "little")   # n
buf[14:18] = (100).to_bytes(4, "little") # o
# Entry 0 at offset 18
buf[18:20] = (1).to_bytes(2, "little")   # f=1
buf[20:28] = b"\x00" * 8                  # _s
buf[28:32] = (0).to_bytes(4, "little")   # _v
buf[32:36] = (0).to_bytes(4, "little")   # _t
buf[36:40] = (0).to_bytes(4, "little")   # q=0
buf[40:44] = (5).to_bytes(4, "little")   # t=5
# Entry 1 at offset 44
buf[44:46] = (0).to_bytes(2, "little")   # f=0
buf[46:54] = b"\x00" * 8
buf[54:58] = (0).to_bytes(4, "little")
buf[58:62] = (0).to_bytes(4, "little")
buf[62:66] = (5).to_bytes(4, "little")   # q=5
buf[66:70] = (6).to_bytes(4, "little")   # t=6
# Entry 2 at offset 70
buf[70:72] = (3).to_bytes(2, "little")   # f=3 (f&1=1)
buf[72:80] = b"\x00" * 8
buf[80:84] = (0).to_bytes(4, "little")
buf[84:88] = (0).to_bytes(4, "little")
buf[88:92] = (11).to_bytes(4, "little")  # q=11
buf[92:96] = (5).to_bytes(4, "little")   # t=5
# Text data at offset 100
buf[100:105] = b"first"
buf[111:116] = b"third"
assert textos(bytes(buf)) == [b"first", b"", b"third"]

# Lista vazia: n=0
buf = bytearray(18)
buf[10:14] = (0).to_bytes(4, "little")
buf[14:18] = (0).to_bytes(4, "little")
assert textos(bytes(buf)) == []

# Texto vazio por f&1=0: n=1, f=0
buf = bytearray(18 + 26)
buf[10:14] = (1).to_bytes(4, "little")
buf[14:18] = (50).to_bytes(4, "little")
buf[18:20] = (0).to_bytes(2, "little")   # f=0
buf[20:28] = b"\x00" * 8
buf[28:32] = (0).to_bytes(4, "little")
buf[32:36] = (0).to_bytes(4, "little")
buf[36:40] = (0).to_bytes(4, "little")
buf[40:44] = (10).to_bytes(4, "little")
assert textos(bytes(buf)) == [b""]

# Texto vazio por t=0: n=1, f=1, t=0
buf = bytearray(18 + 26)
buf[10:14] = (1).to_bytes(4, "little")
buf[14:18] = (50).to_bytes(4, "little")
buf[18:20] = (1).to_bytes(2, "little")   # f=1
buf[20:28] = b"\x00" * 8
buf[28:32] = (0).to_bytes(4, "little")
buf[32:36] = (0).to_bytes(4, "little")
buf[36:40] = (0).to_bytes(4, "little")
buf[40:44] = (0).to_bytes(4, "little")   # t=0
assert textos(bytes(buf)) == [b""]

# Limite f: f=0 (f&1=0), f=1 (f&1=1), f=2 (f&1=0), f=3 (f&1=1)
buf = bytearray(210)  # large enough for o=200 + 4 bytes
buf[10:14] = (4).to_bytes(4, "little")
buf[14:18] = (200).to_bytes(4, "little")  # o=200, after all entries
for i, f in enumerate((0, 1, 2, 3)):
    off = 18 + 26 * i
    buf[off:off+2] = f.to_bytes(2, "little")
    buf[off+2:off+10] = b"\x00" * 8
    buf[off+10:off+14] = (0).to_bytes(4, "little")
    buf[off+14:off+18] = (0).to_bytes(4, "little")
    buf[off+18:off+22] = (i).to_bytes(4, "little")  # q = i (0,1,2,3)
    buf[off+22:off+26] = (1).to_bytes(4, "little")
buf[200:204] = b"abcd"
assert textos(bytes(buf)) == [b"", b"b", b"", b"d"]

# Um texto só, f=1
buf = bytearray(18 + 26 + 4)
buf[10:14] = (1).to_bytes(4, "little")
buf[14:18] = (44).to_bytes(4, "little")
buf[18:20] = (1).to_bytes(2, "little")
buf[20:28] = b"\x00" * 8
buf[28:32] = (0).to_bytes(4, "little")
buf[32:36] = (0).to_bytes(4, "little")
buf[36:40] = (0).to_bytes(4, "little")
buf[40:44] = (4).to_bytes(4, "little")
buf[44:48] = b"test"
assert textos(bytes(buf)) == [b"test"]

print("CERTO")
