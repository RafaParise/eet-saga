from funcao import textos_dlg

# Cabeçalho inválido
assert textos_dlg(b"DLG V1.1" + b"\x00" * 40) == ""
# Cabeçalho válido mas muito curto (len < 0x30 = 48)
assert textos_dlg(b"DLG V1.0" + b"\x00" * 39) == ""
# Cabeçalho válido, tamanho exato 0x30, n=0
# Header: 8 + 32 padding = 40, then o=0x30, n=0 at offset 0x28
d = b"DLG V1.0" + b"\x00" * 32 + (0x30).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert textos_dlg(d) == ""
# n=1, texto vazio (t=0) -> join([""]) = ""
# o=0x38 (56), need entry table at offset 56
d = b"DLG V1.0" + b"\x00" * 32 + (0x38).to_bytes(4, "little") + (1).to_bytes(4, "little")
d += b"\x00" * 8  # padding to reach offset 0x38
d += (0x40).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert textos_dlg(d) == ""
# n=1, texto comum "hello" (5 bytes), o=0x38
# Header 48 bytes, entry at 56, text at 64
d = b"DLG V1.0" + b"\x00" * 32 + (0x38).to_bytes(4, "little") + (1).to_bytes(4, "little")
d += b"\x00" * 8
d += (0x40).to_bytes(4, "little") + (5).to_bytes(4, "little") + b"hello"
assert textos_dlg(d) == "hello"
# n=2, dois textos "hello" e "world"
# Header 48 bytes, entries at 56 and 64, texts at 72 and 77
d = b"DLG V1.0" + b"\x00" * 32 + (0x38).to_bytes(4, "little") + (2).to_bytes(4, "little")
d += b"\x00" * 8
d += (0x48).to_bytes(4, "little") + (5).to_bytes(4, "little")  # p=72
d += (0x4D).to_bytes(4, "little") + (5).to_bytes(4, "little")  # p=77
d += b"hello"  # at 72
d += b"world"  # at 77
assert textos_dlg(d) == "hello\nworld"
# Limite: len(d) == 0x30 (mínimo aceito), n=0
d = b"DLG V1.0" + b"\x00" * 32 + (0x30).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert textos_dlg(d) == ""
# Limite: len(d) == 0x2F (rejeitado)
d = b"DLG V1.0" + b"\x00" * 31 + (0x30).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert textos_dlg(d) == ""
# n=0 (lista vazia)
d = b"DLG V1.0" + b"\x00" * 32 + (0x30).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert textos_dlg(d) == ""
# n=1, p aponta para fora (comportamento atual: fatia vazia)
d = b"DLG V1.0" + b"\x00" * 32 + (0x38).to_bytes(4, "little") + (1).to_bytes(4, "little")
d += b"\x00" * 8
d += (100).to_bytes(4, "little") + (5).to_bytes(4, "little")
assert textos_dlg(d) == ""
# t=0 (texto vazio explícito)
d = b"DLG V1.0" + b"\x00" * 32 + (0x38).to_bytes(4, "little") + (1).to_bytes(4, "little")
d += b"\x00" * 8
d += (0x40).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert textos_dlg(d) == ""
# Caracteres latinos (latin-1)
d = b"DLG V1.0" + b"\x00" * 32 + (0x38).to_bytes(4, "little") + (1).to_bytes(4, "little")
d += b"\x00" * 8
d += (0x40).to_bytes(4, "little") + (3).to_bytes(4, "little") + b"\xe9\xe0\xfc"
assert textos_dlg(d) == "\xe9\xe0\xfc"
# n grande (3 entradas)
# Header 48 bytes, entries at 56, 64, 72, texts at 80, 81, 82
d = b"DLG V1.0" + b"\x00" * 32 + (0x38).to_bytes(4, "little") + (3).to_bytes(4, "little")
d += b"\x00" * 8
d += (0x50).to_bytes(4, "little") + (1).to_bytes(4, "little")  # p=80
d += (0x51).to_bytes(4, "little") + (1).to_bytes(4, "little")  # p=81
d += (0x52).to_bytes(4, "little") + (1).to_bytes(4, "little")  # p=82
d += b"a"  # at 80
d += b"b"  # at 81
d += b"c"  # at 82
assert textos_dlg(d) == "a\nb\nc"
# Cabeçalho exato "DLG V1.0" (8 bytes)
d = b"DLG V1.0" + b"\x00" * 32 + (0x30).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert textos_dlg(d) == ""
print("CERTO")
