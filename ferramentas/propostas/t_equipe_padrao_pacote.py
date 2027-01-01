from funcao import pacote, efeito, nome8, txt

def u32(v):
    return v.to_bytes(4, "little", signed=False)

def i32(v):
    return v.to_bytes(4, "little", signed=True)

def u16(v):
    return v.to_bytes(2, "little", signed=False)

def spl_base(ho, fo, n, i0):
    data = bytearray(0x1000)
    data[0x64:0x68] = u32(ho)
    data[0x6A:0x6E] = u32(fo)
    data[ho + 0x1E:ho + 0x22] = u16(n) + u16(i0)
    return bytes(data)

def efeito_bytes(op, p1=0, p2=0, rec="", timing=0, especial=0):
    f = bytearray(48)
    f[0:2] = u16(op)
    f[4:8] = i32(p1)
    f[8:12] = u32(p2)
    f[0x14:0x1C] = rec.encode("latin-1")[:8].ljust(8, b"\0")
    f[0xC] = timing
    f[0x2C:0x30] = u32(especial)
    return bytes(f)

# Nomes de 8 chars max (truncados pela funcao)
# A funcao compara rec.lower() == nome, entao nome deve ser lowercase
NOME = "minha_in"      # 8 chars, lowercase
OUTRA = "outra_in"     # 8 chars, lowercase
FIRE = "fireball"      # 8 chars, lowercase
ICE = "ice_stor"       # 8 chars, lowercase (ICE_STORM truncado)

# 1. Caso comum: op 171 conta inata, timing 9 vai para fixos
spl = spl_base(0x100, 0x200, 2, 0)
spl = bytearray(spl)
spl[0x200:0x230] = efeito_bytes(171, rec="FIREBALL")
spl[0x230:0x260] = efeito_bytes(99, timing=9, rec="BLESS_1", especial=5)
fixos, inatas = pacote(bytes(spl), "teste")
assert len(fixos) == 1
assert inatas["FIREBALL"] == 1

# 2. Lista vazia (n=0)
spl = spl_base(0x100, 0x200, 0, 0)
fixos, inatas = pacote(spl, "teste")
assert fixos == []
assert inatas == {}

# 3. Op 318 com recurso igual a nome (8 chars), sem 171 depois -> nao quebra, continua
spl = spl_base(0x100, 0x200, 1, 0)
spl = bytearray(spl)
spl[0x200:0x230] = efeito_bytes(318, rec=NOME)
fixos, inatas = pacote(bytes(spl), NOME)
assert fixos == []
assert inatas == {}

# 4. Op 318 com recurso igual, 171 depois NAO em ja_tinha -> quebra (break)
spl = spl_base(0x100, 0x200, 2, 0)
spl = bytearray(spl)
spl[0x200:0x230] = efeito_bytes(318, rec=NOME)
spl[0x230:0x260] = efeito_bytes(171, rec=OUTRA)
fixos, inatas = pacote(bytes(spl), NOME)
assert fixos == []
assert inatas == {}

# 5. Op 318 com recurso igual, 171 depois EM ja_tinha -> nao quebra, continua
spl = spl_base(0x100, 0x200, 2, 0)
spl = bytearray(spl)
spl[0x200:0x230] = efeito_bytes(318, rec=NOME)
spl[0x230:0x260] = efeito_bytes(171, rec=OUTRA)
fixos, inatas = pacote(bytes(spl), NOME, ja_tinha=(OUTRA.upper(),))
assert inatas[OUTRA.upper()] == 1

# 6. Limite: op 317 (um a menos que 318) -> nao entra no if 318
spl = spl_base(0x100, 0x200, 1, 0)
spl = bytearray(spl)
spl[0x200:0x230] = efeito_bytes(317, rec=NOME)
fixos, inatas = pacote(bytes(spl), NOME)
assert inatas == {}

# 7. Limite: op 319 (um a mais que 318) -> nao entra no if 318
spl = spl_base(0x100, 0x200, 1, 0)
spl = bytearray(spl)
spl[0x200:0x230] = efeito_bytes(319, rec=NOME)
fixos, inatas = pacote(bytes(spl), NOME)
assert inatas == {}

# 8. Limite: timing 8 (um a menos que 9) -> nao vai para fixos
spl = spl_base(0x100, 0x200, 1, 0)
spl = bytearray(spl)
spl[0x200:0x230] = efeito_bytes(99, timing=8, rec="TESTE_1")
fixos, inatas = pacote(bytes(spl), "x")
assert fixos == []

# 9. Limite: timing 10 (um a mais que 9) -> nao vai para fixos
spl = spl_base(0x100, 0x200, 1, 0)
spl = bytearray(spl)
spl[0x200:0x230] = efeito_bytes(99, timing=10, rec="TESTE_1")
fixos, inatas = pacote(bytes(spl), "x")
assert fixos == []

# 10. Case-insensitive: recurso "MINHA_IN" vs nome "minha_in"
spl = spl_base(0x100, 0x200, 1, 0)
spl = bytearray(spl)
spl[0x200:0x230] = efeito_bytes(318, rec="MINHA_IN")
fixos, inatas = pacote(bytes(spl), "minha_in")
assert fixos == []
assert inatas == {}

# 11. Ja_tinha case-insensitive: "OUTRA_IN" vs "outra_in"
spl = spl_base(0x100, 0x200, 2, 0)
spl = bytearray(spl)
spl[0x200:0x230] = efeito_bytes(318, rec=NOME)
spl[0x230:0x260] = efeito_bytes(171, rec="OUTRA_IN")
fixos, inatas = pacote(bytes(spl), NOME, ja_tinha=(OUTRA.upper(),))
assert inatas[OUTRA.upper()] == 1

# 12. Multiplos 171 somam contador
spl = spl_base(0x100, 0x200, 3, 0)
spl = bytearray(spl)
spl[0x200:0x230] = efeito_bytes(171, rec="FIREBALL")
spl[0x230:0x260] = efeito_bytes(171, rec="FIREBALL")
spl[0x260:0x290] = efeito_bytes(171, rec="ICE_STOR")
fixos, inatas = pacote(bytes(spl), "x")
assert inatas["FIREBALL"] == 2
assert inatas["ICE_STOR"] == 1

# 13. Efeito fixo usa parametros do efeito original (op, p1, p2, rec, especial)
spl = spl_base(0x100, 0x200, 1, 0)
spl = bytearray(spl)
spl[0x200:0x230] = efeito_bytes(123, p1=10, p2=20, rec="MYRES_1", timing=9, especial=42)
fixos, inatas = pacote(bytes(spl), "x")
assert len(fixos) == 1
assert isinstance(fixos[0], bytes)
assert len(fixos[0]) == 264

print("CERTO")
