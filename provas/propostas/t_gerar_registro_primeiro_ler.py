from funcao import ler, struct

# Caso comum: 1 estado, 1 resposta, 1 gatilho, 1 resposta-texto, 1 acao
# Layout:
# offset 0-7: lixo (nao lido)
# offset 8: 10 uint32 = ne, oe, nr, orr, oce, nce, ocr, ncr, oa, na
# oe=48 (1 estado * 16 bytes)
# orr=64 (1 resposta * 32 bytes)
# oce=96 (1 gatilho * 8 bytes + string)
# ocr=112 (1 resposta-texto * 8 bytes + string)
# oa=128 (1 acao * 8 bytes + string)
# Strings no final
d = bytearray(200)
# Header
d[8:48] = (1).to_bytes(4, "little") + (48).to_bytes(4, "little") + (1).to_bytes(4, "little") + (64).to_bytes(4, "little") + (96).to_bytes(4, "little") + (1).to_bytes(4, "little") + (112).to_bytes(4, "little") + (1).to_bytes(4, "little") + (128).to_bytes(4, "little") + (1).to_bytes(4, "little")
# Estado em oe=48: 4 int32 = 16 bytes
d[48:64] = (10).to_bytes(4, "little", signed=True) + (20).to_bytes(4, "little") + (30).to_bytes(4, "little") + (40).to_bytes(4, "little", signed=True)
# Resposta em orr=64: Iiiii8sI = 32 bytes
# b=0x17 (bits 0,1,2,4 set: texto, quando, faz, diario), t=5, j=6, c=0, a=0, dlg=b"goto\0\0\0\0", s=7
d[64:96] = (0x17).to_bytes(4, "little") + (5).to_bytes(4, "little", signed=True) + (6).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + b"goto\0\0\0\0" + (7).to_bytes(4, "little")
# Gatilho em oce=96: 1 par (offset, len) = 8 bytes, string em 104
d[96:104] = (104).to_bytes(4, "little") + (4).to_bytes(4, "little")
d[104:108] = b"gat1"
# Resposta-texto em ocr=112: 1 par, string em 120
d[112:120] = (120).to_bytes(4, "little") + (5).to_bytes(4, "little")
d[120:125] = b"resp1"
# Acao em oa=128: 1 par, string em 136
d[128:136] = (136).to_bytes(4, "little") + (4).to_bytes(4, "little")
d[136:140] = b"act1"

r = ler(bytes(d))
assert r["estados"] == [(10, 20, 30, 40)]
assert r["gatilhos"] == ["gat1"]
assert len(r["respostas"]) == 1
resp = r["respostas"][0]
assert resp["bandeira"] == 0x17 & ~4  # 0x13
assert resp["texto"] == 5
assert resp["diario"] == 6
assert resp["quando"] == "resp1"
assert resp["faz"] == "act1"
assert resp["vai"] == (b"goto", 7)

# Listas vazias: ne=0, nr=0, nce=0, ncr=0, na=0
d2 = bytearray(48)
d2[8:48] = (0).to_bytes(4, "little") * 10
r2 = ler(bytes(d2))
assert r2["estados"] == []
assert r2["gatilhos"] == []
assert r2["respostas"] == []

# Limites dos bits de b: testar cada if separadamente
# b & 1 (texto): 0 -> None, 1 -> valor
# b & 2 (quando): 0 -> None, 2 -> cr[c]
# b & 4 (faz): 0 -> "", 4 -> ac[a]
# b & 8 (vai): 0 -> (dlg, s), 8 -> None
# b & 0x10 (diario): 0 -> None, 0x10 -> j
# b & ~4 (bandeira): mascara remove bit 2

# Teste b=0 (todos falsos)
d3 = bytearray(200)
d3[8:48] = (0).to_bytes(4, "little") + (48).to_bytes(4, "little") + (1).to_bytes(4, "little") + (64).to_bytes(4, "little") + (96).to_bytes(4, "little") + (0).to_bytes(4, "little") + (112).to_bytes(4, "little") + (0).to_bytes(4, "little") + (128).to_bytes(4, "little") + (0).to_bytes(4, "little")
d3[64:96] = (0).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + b"x\0\0\0\0\0\0\0" + (0).to_bytes(4, "little")
r3 = ler(bytes(d3))
assert r3["respostas"][0]["texto"] is None
assert r3["respostas"][0]["diario"] is None
assert r3["respostas"][0]["quando"] is None
assert r3["respostas"][0]["faz"] == ""
assert r3["respostas"][0]["vai"] == (b"x", 0)
assert r3["respostas"][0]["bandeira"] == 0

# Teste b=1 (so texto)
d4 = bytearray(200)
d4[8:48] = (0).to_bytes(4, "little") + (48).to_bytes(4, "little") + (1).to_bytes(4, "little") + (64).to_bytes(4, "little") + (96).to_bytes(4, "little") + (0).to_bytes(4, "little") + (112).to_bytes(4, "little") + (1).to_bytes(4, "little") + (128).to_bytes(4, "little") + (0).to_bytes(4, "little")
d4[64:96] = (1).to_bytes(4, "little") + (99).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + b"x\0\0\0\0\0\0\0" + (0).to_bytes(4, "little")
d4[112:120] = (120).to_bytes(4, "little") + (3).to_bytes(4, "little")
d4[120:123] = b"txt"
r4 = ler(bytes(d4))
assert r4["respostas"][0]["texto"] == 99
assert r4["respostas"][0]["diario"] is None
assert r4["respostas"][0]["quando"] is None
assert r4["respostas"][0]["faz"] == ""
assert r4["respostas"][0]["vai"] == (b"x", 0)

# Teste b=2 (so quando)
d5 = bytearray(200)
d5[8:48] = (0).to_bytes(4, "little") + (48).to_bytes(4, "little") + (1).to_bytes(4, "little") + (64).to_bytes(4, "little") + (96).to_bytes(4, "little") + (0).to_bytes(4, "little") + (112).to_bytes(4, "little") + (1).to_bytes(4, "little") + (128).to_bytes(4, "little") + (0).to_bytes(4, "little")
d5[64:96] = (2).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + b"x\0\0\0\0\0\0\0" + (0).to_bytes(4, "little")
d5[112:120] = (120).to_bytes(4, "little") + (4).to_bytes(4, "little")
d5[120:124] = b"quan"
r5 = ler(bytes(d5))
assert r5["respostas"][0]["texto"] is None
assert r5["respostas"][0]["quando"] == "quan"

# Teste b=4 (so faz)
d6 = bytearray(200)
d6[8:48] = (0).to_bytes(4, "little") + (48).to_bytes(4, "little") + (1).to_bytes(4, "little") + (64).to_bytes(4, "little") + (96).to_bytes(4, "little") + (0).to_bytes(4, "little") + (112).to_bytes(4, "little") + (0).to_bytes(4, "little") + (128).to_bytes(4, "little") + (1).to_bytes(4, "little")
d6[64:96] = (4).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + b"x\0\0\0\0\0\0\0" + (0).to_bytes(4, "little")
d6[128:136] = (136).to_bytes(4, "little") + (4).to_bytes(4, "little")
d6[136:140] = b"faz1"
r6 = ler(bytes(d6))
assert r6["respostas"][0]["faz"] == "faz1"
assert r6["respostas"][0]["bandeira"] == 0  # 4 & ~4 = 0

# Teste b=8 (vai = None)
d7 = bytearray(200)
d7[8:48] = (0).to_bytes(4, "little") + (48).to_bytes(4, "little") + (1).to_bytes(4, "little") + (64).to_bytes(4, "little") + (96).to_bytes(4, "little") + (0).to_bytes(4, "little") + (112).to_bytes(4, "little") + (0).to_bytes(4, "little") + (128).to_bytes(4, "little") + (0).to_bytes(4, "little")
d7[64:96] = (8).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + b"ignorado\0\0" + (99).to_bytes(4, "little")
r7 = ler(bytes(d7))
assert r7["respostas"][0]["vai"] is None

# Teste b=0x10 (diario)
d8 = bytearray(200)
d8[8:48] = (0).to_bytes(4, "little") + (48).to_bytes(4, "little") + (1).to_bytes(4, "little") + (64).to_bytes(4, "little") + (96).to_bytes(4, "little") + (0).to_bytes(4, "little") + (112).to_bytes(4, "little") + (0).to_bytes(4, "little") + (128).to_bytes(4, "little") + (0).to_bytes(4, "little")
d8[64:96] = (0x10).to_bytes(4, "little") + (0).to_bytes(4, "little", signed=True) + (42).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little", signed=True) + b"x\0\0\0\0\0\0\0" + (0).to_bytes(4, "little")
r8 = ler(bytes(d8))
assert r8["respostas"][0]["diario"] == 42

# Teste bandeira com bit 2 setado (b=4 -> bandeira=0, b=5 -> bandeira=1, b=6 -> bandeira=2, b=7 -> bandeira=3)
# Precisa de acoes para b&4. Coloca oa depois das respostas. cr precisa ter 1 entrada para b=6,7.
d9 = bytearray(400)
# ne=0, oe=48, nr=4, orr=64, oce=192, nce=0, ocr=192, ncr=1, oa=200, na=4
d9[8:48] = (0).to_bytes(4, "little") + (48).to_bytes(4, "little") + (4).to_bytes(4, "little") + (64).to_bytes(4, "little") + (192).to_bytes(4, "little") + (0).to_bytes(4, "little") + (192).to_bytes(4, "little") + (1).to_bytes(4, "little") + (200).to_bytes(4, "little") + (4).to_bytes(4, "little")
for i, bval in enumerate([4, 5, 6, 7]):
    off = 64 + i * 32
    d9[off:off+4] = bval.to_bytes(4, "little")
    # t, j, c=0, a=0, dlg, s=0
    d9[off+4:off+32] = (0).to_bytes(4, "little", signed=True) * 5 + b"x\0\0\0\0\0\0\0" + (0).to_bytes(4, "little")
# cr: 1 entrada em ocr=192, string em 200
d9[192:200] = (200).to_bytes(4, "little") + (1).to_bytes(4, "little")
d9[200:201] = b"x"
# Acoes: 4 strings em oa=200 (tabela de 4 pares offset/len = 32 bytes), strings em 232
d9[200:232] = (232).to_bytes(4, "little") + (1).to_bytes(4, "little") + (233).to_bytes(4, "little") + (1).to_bytes(4, "little") + (234).to_bytes(4, "little") + (1).to_bytes(4, "little") + (235).to_bytes(4, "little") + (1).to_bytes(4, "little")
d9[232:233] = b"a"
d9[233:234] = b"b"
d9[234:235] = b"c"
d9[235:236] = b"d"
r9 = ler(bytes(d9))
assert r9["respostas"][0]["bandeira"] == 0
assert r9["respostas"][1]["bandeira"] == 1
assert r9["respostas"][2]["bandeira"] == 2
assert r9["respostas"][3]["bandeira"] == 3

# Teste struct.unpack_from com dados curtos -> struct.error
try:
    ler(b"curto")
    assert False, "deveria ter lancado struct.error"
except struct.error:
    pass

print("CERTO")
