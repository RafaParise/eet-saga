from funcao import magia

# Dados mínimos válidos: 1 nível, 1 efeito global, 1 efeito de nível
# Offset 0x64: ho=0x80, hn=1, eo=0x100, _=0, gn=1
# Nível em ho=0x80: tipo=1, alvo=2, alcance=3, minimo=4, vel=5, n=1, ini=0, proj=6
# Efeito global em eo=0x100: op=10, alvo=20, poder=30, a=100, b=200, tempo=300, res=40, dur=500, p1=600, p2=700, rec="test\0\0\0\0", mx=1000, mn=2000, sv=3000, sb=4000, esp=5000
# Efeito de nível em eo+48=0x130: op=11, alvo=21, poder=31, a=101, b=201, tempo=301, res=41, dur=501, p1=601, p2=701, rec="niv\0\0\0\0\0", mx=1001, mn=2001, sv=3001, sb=4001, esp=5001

d = bytearray(0x200)
# Cabeçalho em 0x64
d[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
# Nível em 0x80 (40 bytes)
d[0x80] = 1                    # tipo
d[0x8C] = 2                    # alvo
d[0x8E:0x94] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little") + (5).to_bytes(2, "little")  # alcance, minimo, vel
d[0x9E:0xA2] = (1).to_bytes(2, "little") + (1).to_bytes(2, "little")  # n, ini=1 (efeito de nível começa no índice 1)
d[0xA6:0xA8] = (6).to_bytes(2, "little")  # proj
# Efeito global em 0x100 (48 bytes)
d[0x100:0x130] = (10).to_bytes(2, "little") + (20).to_bytes(1, "little") + (30).to_bytes(1, "little") + \
                 (100).to_bytes(4, "little", signed=True) + (200).to_bytes(4, "little", signed=True) + \
                 (200).to_bytes(1, "little") + (40).to_bytes(1, "little") + (500).to_bytes(4, "little", signed=True) + \
                 (100).to_bytes(1, "little") + (150).to_bytes(1, "little") + \
                 b"test\0\0\0\0" + \
                 (1000).to_bytes(4, "little", signed=True) + (2000).to_bytes(4, "little", signed=True) + \
                 (3000).to_bytes(4, "little", signed=True) + (4000).to_bytes(4, "little", signed=True) + (5000).to_bytes(4, "little", signed=True)
# Efeito de nível em 0x130 (48 bytes)
d[0x130:0x160] = (11).to_bytes(2, "little") + (21).to_bytes(1, "little") + (31).to_bytes(1, "little") + \
                 (101).to_bytes(4, "little", signed=True) + (201).to_bytes(4, "little", signed=True) + \
                 (201).to_bytes(1, "little") + (41).to_bytes(1, "little") + (501).to_bytes(4, "little", signed=True) + \
                 (101).to_bytes(1, "little") + (151).to_bytes(1, "little") + \
                 b"niv\0\0\0\0\0" + \
                 (1001).to_bytes(4, "little", signed=True) + (2001).to_bytes(4, "little", signed=True) + \
                 (3001).to_bytes(4, "little", signed=True) + (4001).to_bytes(4, "little", signed=True) + (5001).to_bytes(4, "little", signed=True)

r = magia(d)
assert r["globais"][0]["op"] == 10
assert r["globais"][0]["rec"] == "test"
assert r["niveis"][0][0] == 4  # minimo
assert r["niveis"][0][1]["tipo"] == 1
assert r["niveis"][0][1]["proj"] == 6
assert r["niveis"][0][2][0]["op"] == 11
assert r["niveis"][0][2][0]["rec"] == "niv"

# hn=0 (sem níveis) — gn=1 ainda lê efeito global
d2 = bytearray(0x200)
d2[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
d2[0x100:0x130] = d[0x100:0x130]
r2 = magia(d2)
assert r2["niveis"] == []
assert len(r2["globais"]) == 1

# gn=0 (sem efeitos globais) — hn=1 ainda lê nível
d3 = bytearray(0x200)
d3[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
d3[0x80] = 1
d3[0x8C] = 2
d3[0x8E:0x94] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little") + (5).to_bytes(2, "little")
d3[0x9E:0xA2] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
d3[0xA6:0xA8] = (6).to_bytes(2, "little")
d3[0x130:0x160] = d[0x130:0x160]
r3 = magia(d3)
assert r3["globais"] == []
assert len(r3["niveis"]) == 1

# n=0 (nível sem efeitos) — ini=0, loop vazio
d4 = bytearray(0x200)
d4[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
d4[0x80] = 1
d4[0x8C] = 2
d4[0x8E:0x94] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little") + (5).to_bytes(2, "little")
d4[0x9E:0xA2] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
d4[0xA6:0xA8] = (6).to_bytes(2, "little")
d4[0x100:0x130] = d[0x100:0x130]
r4 = magia(d4)
assert r4["niveis"][0][2] == []

# rec vazio (bytes só \0) -> texto() devolve ""
d5 = bytearray(0x200)
d5[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
d5[0x80] = 1
d5[0x8C] = 2
d5[0x8E:0x94] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little") + (5).to_bytes(2, "little")
d5[0x9E:0xA2] = (1).to_bytes(2, "little") + (1).to_bytes(2, "little")  # ini=1 para não colidir com efeito global
d5[0xA6:0xA8] = (6).to_bytes(2, "little")
d5[0x100:0x130] = d[0x100:0x130]
# Efeito de nível completo em 0x130 (48 bytes) com rec = 8 bytes \0
d5[0x130:0x160] = (11).to_bytes(2, "little") + (21).to_bytes(1, "little") + (31).to_bytes(1, "little") + \
                  (101).to_bytes(4, "little", signed=True) + (201).to_bytes(4, "little", signed=True) + \
                  (201).to_bytes(1, "little") + (41).to_bytes(1, "little") + (501).to_bytes(4, "little", signed=True) + \
                  (101).to_bytes(1, "little") + (151).to_bytes(1, "little") + \
                  b"\0\0\0\0\0\0\0\0" + \
                  (1001).to_bytes(4, "little", signed=True) + (2001).to_bytes(4, "little", signed=True) + \
                  (3001).to_bytes(4, "little", signed=True) + (4001).to_bytes(4, "little", signed=True) + (5001).to_bytes(4, "little", signed=True)
r5 = magia(d5)
assert r5["niveis"][0][2][0]["rec"] == ""

# Limites de comparação: minimo=0, 1, 65535 (H max)
for m in (0, 1, 65535):
    dm = bytearray(0x200)
    dm[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
    dm[0x80] = 1
    dm[0x8C] = 2
    dm[0x8E:0x94] = (3).to_bytes(2, "little") + (m).to_bytes(2, "little") + (5).to_bytes(2, "little")
    dm[0x9E:0xA2] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
    dm[0xA6:0xA8] = (6).to_bytes(2, "little")
    dm[0x100:0x130] = d[0x100:0x130]
    rm = magia(dm)
    assert rm["niveis"][0][0] == m

# hn=2 (dois níveis) — segundo nível em ho+40
# gn=1 (global em eo=0x100), nível 0 ini=1 (efeito em 0x130), nível 1 ini=2 (efeito em 0x160)
d6 = bytearray(0x300)
d6[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (2).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
# Nível 0 em 0x80
d6[0x80] = 1
d6[0x8C] = 2
d6[0x8E:0x94] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little") + (5).to_bytes(2, "little")
d6[0x9E:0xA2] = (1).to_bytes(2, "little") + (1).to_bytes(2, "little")  # n=1, ini=1
d6[0xA6:0xA8] = (6).to_bytes(2, "little")
# Nível 1 em 0xA8 (0x80+40)
d6[0xA8] = 10
d6[0xB4] = 20
d6[0xB6:0xBC] = (30).to_bytes(2, "little") + (40).to_bytes(2, "little") + (50).to_bytes(2, "little")
d6[0xC6:0xCA] = (1).to_bytes(2, "little") + (2).to_bytes(2, "little")  # n=1, ini=2
d6[0xCE:0xD0] = (60).to_bytes(2, "little")
# Efeito global em 0x100
d6[0x100:0x130] = d[0x100:0x130]
# Efeito nível 0 em 0x130 (eo + 48*1)
d6[0x130:0x160] = d[0x130:0x160]
# Efeito nível 1 em 0x160 (eo + 48*2)
d6[0x160:0x190] = (12).to_bytes(2, "little") + (22).to_bytes(1, "little") + (32).to_bytes(1, "little") + \
                  (102).to_bytes(4, "little", signed=True) + (202).to_bytes(4, "little", signed=True) + \
                  (202).to_bytes(1, "little") + (42).to_bytes(1, "little") + (502).to_bytes(4, "little", signed=True) + \
                  (102).to_bytes(1, "little") + (152).to_bytes(1, "little") + \
                  b"niv2\0\0\0" + \
                  (1002).to_bytes(4, "little", signed=True) + (2002).to_bytes(4, "little", signed=True) + \
                  (3002).to_bytes(4, "little", signed=True) + (4002).to_bytes(4, "little", signed=True) + (5002).to_bytes(4, "little", signed=True)
r6 = magia(d6)
assert len(r6["niveis"]) == 2
assert r6["niveis"][0][0] == 4
assert r6["niveis"][1][0] == 40
assert r6["niveis"][1][1]["tipo"] == 10
assert r6["niveis"][1][1]["proj"] == 60
assert r6["niveis"][1][2][0]["op"] == 12
assert r6["niveis"][1][2][0]["rec"] == "niv2"

# n=2 (dois efeitos no mesmo nível) — ini=1, k=0 e k=1 (efeitos em eo+48*1 e eo+48*2)
d7 = bytearray(0x300)
d7[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
d7[0x80] = 1
d7[0x8C] = 2
d7[0x8E:0x94] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little") + (5).to_bytes(2, "little")
d7[0x9E:0xA2] = (2).to_bytes(2, "little") + (1).to_bytes(2, "little")  # n=2, ini=1
d7[0xA6:0xA8] = (6).to_bytes(2, "little")
# Efeito global em 0x100
d7[0x100:0x130] = d[0x100:0x130]
# Efeito nível 0 em 0x130 (eo + 48*1)
d7[0x130:0x160] = d[0x130:0x160]
# Efeito nível 1 em 0x160 (eo + 48*2)
d7[0x160:0x190] = (13).to_bytes(2, "little") + (23).to_bytes(1, "little") + (33).to_bytes(1, "little") + \
                  (103).to_bytes(4, "little", signed=True) + (203).to_bytes(4, "little", signed=True) + \
                  (203).to_bytes(1, "little") + (43).to_bytes(1, "little") + (503).to_bytes(4, "little", signed=True) + \
                  (103).to_bytes(1, "little") + (153).to_bytes(1, "little") + \
                  b"niv3\0\0\0" + \
                  (1003).to_bytes(4, "little", signed=True) + (2003).to_bytes(4, "little", signed=True) + \
                  (3003).to_bytes(4, "little", signed=True) + (4003).to_bytes(4, "little", signed=True) + (5003).to_bytes(4, "little", signed=True)
r7 = magia(d7)
assert len(r7["niveis"][0][2]) == 2
assert r7["niveis"][0][2][0]["op"] == 11
assert r7["niveis"][0][2][1]["op"] == 13
assert r7["niveis"][0][2][1]["rec"] == "niv3"

# gn=2 (dois efeitos globais)
d8 = bytearray(0x300)
d8[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (2).to_bytes(2, "little")
d8[0x80] = 1
d8[0x8C] = 2
d8[0x8E:0x94] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little") + (5).to_bytes(2, "little")
d8[0x9E:0xA2] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
d8[0xA6:0xA8] = (6).to_bytes(2, "little")
# Efeito global 0 em 0x100
d8[0x100:0x130] = d[0x100:0x130]
# Efeito global 1 em 0x130
d8[0x130:0x160] = (14).to_bytes(2, "little") + (24).to_bytes(1, "little") + (34).to_bytes(1, "little") + \
                  (104).to_bytes(4, "little", signed=True) + (204).to_bytes(4, "little", signed=True) + \
                  (204).to_bytes(1, "little") + (44).to_bytes(1, "little") + (504).to_bytes(4, "little", signed=True) + \
                  (104).to_bytes(1, "little") + (154).to_bytes(1, "little") + \
                  b"glob2\0\0" + \
                  (1004).to_bytes(4, "little", signed=True) + (2004).to_bytes(4, "little", signed=True) + \
                  (3004).to_bytes(4, "little", signed=True) + (4004).to_bytes(4, "little", signed=True) + (5004).to_bytes(4, "little", signed=True)
# Efeito de nível em 0x160
d8[0x160:0x190] = d[0x130:0x160]
r8 = magia(d8)
assert len(r8["globais"]) == 2
assert r8["globais"][0]["op"] == 10
assert r8["globais"][1]["op"] == 14
assert r8["globais"][1]["rec"] == "glob2"

# Limites de campos B (0, 1, 255): tipo, alvo, poder, tempo, res, p1, p2
for campo, offset, valor in [
    ("tipo", 0x80, 0), ("tipo", 0x80, 1), ("tipo", 0x80, 255),
    ("alvo", 0x8C, 0), ("alvo", 0x8C, 1), ("alvo", 0x8C, 255),
]:
    db = bytearray(0x200)
    db[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
    db[0x80] = 1
    db[0x8C] = 2
    db[0x8E:0x94] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little") + (5).to_bytes(2, "little")
    db[0x9E:0xA2] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
    db[0xA6:0xA8] = (6).to_bytes(2, "little")
    db[0x100:0x130] = d[0x100:0x130]
    db[offset] = valor
    rb = magia(db)
    if campo == "tipo":
        assert rb["niveis"][0][1]["tipo"] == valor
    elif campo == "alvo":
        assert rb["niveis"][0][1]["alvo"] == valor

# Limites de campos H (0, 1, 65535): alcance, minimo, vel, n, ini, proj
for campo, offset, valor in [
    ("alcance", 0x8E, 0), ("alcance", 0x8E, 1), ("alcance", 0x8E, 65535),
    ("minimo", 0x90, 0), ("minimo", 0x90, 1), ("minimo", 0x90, 65535),
    ("vel", 0x92, 0), ("vel", 0x92, 1), ("vel", 0x92, 65535),
    ("proj", 0xA6, 0), ("proj", 0xA6, 1), ("proj", 0xA6, 65535),
]:
    db = bytearray(0x200)
    db[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
    db[0x80] = 1
    db[0x8C] = 2
    db[0x8E:0x94] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little") + (5).to_bytes(2, "little")
    db[0x9E:0xA2] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
    db[0xA6:0xA8] = (6).to_bytes(2, "little")
    db[0x100:0x130] = d[0x100:0x130]
    db[offset:offset+2] = valor.to_bytes(2, "little")
    rb = magia(db)
    if campo == "alcance":
        assert rb["niveis"][0][1]["alcance"] == valor
    elif campo == "minimo":
        assert rb["niveis"][0][0] == valor
    elif campo == "vel":
        assert rb["niveis"][0][1]["vel"] == valor
    elif campo == "proj":
        assert rb["niveis"][0][1]["proj"] == valor

# Limites de campos do efeito: op (H), alvo (B), tempo (B), res (B), p1 (B), p2 (B)
# poder é lido mas não devolvido pela função efeito
# Offsets: op=0x100(H), alvo=0x102(B), poder=0x103(B), a=0x104(i), b=0x108(i), tempo=0x10C(B), res=0x10D(B), dur=0x10E(i), p1=0x112(B), p2=0x113(B), rec=0x114(8s), mx=0x11C(i), mn=0x120(i), sv=0x124(i), sb=0x128(i), esp=0x12C(i)
for campo, offset, valor in [
    ("op", 0x100, 0), ("op", 0x100, 1), ("op", 0x100, 65535),
    ("alvo", 0x102, 0), ("alvo", 0x102, 1), ("alvo", 0x102, 255),
    ("tempo", 0x10C, 0), ("tempo", 0x10C, 1), ("tempo", 0x10C, 255),
    ("res", 0x10D, 0), ("res", 0x10D, 1), ("res", 0x10D, 255),
    ("p1", 0x112, 0), ("p1", 0x112, 1), ("p1", 0x112, 255),
    ("p2", 0x113, 0), ("p2", 0x113, 1), ("p2", 0x113, 255),
]:
    db = bytearray(0x200)
    db[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
    db[0x80] = 1
    db[0x8C] = 2
    db[0x8E:0x94] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little") + (5).to_bytes(2, "little")
    db[0x9E:0xA2] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
    db[0xA6:0xA8] = (6).to_bytes(2, "little")
    db[0x100:0x130] = d[0x100:0x130]
    if campo in ("op",):
        db[offset:offset+2] = valor.to_bytes(2, "little")
    else:
        db[offset] = valor
    rb = magia(db)
    if campo == "op":
        assert rb["globais"][0]["op"] == valor
    elif campo == "alvo":
        assert rb["globais"][0]["alvo"] == valor
    elif campo == "tempo":
        assert rb["globais"][0]["tempo"] == valor
    elif campo == "res":
        assert rb["globais"][0]["resist"] == valor
    elif campo == "p1":
        assert rb["globais"][0]["prob"][1] == valor  # prob = (p2, p1)
    elif campo == "p2":
        assert rb["globais"][0]["prob"][0] == valor  # prob = (p2, p1)

# Limites de campos i (signed 32-bit): a, b, dur, mx, mn, sv, sb, esp
# Offsets absolutos (eo=0x100): a=0x104, b=0x108, dur=0x10E, mx=0x11C, mn=0x120, sv=0x124, sb=0x128, esp=0x12C
# Teste valores: -2147483648, -1, 0, 1, 2147483647
for campo, offset, valor in [
    ("a", 0x104, -2147483648), ("a", 0x104, -1), ("a", 0x104, 0), ("a", 0x104, 1), ("a", 0x104, 2147483647),
    ("b", 0x108, -2147483648), ("b", 0x108, -1), ("b", 0x108, 0), ("b", 0x108, 1), ("b", 0x108, 2147483647),
    ("dur", 0x10E, -2147483648), ("dur", 0x10E, -1), ("dur", 0x10E, 0), ("dur", 0x10E, 1), ("dur", 0x10E, 2147483647),
    ("mx", 0x11C, -2147483648), ("mx", 0x11C, -1), ("mx", 0x11C, 0), ("mx", 0x11C, 1), ("mx", 0x11C, 2147483647),
    ("mn", 0x120, -2147483648), ("mn", 0x120, -1), ("mn", 0x120, 0), ("mn", 0x120, 1), ("mn", 0x120, 2147483647),
    ("sv", 0x124, -2147483648), ("sv", 0x124, -1), ("sv", 0x124, 0), ("sv", 0x124, 1), ("sv", 0x124, 2147483647),
    ("sb", 0x128, -2147483648), ("sb", 0x128, -1), ("sb", 0x128, 0), ("sb", 0x128, 1), ("sb", 0x128, 2147483647),
    ("esp", 0x12C, -2147483648), ("esp", 0x12C, -1), ("esp", 0x12C, 0), ("esp", 0x12C, 1), ("esp", 0x12C, 2147483647),
]:
    db = bytearray(0x200)
    db[0x64:0x64+10] = (0x80).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
    db[0x80] = 1
    db[0x8C] = 2
    db[0x8E:0x94] = (3).to_bytes(2, "little") + (4).to_bytes(2, "little") + (5).to_bytes(2, "little")
    db[0x9E:0xA2] = (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
    db[0xA6:0xA8] = (6).to_bytes(2, "little")
    db[0x100:0x130] = d[0x100:0x130]
    db[offset:offset+4] = valor.to_bytes(4, "little", signed=True)
    rb = magia(db)
    if campo == "a":
        assert rb["globais"][0]["p1"] == valor
    elif campo == "b":
        assert rb["globais"][0]["p2"] == valor
    elif campo == "dur":
        assert rb["globais"][0]["dur"] == valor
    elif campo == "mx":
        assert rb["globais"][0]["dados"][0] == valor
    elif campo == "mn":
        assert rb["globais"][0]["dados"][1] == valor
    elif campo == "sv":
        assert rb["globais"][0]["save"] == valor
    elif campo == "sb":
        assert rb["globais"][0]["bonus"] == valor
    elif campo == "esp":
        assert rb["globais"][0]["esp"] == valor

print("CERTO")
