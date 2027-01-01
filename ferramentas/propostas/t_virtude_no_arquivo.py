from funcao import no_arquivo

# ELF header (64 bytes):
#   offset 0x20 (32): e_phoff = 64 (0x40) - program header table offset
#   offset 0x38 (56): e_phnum = 1 - number of program headers
# Program header at offset 64 (56 bytes, format <IIQQQQQQ):
#   p_type=1 (PT_LOAD), p_flags=0, p_offset=0x1000, p_vaddr=0x400000,
#   p_paddr=0, p_filesz=0x1000, p_memsz=0x1000, p_align=0x1000
b = (
    b"\x00" * 32
    + (64).to_bytes(8, "little")
    + b"\x00" * 16
    + (1).to_bytes(2, "little")
    + b"\x00" * 6
    + (1).to_bytes(4, "little")
    + (0).to_bytes(4, "little")
    + (0x1000).to_bytes(8, "little")
    + (0x400000).to_bytes(8, "little")
    + (0).to_bytes(8, "little")
    + (0x1000).to_bytes(8, "little")
    + (0x1000).to_bytes(8, "little")
    + (0x1000).to_bytes(8, "little")
)

# Caso comum: v dentro do segmento PT_LOAD
assert no_arquivo(b, 0x400000) == 0x1000
assert no_arquivo(b, 0x400500) == 0x1500
assert no_arquivo(b, 0x400fff) == 0x1fff

# Limite inferior exato: v == va
assert no_arquivo(b, 0x400000) == 0x1000

# Limite superior exato: v == va + fs - 1
assert no_arquivo(b, 0x400fff) == 0x1fff

# Fora do segmento: v == va + fs (deve falhar)
try:
    no_arquivo(b, 0x401000)
    assert False, "deveria ter levantado ValueError"
except ValueError as e:
    assert str(e) == "0x401000"

# Fora do segmento: v < va (deve falhar)
try:
    no_arquivo(b, 0x3fffff)
    assert False, "deveria ter levantado ValueError"
except ValueError as e:
    assert str(e) == "0x3fffff"

# Lista vazia: n = 0
b_vazio = (
    b"\x00" * 32
    + (64).to_bytes(8, "little")
    + b"\x00" * 16
    + (0).to_bytes(2, "little")
    + b"\x00" * 6
)
try:
    no_arquivo(b_vazio, 0x400000)
    assert False, "deveria ter levantado ValueError"
except ValueError as e:
    assert str(e) == "0x400000"

# Segmento nao PT_LOAD (t=2): deve ser ignorado
b_nao_load = (
    b"\x00" * 32
    + (64).to_bytes(8, "little")
    + b"\x00" * 16
    + (1).to_bytes(2, "little")
    + b"\x00" * 6
    + (2).to_bytes(4, "little")
    + (0).to_bytes(4, "little")
    + (0x1000).to_bytes(8, "little")
    + (0x400000).to_bytes(8, "little")
    + (0).to_bytes(8, "little")
    + (0x1000).to_bytes(8, "little")
    + (0x1000).to_bytes(8, "little")
    + (0x1000).to_bytes(8, "little")
)
try:
    no_arquivo(b_nao_load, 0x400500)
    assert False, "deveria ter levantado ValueError"
except ValueError as e:
    assert str(e) == "0x400500"

# Multiplos segmentos: v no segundo PT_LOAD
b_multi = (
    b"\x00" * 32
    + (64).to_bytes(8, "little")
    + b"\x00" * 16
    + (2).to_bytes(2, "little")
    + b"\x00" * 6
    + (1).to_bytes(4, "little")
    + (0).to_bytes(4, "little")
    + (0x1000).to_bytes(8, "little")
    + (0x400000).to_bytes(8, "little")
    + (0).to_bytes(8, "little")
    + (0x1000).to_bytes(8, "little")
    + (0x1000).to_bytes(8, "little")
    + (0x1000).to_bytes(8, "little")
    + (1).to_bytes(4, "little")
    + (0).to_bytes(4, "little")
    + (0x2000).to_bytes(8, "little")
    + (0x500000).to_bytes(8, "little")
    + (0).to_bytes(8, "little")
    + (0x1000).to_bytes(8, "little")
    + (0x1000).to_bytes(8, "little")
    + (0x1000).to_bytes(8, "little")
)
assert no_arquivo(b_multi, 0x500500) == 0x2500

print("CERTO")
