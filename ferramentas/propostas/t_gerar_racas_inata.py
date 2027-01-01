from funcao import inata

def u16(x): return x.to_bytes(2, "little")
def u32(x): return x.to_bytes(4, "little")

def build(ho=0x72, hn=1, fo=0x9A, glob0=0, glob1=0, abil_n=1, abil_p=0, eff_opcode=12, eff_res=b"VELHA\0\0\0"):
    b = bytearray(500)
    b[0x1C:0x1E] = u16(4)
    b[0x1E:0x22] = u32(0)
    b[0x34:0x38] = u32(1)
    b[0x64:0x6C] = u32(ho) + u16(hn) + u32(fo)
    b[0x6E:0x72] = u16(glob0) + u16(glob1)
    for i in range(hn):
        off = ho + 40 * i + 0x1E
        b[off:off+4] = u16(abil_n) + u16(abil_p)
    for i in range(glob1):
        base = fo + 48 * (glob0 + i)
        b[base:base+2] = u16(0)
        b[base+0x14:base+0x1C] = b"\0" * 8
    for i in range(abil_n):
        base = fo + 48 * (abil_p + i)
        b[base:base+2] = u16(eff_opcode)
        b[base+0x14:base+0x1C] = eff_res
    return bytes(b[:fo + 48 * (glob0 + glob1 + abil_n)])

# Caso comum: uma habilidade, um efeito, velha casa e e substituida
b = build()
out = inata(b, "NOVA", "VELHA", False)
# Efeito esta em fo=0x9A no input, mas no output esta apos header+abilities+globals
# header=0x72, abilities=40, globals=0 -> effects at 0x72+40=0x9A
assert out[0x9A + 0x14:0x9A + 0x1C].split(b"\0")[0] == b"NOVA"

# hn = 0 (sem habilidades): nao deve falhar, retorna so cabecalho + globais
b = build(hn=0, fo=0x72)
out = inata(b, "X", "Y", False)
assert len(out) == 0x72

# velha nao encontrada: efeito nao muda
b = build(eff_res=b"OUTRA\0\0\0")
out = inata(b, "NOVA", "VELHA", False)
assert out[0x9A + 0x14:0x9A + 0x1C].split(b"\0")[0] == b"OUTRA"

# Multiplas habilidades (hn=2), cada uma com um efeito
b = build(hn=2, fo=0x72 + 80, abil_n=1, abil_p=0)
out = inata(b, "NOVA", "VELHA", False)
# header=0x72, abilities=80, globals=0 -> effects at 0xC2
assert out[0xC2 + 0x14:0xC2 + 0x1C].split(b"\0")[0] == b"NOVA"
assert out[0xC2 + 48 + 0x14:0xC2 + 48 + 0x1C].split(b"\0")[0] == b"NOVA"

# Multiplos efeitos por habilidade (abil_n=2)
b = build(abil_n=2, abil_p=0, eff_res=b"VELHA\0\0\0")
out = inata(b, "NOVA", "VELHA", False)
# header=0x72, abilities=40, globals=0 -> effects at 0x9A
assert out[0x9A + 0x14:0x9A + 0x1C].split(b"\0")[0] == b"NOVA"
assert out[0x9A + 48 + 0x14:0x9A + 48 + 0x1C].split(b"\0")[0] == b"NOVA"

# Globais (glob1=2): sao copiados inalterados
b = build(glob0=0, glob1=2, fo=0x72 + 40)
out = inata(b, "NOVA", "VELHA", False)
# header=0x72, abilities=40, globals=96 -> effects at 0x72+40+96=0xD2
assert len(out) >= 0x72 + 40 + 96

# vontade=True: adiciona dois efeitos (172 e 171) no inicio de cada habilidade
b = build()
out = inata(b, "NOVA", "VELHA", True)
# header=0x72, abilities=40, globals=0 -> effects at 0x9A
# Primeiro efeito da habilidade deve ser opcode 172
assert int.from_bytes(out[0x9A + 0x00:0x9A + 0x02], "little") == 172
# Segundo efeito deve ser opcode 171
assert int.from_bytes(out[0x9A + 48 + 0x00:0x9A + 48 + 0x02], "little") == 171
# O efeito original (agora terceiro) tem a resource trocada
assert out[0x9A + 96 + 0x14:0x9A + 96 + 0x1C].split(b"\0")[0] == b"NOVA"

# UVOCON com opcode 12: zera parametro em 0x04 e poe 8,8 em 0x1C,0x20
b = build(eff_opcode=12, eff_res=b"VELHA\0\0\0")
out = inata(b, "UVOCON", "VELHA", False)
assert int.from_bytes(out[0x9A + 0x04:0x9A + 0x08], "little", signed=True) == 0
assert int.from_bytes(out[0x9A + 0x1C:0x9A + 0x20], "little") == 8
assert int.from_bytes(out[0x9A + 0x20:0x9A + 0x24], "little") == 8

# Resource exatamente 8 bytes (sem null terminador no meio)
b = build(eff_res=b"ABCDEFGH")
out = inata(b, "NOVA", "ABCDEFGH", False)
assert out[0x9A + 0x14:0x9A + 0x1C].split(b"\0")[0] == b"NOVA"

# Resource mais longa que 8 bytes: so os primeiros 8 contam para comparacao
b = build(eff_res=b"ABCDEFGHIJ")
out = inata(b, "NOVA", "ABCDEFGH", False)
assert out[0x9A + 0x14:0x9A + 0x1C].split(b"\0")[0] == b"NOVA"

# nova string vazia: resource vira 8 nulls
b = build()
out = inata(b, "", "VELHA", False)
assert out[0x9A + 0x14:0x9A + 0x1C] == b"\0" * 8

# velha string vazia: split(b"\0")[0] == b"", entao casa com resource que comeca com null
b = build(eff_res=b"\0\0\0\0\0\0\0\0")
out = inata(b, "NOVA", "", False)
assert out[0x9A + 0x14:0x9A + 0x1C].split(b"\0")[0] == b"NOVA"

# Limite: hn=1, abil_n=0 (habilidade sem efeitos) - nao deve falhar
b = build(abil_n=0, abil_p=0)
out = inata(b, "NOVA", "VELHA", False)
assert len(out) >= 0x72 + 40

# Limite: globais com glob0 > 0 (efeitos globais comecam depois do inicio)
b = build(glob0=1, glob1=1, fo=0x72 + 40)
out = inata(b, "NOVA", "VELHA", False)
assert len(out) >= 0x72 + 40 + 48

print("CERTO")
