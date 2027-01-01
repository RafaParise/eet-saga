from funcao import textos_dlg

# Caso comum: DLG válido com 3 tabelas, cada uma com 1 entrada
# Layout:
# 0-7: header "DLG V1.0"
# 8-23: padding (16 bytes)
# 24-31 (0x18): table 1 offset=48, count=1
# 32-39 (0x20): table 2 offset=56, count=1
# 40-47 (0x28): table 3 offset=64, count=1
# 48-55 (0x30): entry 1 pos=72, len=6
# 56-63 (0x38): entry 2 pos=78, len=4
# 64-71 (0x40): entry 3 pos=82, len=6
# 72-77: "texto1"
# 78-81: "txt2"
# 82-87: "texto3"
d = (
    b"DLG V1.0"
    + b"\x00" * 16
    + (48).to_bytes(4, "little") + (1).to_bytes(4, "little")   # 0x18
    + (56).to_bytes(4, "little") + (1).to_bytes(4, "little")   # 0x20
    + (64).to_bytes(4, "little") + (1).to_bytes(4, "little")   # 0x28
    + (72).to_bytes(4, "little") + (6).to_bytes(4, "little")   # 0x30
    + (78).to_bytes(4, "little") + (4).to_bytes(4, "little")   # 0x38
    + (82).to_bytes(4, "little") + (6).to_bytes(4, "little")   # 0x40
    + b"texto1"
    + b"txt2"
    + b"texto3"
)
assert textos_dlg(d) == ["texto1", "txt2", "texto3"]

# Cabeçalho errado: "DLG V1. " (falta o '0')
d_bad = b"DLG V1. " + d[8:]
assert textos_dlg(d_bad) == []

# Cabeçalho errado: "DLG V1.1" (um a mais no último dígito)
d_bad2 = b"DLG V1.1" + d[8:]
assert textos_dlg(d_bad2) == []

# Tamanho exato 0x30 (48) - limite inferior
d_min = b"DLG V1.0" + b"\x00" * 40
assert textos_dlg(d_min) == []

# Tamanho 0x2F (47) - um a menos que o mínimo
d_short = b"DLG V1.0" + b"\x00" * 39
assert textos_dlg(d_short) == []

# Tabela com count=0 (lista vazia)
d_zero = (
    b"DLG V1.0"
    + b"\x00" * 16
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")
)
assert textos_dlg(d_zero) == []

# Uma tabela com count=1, outras com 0
d_misto = (
    b"DLG V1.0"
    + b"\x00" * 16
    + (48).to_bytes(4, "little") + (1).to_bytes(4, "little")
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")
    + (56).to_bytes(4, "little") + (3).to_bytes(4, "little")
    + b"abc"
)
assert textos_dlg(d_misto) == ["abc"]

# Texto vazio (t=0)
d_empty_text = (
    b"DLG V1.0"
    + b"\x00" * 16
    + (48).to_bytes(4, "little") + (1).to_bytes(4, "little")
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")
    + (56).to_bytes(4, "little") + (0).to_bytes(4, "little")
)
assert textos_dlg(d_empty_text) == [""]

# Múltiplas entradas na mesma tabela (tabela 1 com 2 entradas)
# Table 1 at offset 48, count=2
# Entry 1 at 48: pos=64, len=1
# Entry 2 at 56: pos=65, len=1
# Texts at 64 and 65
d_multi = (
    b"DLG V1.0"
    + b"\x00" * 16
    + (48).to_bytes(4, "little") + (2).to_bytes(4, "little")   # 0x18
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")   # 0x20
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")   # 0x28
    + (64).to_bytes(4, "little") + (1).to_bytes(4, "little")   # 0x30 (48)
    + (65).to_bytes(4, "little") + (1).to_bytes(4, "little")   # 0x38 (56)
    + b"xy"  # text at 64 and 65
)
assert textos_dlg(d_multi) == ["x", "y"]

# Latin-1 com acentos
# Table 1 at offset 48, count=1
# Entry at 48: pos=56, len=4
# Text at 56: "café" in latin-1 = b"caf\xe9"
d_latin = (
    b"DLG V1.0"
    + b"\x00" * 16
    + (48).to_bytes(4, "little") + (1).to_bytes(4, "little")   # 0x18
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")   # 0x20
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")   # 0x28
    + (56).to_bytes(4, "little") + (4).to_bytes(4, "little")   # 0x30 (48)
    + b"caf\xe9"  # café em latin-1 at 56
)
assert textos_dlg(d_latin) == ["café"]

# Entrada com posição fora do buffer (não deve crashar, fatia vazia)
d_oob = (
    b"DLG V1.0"
    + b"\x00" * 16
    + (48).to_bytes(4, "little") + (1).to_bytes(4, "little")
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")
    + (48).to_bytes(4, "little") + (0).to_bytes(4, "little")
    + (255).to_bytes(4, "little") + (5).to_bytes(4, "little")  # pos 255
)
assert textos_dlg(d_oob) == [""]

print("CERTO")
