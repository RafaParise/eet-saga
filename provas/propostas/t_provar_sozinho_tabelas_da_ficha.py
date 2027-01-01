from funcao import tabelas_da_ficha

def u32_le(x, buf, off):
    buf[off:off+4] = x.to_bytes(4, "little")

def u16_le(x, buf, off):
    buf[off:off+2] = x.to_bytes(2, "little")

# Caso comum: 2 conhecidas, 1 vaga com 2 memorizadas
f = bytearray(2000)
# Header em 0x2A0: ok, nk, om, nm, oq, _
u32_le(0x100, f, 0x2A0); u32_le(2, f, 0x2A4); u32_le(0x200, f, 0x2A8)
u32_le(1, f, 0x2AC); u32_le(0x300, f, 0x2B0); u32_le(0, f, 0x2B4)
# 2 conhecidas em 0x100 (12 bytes cada)
f[0x100:0x118] = b"SPELL1______SPELL2______"
# 1 vaga em 0x200: c=1, base=2, cheias=3, tipo=4, ini=0, n=2
u16_le(1, f, 0x200); u16_le(2, f, 0x202); u16_le(3, f, 0x204); u16_le(4, f, 0x206)
u32_le(0, f, 0x208); u32_le(2, f, 0x20C)
# 2 memorizadas em 0x300 (12 bytes cada)
f[0x300:0x318] = b"MEM1________MEM2________"
conhecidas, vagas = tabelas_da_ficha(f)
assert conhecidas == [b"SPELL1______", b"SPELL2______"]
assert vagas == [[1, 2, 3, 4, [b"MEM1________", b"MEM2________"]]]

# Lista vazia de conhecidas (nk=0)
f = bytearray(2000)
u32_le(0x100, f, 0x2A0); u32_le(0, f, 0x2A4); u32_le(0x200, f, 0x2A8)
u32_le(1, f, 0x2AC); u32_le(0x300, f, 0x2B0); u32_le(0, f, 0x2B4)
u16_le(1, f, 0x200); u16_le(2, f, 0x202); u16_le(3, f, 0x204); u16_le(4, f, 0x206)
u32_le(0, f, 0x208); u32_le(1, f, 0x20C)
f[0x300:0x30C] = b"MEM_________"
conhecidas, vagas = tabelas_da_ficha(f)
assert conhecidas == []
assert vagas == [[1, 2, 3, 4, [b"MEM_________"]]]

# Lista vazia de vagas (nm=0)
f = bytearray(2000)
u32_le(0x100, f, 0x2A0); u32_le(2, f, 0x2A4); u32_le(0x200, f, 0x2A8)
u32_le(0, f, 0x2AC); u32_le(0x300, f, 0x2B0); u32_le(0, f, 0x2B4)
f[0x100:0x118] = b"SPELL1______SPELL2______"
conhecidas, vagas = tabelas_da_ficha(f)
assert conhecidas == [b"SPELL1______", b"SPELL2______"]
assert vagas == []

# Vaga com n=0 (sem memorizadas)
f = bytearray(2000)
u32_le(0x100, f, 0x2A0); u32_le(1, f, 0x2A4); u32_le(0x200, f, 0x2A8)
u32_le(1, f, 0x2AC); u32_le(0x300, f, 0x2B0); u32_le(0, f, 0x2B4)
f[0x100:0x10C] = b"SPELL_______"
u16_le(5, f, 0x200); u16_le(6, f, 0x202); u16_le(7, f, 0x204); u16_le(8, f, 0x206)
u32_le(0, f, 0x208); u32_le(0, f, 0x20C)
conhecidas, vagas = tabelas_da_ficha(f)
assert conhecidas == [b"SPELL_______"]
assert vagas == [[5, 6, 7, 8, []]]

# Limites: nk=1 (exato), nk=2 (um a mais)
f = bytearray(2000)
u32_le(0x100, f, 0x2A0); u32_le(1, f, 0x2A4); u32_le(0x200, f, 0x2A8)
u32_le(0, f, 0x2AC); u32_le(0x300, f, 0x2B0); u32_le(0, f, 0x2B4)
f[0x100:0x10C] = b"ONE_________"
conhecidas, _ = tabelas_da_ficha(f)
assert conhecidas == [b"ONE_________"]

f = bytearray(2000)
u32_le(0x100, f, 0x2A0); u32_le(2, f, 0x2A4); u32_le(0x200, f, 0x2A8)
u32_le(0, f, 0x2AC); u32_le(0x300, f, 0x2B0); u32_le(0, f, 0x2B4)
f[0x100:0x118] = b"ONE_________TWO_________"
conhecidas, _ = tabelas_da_ficha(f)
assert conhecidas == [b"ONE_________", b"TWO_________"]

# Limites: nm=1 (exato), nm=2 (um a mais)
f = bytearray(2000)
u32_le(0x100, f, 0x2A0); u32_le(0, f, 0x2A4); u32_le(0x200, f, 0x2A8)
u32_le(1, f, 0x2AC); u32_le(0x300, f, 0x2B0); u32_le(0, f, 0x2B4)
u16_le(1, f, 0x200); u16_le(1, f, 0x202); u16_le(1, f, 0x204); u16_le(1, f, 0x206)
u32_le(0, f, 0x208); u32_le(1, f, 0x20C)
f[0x300:0x30C] = b"MEM_________"
_, vagas = tabelas_da_ficha(f)
assert len(vagas) == 1

f = bytearray(2000)
u32_le(0x100, f, 0x2A0); u32_le(0, f, 0x2A4); u32_le(0x200, f, 0x2A8)
u32_le(2, f, 0x2AC); u32_le(0x300, f, 0x2B0); u32_le(0, f, 0x2B4)
u16_le(1, f, 0x200); u16_le(1, f, 0x202); u16_le(1, f, 0x204); u16_le(1, f, 0x206)
u32_le(0, f, 0x208); u32_le(1, f, 0x20C)
u16_le(2, f, 0x210); u16_le(2, f, 0x212); u16_le(2, f, 0x214); u16_le(2, f, 0x216)
u32_le(1, f, 0x218); u32_le(1, f, 0x21C)
f[0x300:0x318] = b"MEM1________MEM2________"
_, vagas = tabelas_da_ficha(f)
assert len(vagas) == 2

# Limites de n (memorizadas por vaga): n=1, n=2
f = bytearray(2000)
u32_le(0x100, f, 0x2A0); u32_le(0, f, 0x2A4); u32_le(0x200, f, 0x2A8)
u32_le(1, f, 0x2AC); u32_le(0x300, f, 0x2B0); u32_le(0, f, 0x2B4)
u16_le(1, f, 0x200); u16_le(1, f, 0x202); u16_le(1, f, 0x204); u16_le(1, f, 0x206)
u32_le(0, f, 0x208); u32_le(1, f, 0x20C)
f[0x300:0x30C] = b"MEM_________"
_, vagas = tabelas_da_ficha(f)
assert vagas[0][4] == [b"MEM_________"]

f = bytearray(2000)
u32_le(0x100, f, 0x2A0); u32_le(0, f, 0x2A4); u32_le(0x200, f, 0x2A8)
u32_le(1, f, 0x2AC); u32_le(0x300, f, 0x2B0); u32_le(0, f, 0x2B4)
u16_le(1, f, 0x200); u16_le(1, f, 0x202); u16_le(1, f, 0x204); u16_le(1, f, 0x206)
u32_le(0, f, 0x208); u32_le(2, f, 0x20C)
f[0x300:0x318] = b"MEM1________MEM2________"
_, vagas = tabelas_da_ficha(f)
assert vagas[0][4] == [b"MEM1________", b"MEM2________"]

# ini > 0 (offset dentro da área de memorizadas)
f = bytearray(2000)
u32_le(0x100, f, 0x2A0); u32_le(0, f, 0x2A4); u32_le(0x200, f, 0x2A8)
u32_le(1, f, 0x2AC); u32_le(0x300, f, 0x2B0); u32_le(0, f, 0x2B4)
u16_le(1, f, 0x200); u16_le(1, f, 0x202); u16_le(1, f, 0x204); u16_le(1, f, 0x206)
u32_le(1, f, 0x208); u32_le(1, f, 0x20C)  # ini=1, pula a primeira
f[0x300:0x318] = b"SKIP________MEM_________"
_, vagas = tabelas_da_ficha(f)
assert vagas[0][4] == [b"MEM_________"]

# Várias vagas com diferentes ini/n
f = bytearray(2000)
u32_le(0x100, f, 0x2A0); u32_le(0, f, 0x2A4); u32_le(0x200, f, 0x2A8)
u32_le(2, f, 0x2AC); u32_le(0x300, f, 0x2B0); u32_le(0, f, 0x2B4)
u16_le(10, f, 0x200); u16_le(20, f, 0x202); u16_le(30, f, 0x204); u16_le(40, f, 0x206)
u32_le(0, f, 0x208); u32_le(1, f, 0x20C)
u16_le(50, f, 0x210); u16_le(60, f, 0x212); u16_le(70, f, 0x214); u16_le(80, f, 0x216)
u32_le(1, f, 0x218); u32_le(2, f, 0x21C)
f[0x300:0x324] = b"M0__________M1__________M2__________"
_, vagas = tabelas_da_ficha(f)
assert vagas[0] == [10, 20, 30, 40, [b"M0__________"]]
assert vagas[1] == [50, 60, 70, 80, [b"M1__________", b"M2__________"]]

print("CERTO")
