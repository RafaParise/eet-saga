from funcao import magia

def spl_base():
    """SPL valido: cabecalho em 0x72, n=1, fo=0x100, efeito em 0x100"""
    d = bytearray(b"SPL " + b"\0" * 0x60)  # 100 bytes
    d[0x64:0x6C] = b"\x72\0\0\0\x01\0\x00\x01\0\0"  # o=0x72, n=1, fo=0x100
    d.extend(b"\0" * (0x100 - len(d)))  # pad to 0x100
    # effect at 0x100 (48 bytes)
    eff = bytearray(0x30)
    eff[0:2] = b"\x01\0"      # op=1
    eff[2] = 0                # alvo=0
    eff[4:8] = b"\0\0\0\0"    # p1=0
    eff[8:12] = b"\0\0\0\0"   # p2=0
    eff[0x0E:0x12] = b"\0\0\0\0"  # dur=0
    eff[0x12] = 1             # chance byte 1
    eff[0x13] = 0             # chance byte 2 -> (1-0+1)/100 = 0.02
    eff[0x14:0x1C] = b"\0\0\0\0\0\0\0\0"  # res=""
    eff[0x1C:0x20] = b"\x01\0\0\0"  # n=1
    eff[0x20:0x24] = b"\0\0\0\0"  # lados=0
    eff[0x24:0x28] = b"\0\0\0\0"  # salva=0
    eff[0x28:0x2C] = b"\0\0\0\0"  # bs=0
    eff[0x2C:0x30] = b"\0\0\0\0"  # esp=0
    d[0x100:0x130] = eff
    # header at 0x72: level at +0x10 = 130, q/k at +0x1E = 144
    d[130:132] = b"\x01\0"    # level 1
    d[144:148] = b"\x01\0\x00\0"  # q=1, k=0
    return bytes(d)

# Caso comum
d = spl_base()
assert magia(d, 1) == [{"op": 1, "alvo": 0, "p1": 0, "p2": 0, "dur": 0, "chance": 0.02, "res": "", "n": 1, "lados": 0, "salva": 0, "bs": 0, "esp": 0}]

# Nivel exato do cabecalho (max(1, nivel) = 1)
assert magia(d, 1) == [{"op": 1, "alvo": 0, "p1": 0, "p2": 0, "dur": 0, "chance": 0.02, "res": "", "n": 1, "lados": 0, "salva": 0, "bs": 0, "esp": 0}]

# Um a menos que o cabecalho (nivel 0 -> max(1,0)=1, ainda passa)
assert magia(d, 0) == [{"op": 1, "alvo": 0, "p1": 0, "p2": 0, "dur": 0, "chance": 0.02, "res": "", "n": 1, "lados": 0, "salva": 0, "bs": 0, "esp": 0}]

# Um a mais que o cabecalho (nivel 2, cabecalho nivel 1 ainda qualifica)
assert magia(d, 2) == [{"op": 1, "alvo": 0, "p1": 0, "p2": 0, "dur": 0, "chance": 0.02, "res": "", "n": 1, "lados": 0, "salva": 0, "bs": 0, "esp": 0}]

# Cabecalho nivel 2, nivel 1 nao alcanca (max(1,1)=1 < 2)
def spl_nivel2():
    d = bytearray(b"SPL " + b"\0" * 0x60)
    d[0x64:0x6C] = b"\x72\0\0\0\x01\0\x00\x01\0\0"
    d.extend(b"\0" * (0x100 - len(d)))
    eff = bytearray(0x30)
    eff[0:2] = b"\x01\0"; eff[2] = 0
    eff[4:8] = b"\0\0\0\0"; eff[8:12] = b"\0\0\0\0"
    eff[0x0E:0x12] = b"\0\0\0\0"
    eff[0x12] = 1; eff[0x13] = 0
    eff[0x14:0x1C] = b"\0\0\0\0\0\0\0\0"
    eff[0x1C:0x20] = b"\x01\0\0\0"
    eff[0x20:0x24] = b"\0\0\0\0"; eff[0x24:0x28] = b"\0\0\0\0"
    eff[0x28:0x2C] = b"\0\0\0\0"; eff[0x2C:0x30] = b"\0\0\0\0"
    d[0x100:0x130] = eff
    d[130:132] = b"\x02\0"    # level 2
    d[144:148] = b"\x01\0\x00\0"
    return bytes(d)

d5 = spl_nivel2()
assert magia(d5, 1) == []

# Cabecalho nivel 2, nivel 2 alcanca
assert magia(d5, 2) == [{"op": 1, "alvo": 0, "p1": 0, "p2": 0, "dur": 0, "chance": 0.02, "res": "", "n": 1, "lados": 0, "salva": 0, "bs": 0, "esp": 0}]

# Magica invalida (nao comeca com SPL )
assert magia(b"XXX" + b"\0" * 100, 1) == []

# Muito curto (< 0x72)
assert magia(b"SPL " + b"\0" * 50, 1) == []

# Sem cabecalhos que qualificam (n=0)
d7 = bytearray(b"SPL " + b"\0" * 0x60)
d7[0x64:0x6C] = b"\x72\0\0\0\x00\0\x00\x01\0\0"
assert magia(bytes(d7), 1) == []

# Cabecalho fora do arquivo (p + 0x28 > len)
d8 = bytearray(b"SPL " + b"\0" * 0x60)
d8[0x64:0x6C] = b"\x72\0\0\0\x01\0\x00\x01\0\0"
d8[130:132] = b"\x01\0"
d8[144:148] = b"\x01\0\x00\0"
assert magia(bytes(d8), 1) == []

# Efeito fora do arquivo (ler_efeitos retorna vazio)
d9 = bytearray(b"SPL " + b"\0" * 0x60)
d9[0x64:0x6C] = b"\x72\0\0\0\x01\0\x00\x01\0\0"
d9.extend(b"\0" * (0x100 - len(d9)))
d9[130:132] = b"\x01\0"
d9[144:148] = b"\x01\0\x00\0"
# no effect data at 0x100
assert magia(bytes(d9), 1) == []

# Multiplos cabecalhos: pega o de maior nivel que qualifica
def spl_multi():
    d = bytearray(b"SPL " + b"\0" * 0x60)
    d[0x64:0x6C] = b"\x72\0\0\0\x02\0\x00\x01\0\0"  # o=0x72, n=2, fo=0x100
    d.extend(b"\0" * (0x100 - len(d)))
    # effect for hdr1 (k=0) at 0x100
    eff1 = bytearray(0x30)
    eff1[0:2] = b"\x01\0"; eff1[2] = 0
    eff1[4:8] = b"\0\0\0\0"; eff1[8:12] = b"\0\0\0\0"
    eff1[0x0E:0x12] = b"\0\0\0\0"
    eff1[0x12] = 1; eff1[0x13] = 0
    eff1[0x14:0x1C] = b"\0\0\0\0\0\0\0\0"
    eff1[0x1C:0x20] = b"\x01\0\0\0"
    eff1[0x20:0x24] = b"\0\0\0\0"; eff1[0x24:0x28] = b"\0\0\0\0"
    eff1[0x28:0x2C] = b"\0\0\0\0"; eff1[0x2C:0x30] = b"\0\0\0\0"
    d[0x100:0x130] = eff1
    # effect for hdr2 (k=1) at 0x130
    eff2 = bytearray(0x30)
    eff2[0:2] = b"\x02\0"; eff2[2] = 0
    eff2[4:8] = b"\0\0\0\0"; eff2[8:12] = b"\0\0\0\0"
    eff2[0x0E:0x12] = b"\0\0\0\0"
    eff2[0x12] = 1; eff2[0x13] = 0
    eff2[0x14:0x1C] = b"\0\0\0\0\0\0\0\0"
    eff2[0x1C:0x20] = b"\x02\0\0\0"
    eff2[0x20:0x24] = b"\0\0\0\0"; eff2[0x24:0x28] = b"\0\0\0\0"
    eff2[0x28:0x2C] = b"\0\0\0\0"; eff2[0x2C:0x30] = b"\0\0\0\0"
    d[0x130:0x160] = eff2
    # hdr1 at 0x72 (114): level at +0x10=124, q/k at +0x1E=144
    d[124:126] = b"\x01\0"      # level 1
    d[144:148] = b"\x01\0\x00\0"  # q=1, k=0
    # hdr2 at 0x9A (154): level at +0x10=170, q/k at +0x1E=184
    d[170:172] = b"\x02\0"      # level 2
    d[184:188] = b"\x01\0\x01\0"  # q=1, k=1
    return bytes(d)

d10 = spl_multi()
# nivel 1 so pega hdr1 (op=1)
assert magia(d10, 1) == [{"op": 1, "alvo": 0, "p1": 0, "p2": 0, "dur": 0, "chance": 0.02, "res": "", "n": 1, "lados": 0, "salva": 0, "bs": 0, "esp": 0}]
# nivel 2 pega hdr2 (ultimo que qualifica, op=2)
assert magia(d10, 2) == [{"op": 2, "alvo": 0, "p1": 0, "p2": 0, "dur": 0, "chance": 0.02, "res": "", "n": 2, "lados": 0, "salva": 0, "bs": 0, "esp": 0}]

# Chance clamp: d[p+0x12]=100, d[p+0x13]=0 -> 101 -> clamp 100 -> 1.0
def spl_chance(c1, c2):
    d = bytearray(b"SPL " + b"\0" * 0x60)
    d[0x64:0x6C] = b"\x72\0\0\0\x01\0\x00\x01\0\0"
    d.extend(b"\0" * (0x100 - len(d)))
    eff = bytearray(0x30)
    eff[0:2] = b"\x01\0"; eff[2] = 0
    eff[4:8] = b"\0\0\0\0"; eff[8:12] = b"\0\0\0\0"
    eff[0x0E:0x12] = b"\0\0\0\0"
    eff[0x12] = c1; eff[0x13] = c2
    eff[0x14:0x1C] = b"\0\0\0\0\0\0\0\0"
    eff[0x1C:0x20] = b"\x01\0\0\0"
    eff[0x20:0x24] = b"\0\0\0\0"; eff[0x24:0x28] = b"\0\0\0\0"
    eff[0x28:0x2C] = b"\0\0\0\0"; eff[0x2C:0x30] = b"\0\0\0\0"
    d[0x100:0x130] = eff
    d[124:126] = b"\x01\0"
    d[144:148] = b"\x01\0\x00\0"
    return bytes(d)

assert magia(spl_chance(100, 0), 1)[0]["chance"] == 1.0

# Chance negativo: d[p+0x12]=0, d[p+0x13]=50 -> -49 -> clamp 0 -> 0.0
assert magia(spl_chance(0, 50), 1)[0]["chance"] == 0.0

# Texto com null byte: texto() para no \0
def spl_res(texto_bytes):
    d = bytearray(b"SPL " + b"\0" * 0x60)
    d[0x64:0x6C] = b"\x72\0\0\0\x01\0\x00\x01\0\0"
    d.extend(b"\0" * (0x100 - len(d)))
    eff = bytearray(0x30)
    eff[0:2] = b"\x01\0"; eff[2] = 0
    eff[4:8] = b"\0\0\0\0"; eff[8:12] = b"\0\0\0\0"
    eff[0x0E:0x12] = b"\0\0\0\0"
    eff[0x12] = 1; eff[0x13] = 0
    eff[0x14:0x1C] = texto_bytes.ljust(8, b"\0")[:8]
    eff[0x1C:0x20] = b"\x01\0\0\0"
    eff[0x20:0x24] = b"\0\0\0\0"; eff[0x24:0x28] = b"\0\0\0\0"
    eff[0x28:0x2C] = b"\0\0\0\0"; eff[0x2C:0x30] = b"\0\0\0\0"
    d[0x100:0x130] = eff
    d[124:126] = b"\x01\0"
    d[144:148] = b"\x01\0\x00\0"
    return bytes(d)

assert magia(spl_res(b"abc\0def"), 1)[0]["res"] == "abc"

print("CERTO")
