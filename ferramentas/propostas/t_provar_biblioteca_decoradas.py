from funcao import decoradas

# Helpers para montar bytes sem struct
def u32(x):
    return x.to_bytes(4, "little")
def u16(x):
    return x.to_bytes(2, "little")

# Construir entrada válida mínima
# Offset 0x2A8: info, _, mem, n (4 uint32)
info = 0x300
mem = 0x400
n = 5
header = bytearray(0x2A8 + 16)
header[0x2A8:0x2A8+16] = u32(info) + u32(0) + u32(mem) + u32(n)

# Tabela em info: 17 entradas de 16 bytes cada = 272 bytes
# info = 0x300 = 768, tabela vai de 768 a 1040
# mem = 1024, então a tabela passa de mem (1024 < 1040)
# Precisamos que mem >= info + 17*16 = 1040
# Vamos ajustar mem para 1100
mem = 1100
header[0x2A8:0x2A8+16] = u32(info) + u32(0) + u32(mem) + u32(n)

# Padding entre header (termina em 0x2B8=696) e info (768)
padding_header_tabela = info - (0x2A8 + 16)  # 72

# Entrada k=0: offsets 0 e 6 = 0 (condição do next)
tabela = bytearray(17 * 16)
tabela[0:2] = u16(0)
tabela[6:8] = u16(0)
# As outras entradas não satisfazem a condição
for i in range(1, 17):
    tabela[i*16:i*16+2] = u16(1)
    tabela[i*16+6:i*16+8] = u16(1)

# Juntar header + padding + tabela + zeros até mem + área de mem
entrada = header + b"\x00" * padding_header_tabela + tabela
entrada += b"\x00" * (mem - len(entrada))
entrada += b"X" * (12 * n)

resultado = decoradas(entrada)

# Caso comum: função roda sem erro e retorna bytes
assert isinstance(resultado, bytes)
assert len(resultado) > 0

# Verificar que o retorno tem as 3 partes
# Parte 3: 2 * (8 + 4) = 24 bytes ("SPPR103\0" + uint32=1)
assert resultado.endswith(b"SPPR103\x00\x01\x00\x00\x00" * 2)

# Verificar que a parte do meio está correta (12*n bytes da área mem)
parte_meio = resultado[len(entrada):len(entrada) + 12 * n]
assert parte_meio == b"X" * (12 * n)

# Verificar modificações no bytearray b:
# 1. Em info + 16*k + 2: pack "<HH" (2, 2)
# 2. Em info + 16*k + 8: pack "<II" (n, 2)
# 3. Em 0x2B0: pack "<II" (len(b), n+2)
b_mod = bytearray(entrada)
k = 0
b_mod[info + 16*k + 2:info + 16*k + 6] = u16(2) + u16(2)
b_mod[info + 16*k + 8:info + 16*k + 16] = u32(n) + u32(2)
b_mod[0x2B0:0x2B8] = u32(len(entrada)) + u32(n + 2)
assert resultado[:len(entrada)] == bytes(b_mod)

# Limite: n = 0 (lista vazia na área mem)
n0 = 0
header0 = bytearray(0x2A8 + 16)
header0[0x2A8:0x2A8+16] = u32(info) + u32(0) + u32(mem) + u32(n0)
entrada0 = header0 + b"\x00" * padding_header_tabela + tabela + b"\x00" * (mem - len(header0) - padding_header_tabela - len(tabela))
resultado0 = decoradas(entrada0)
assert isinstance(resultado0, bytes)
assert resultado0.endswith(b"SPPR103\x00\x01\x00\x00\x00" * 2)

# Limite: k = 16 (última entrada da tabela)
tabela16 = bytearray(17 * 16)
for i in range(16):
    tabela16[i*16:i*16+2] = u16(1)
    tabela16[i*16+6:i*16+8] = u16(1)
tabela16[16*16:16*16+2] = u16(0)
tabela16[16*16+6:16*16+8] = u16(0)
header16 = bytearray(0x2A8 + 16)
header16[0x2A8:0x2A8+16] = u32(info) + u32(0) + u32(mem) + u32(n)
entrada16 = header16 + b"\x00" * padding_header_tabela + tabela16 + b"\x00" * (mem - len(header16) - padding_header_tabela - len(tabela16)) + b"X" * (12 * n)
resultado16 = decoradas(entrada16)
assert isinstance(resultado16, bytes)

# Limite: info no mínimo (logo após header)
info_min = 0x2B8
mem_min = info_min + 17 * 16  # 696 + 272 = 968
header_min = bytearray(info_min + 17 * 16)
header_min[0x2A8:0x2A8+16] = u32(info_min) + u32(0) + u32(mem_min) + u32(n)
tabela_min = bytearray(17 * 16)
tabela_min[0:2] = u16(0)
tabela_min[6:8] = u16(0)
for i in range(1, 17):
    tabela_min[i*16:i*16+2] = u16(1)
    tabela_min[i*16+6:i*16+8] = u16(1)
# info_min = 0x2B8, header termina em 0x2B8, então sem padding
entrada_min = header_min[:info_min] + tabela_min + b"\x00" * (mem_min - info_min - 17 * 16) + b"X" * (12 * n)
resultado_min = decoradas(entrada_min)
assert isinstance(resultado_min, bytes)

# Erro: StopIteration se nenhuma entrada satisfaz a condição
tabela_err = bytearray(17 * 16)
for i in range(17):
    tabela_err[i*16:i*16+2] = u16(1)
    tabela_err[i*16+6:i*16+8] = u16(1)
header_err = bytearray(0x2A8 + 16)
header_err[0x2A8:0x2A8+16] = u32(info) + u32(0) + u32(mem) + u32(n)
entrada_err = header_err + b"\x00" * padding_header_tabela + tabela_err + b"\x00" * (mem - len(header_err) - padding_header_tabela - len(tabela_err)) + b"X" * (12 * n)
try:
    decoradas(entrada_err)
    assert False, "Deveria ter levantado StopIteration"
except StopIteration:
    pass

print("CERTO")
