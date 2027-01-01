from funcao import magia

# Caso comum: efeitos não-vazios, ícone, alvo, alcance > 0
r = magia([(1, 10, 2, 3, 4, "rec")], "ICON", 5, 10, 0)
assert r[0:8] == b"SPL V1  "
assert r[0x3A:0x42] == b"ICON\x00\x00\x00\x00"
assert r[0x72] == 1
assert r[0x74] == 4
assert r[0x7E] == 5
assert r[0x76:0x7E] == b"ICON\x00\x00\x00\x00"
# alcance=10, 1, 3 (little endian HHH at 0x80)
assert int.from_bytes(r[0x80:0x82], "little") == 10
assert int.from_bytes(r[0x82:0x84], "little") == 1
assert int.from_bytes(r[0x84:0x86], "little") == 3
# num_efeitos=1, padding=0 (HH at 0x90)
assert int.from_bytes(r[0x90:0x92], "little") == 1
assert int.from_bytes(r[0x92:0x94], "little") == 0
# unk=1 (H at 0x98)
assert int.from_bytes(r[0x98:0x9A], "little") == 1

# Lista vazia de efeitos
r = magia([], "", 5, 0, 0)
assert len(r) == 0x72 + 0x28
assert int.from_bytes(r[0x90:0x92], "little") == 0
assert int.from_bytes(r[0x92:0x94], "little") == 0

# Texto vazio (ícone vazio)
r = magia([(1, 1, 1, 1, 1, "x")], "", 1, 1, 0)
assert r[0x3A:0x42] == b"\x00" * 8
assert r[0x76:0x7E] == b"\x00" * 8

# Limites de alcance: 0, 1, 65535 (branch if alcance, unsigned short)
r0 = magia([(1,1,1,1,1,"x")], "I", 1, 0, 0)
assert int.from_bytes(r0[0x80:0x82], "little") == 0
assert int.from_bytes(r0[0x82:0x84], "little") == 1
assert int.from_bytes(r0[0x84:0x86], "little") == 0
r1 = magia([(1,1,1,1,1,"x")], "I", 1, 1, 0)
assert int.from_bytes(r1[0x80:0x82], "little") == 1
assert int.from_bytes(r1[0x82:0x84], "little") == 1
assert int.from_bytes(r1[0x84:0x86], "little") == 3
rmax = magia([(1,1,1,1,1,"x")], "I", 1, 65535, 0)
assert int.from_bytes(rmax[0x80:0x82], "little") == 65535
assert int.from_bytes(rmax[0x82:0x84], "little") == 1
assert int.from_bytes(rmax[0x84:0x86], "little") == 3

# Limites de alvo: 0, 1, 255 (byte)
for a in (0, 1, 255):
    r = magia([(1,1,1,1,1,"x")], "I", a, 1, 0)
    assert r[0x7E] == a

# Efeito: campos nos limites (valor, modo, tempo, duracao)
# valor: int32, modo/tempo/duracao: int32
r = magia([(0xFFFF, -2147483648, 0, 0, 0, "r")], "I", 1, 1, 0)
p = 0x9A
# <HBBiiBBIBB8s = H(2) BB(2) ii(8) BB(2) I(4) BB(2) 8s(8) = 28 bytes? Wait
# H=2, B=1, B=1, i=4, i=4, B=1, B=1, I=4, B=1, B=1, 8s=8 = 28
# But struct says 0x30 = 48 bytes per effect. Let's just check the values at known offsets
# op at p (H), target at p+2 (B), power at p+3 (B), valor at p+4 (i), modo at p+8 (i), tempo at p+12 (B), dura at p+13 (B), prob at p+14 (I), unk1 at p+18 (B), unk2 at p+19 (B), resource at p+20 (8s)
assert int.from_bytes(r[p:p+2], "little") == 0xFFFF  # op
assert int.from_bytes(r[p+4:p+8], "little", signed=True) == -2147483648  # valor
assert int.from_bytes(r[p+8:p+12], "little", signed=True) == 0  # modo
assert r[p+12] == 0  # tempo
assert r[p+13] == 0  # dura

# Recurso: string codificada (8 bytes) - offset 0xAE no primeiro efeito
r = magia([(1,1,1,1,1,"ABCDEFGH")], "I", 1, 1, 0)
assert r[0xAE:0xB6] == b"ABCDEFGH"
r = magia([(1,1,1,1,1,"LONGO")], "I", 1, 1, 0)
assert r[0xAE:0xB6] == b"LONGO\x00\x00\x00"

# Tamanho total cresce com efeitos
r1 = magia([(1,1,1,1,1,"x")], "I", 1, 1, 0)
r2 = magia([(1,1,1,1,1,"x"), (2,2,2,2,2,"y")], "I", 1, 1, 0)
assert len(r2) == len(r1) + 0x30

print("CERTO")
