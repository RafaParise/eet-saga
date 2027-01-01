from funcao import ladrilhos

# 1. TIS com cabecalho: tam=12, n=2, ini=20, corpo com 2 paginas (24 bytes)
# Paginas: (1,0,0) e (2,0,0) -> {1, 2}
tis = b"TIS " + b"\x00" * 4 + (2).to_bytes(4, "little") + (12).to_bytes(4, "little") + (20).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (2).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert ladrilhos(tis) == (2, {1, 2})

# 2. TIS com cabecalho: tam=5120 (!=12) -> retorna (n, None)
tis = b"TIS " + b"\x00" * 4 + (2).to_bytes(4, "little") + (5120).to_bytes(4, "little") + (20).to_bytes(4, "little") + b"x" * 10240
assert ladrilhos(tis) == (2, None)

# 3. TIS: n do cabecalho (10) > cabe no corpo (2 paginas) -> min(n, len//tam) = 2
tis = b"TIS " + b"\x00" * 4 + (10).to_bytes(4, "little") + (12).to_bytes(4, "little") + (20).to_bytes(4, "little") + (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (2).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert ladrilhos(tis) == (2, {1, 2})

# 4. TIS: ini alem do fim -> corpo vazio -> n=0
tis = b"TIS " + b"\x00" * 4 + (5).to_bytes(4, "little") + (12).to_bytes(4, "little") + (100).to_bytes(4, "little")
assert ladrilhos(tis) == (0, set())

# 5. TIS: pagina 0xFFFFFFFF filtrada
# Paginas: (0xFFFFFFFF,0,0) e (3,0,0) -> {3}
tis = b"TIS " + b"\x00" * 4 + (2).to_bytes(4, "little") + (12).to_bytes(4, "little") + (20).to_bytes(4, "little") + (0xFFFFFFFF).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (3).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert ladrilhos(tis) == (2, {3})

# 6. Sem cabecalho: len=5120 (multiplo de 5120) -> tam=5120, n=1
tis = b"x" * 5120
assert ladrilhos(tis) == (1, None)

# 7. Sem cabecalho: len=24 (NAO multiplo de 5120) -> tam=12, n=2, paginas {1,2}
tis = (1).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (2).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert ladrilhos(tis) == (2, {1, 2})

# 8. Sem cabecalho, tam=12: pagina 0xFFFFFFFF filtrada
tis = (0xFFFFFFFF).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (3).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert ladrilhos(tis) == (2, {3})

# 9. Vazio: len=0 (multiplo de 5120) -> tam=5120, n=0
assert ladrilhos(b"") == (0, None)

# 10. Limite: len=5119 (NAO multiplo) -> tam=12, n=426
tis = b"x" * 5119
n, paginas = ladrilhos(tis)
assert n == 426 and paginas is not None

# 11. Sem cabecalho, tam=12: n=3 mas corpo so tem 2 paginas (24 bytes) -> min(3, 2) = 2
# Mas n = len//12 = 24//12 = 2, entao min(2,2)=2. Nao da pra testar min com n>len//12 sem cabecalho.
# O min so faz diferenca no caso TIS (n vem do cabecalho).

# 12. TIS: tam=12, n=1, pagina unica
tis = b"TIS " + b"\x00" * 4 + (1).to_bytes(4, "little") + (12).to_bytes(4, "little") + (20).to_bytes(4, "little") + (42).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little")
assert ladrilhos(tis) == (1, {42})

print("CERTO")
