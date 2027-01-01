from funcao import ler_sto

# Caso comum: 2 itens com nomes, estoque e infinito variados
d = (
    b"\x00" * 8 +
    (5).to_bytes(4, "little") +      # tipo = 5
    (-10).to_bytes(4, "little", signed=True) +  # nome/strref = -10
    b"\x00" * 36 +
    (96).to_bytes(4, "little") +     # o = 96 (início dos itens)
    (2).to_bytes(4, "little") +      # n = 2
    b"\x00" * 36 +                   # padding até offset 96 (bytes 60-95)
    b"espada\0\0" +                  # item 0 nome (8 bytes, offset 96)
    b"\x00" * 12 +                   # padding (12 bytes)
    (10).to_bytes(4, "little") +     # estoque = 10 (offset 116)
    (1).to_bytes(4, "little") +      # infinito = 1 (True) (offset 120)
    b"pocao\0\0\0" +                 # item 1 nome (8 bytes, offset 124)
    b"\x00" * 12 +                   # padding (12 bytes)
    (0).to_bytes(4, "little") +      # estoque = 0 (offset 144)
    (0).to_bytes(4, "little")        # infinito = 0 (False) (offset 148)
)
tipo, nome, itens = ler_sto(d)
assert tipo == 5
assert nome == -10
assert itens == [("espada", 10, True), ("pocao", 0, False)]

# Lista vazia: n = 0
d = (
    b"\x00" * 8 +
    (1).to_bytes(4, "little") +
    (0).to_bytes(4, "little", signed=True) +
    b"\x00" * 36 +
    (96).to_bytes(4, "little") +
    (0).to_bytes(4, "little") +
    b"\x00" * 36
)
tipo, nome, itens = ler_sto(d)
assert tipo == 1
assert nome == 0
assert itens == []

# Nome do item vazio (tudo \0) -> res devolve string vazia
d = (
    b"\x00" * 8 +
    (2).to_bytes(4, "little") +
    (42).to_bytes(4, "little", signed=True) +
    b"\x00" * 36 +
    (96).to_bytes(4, "little") +
    (1).to_bytes(4, "little") +
    b"\x00" * 36 +
    b"\x00" * 8 +                    # nome vazio
    b"\x00" * 12 +
    (5).to_bytes(4, "little") +
    (1).to_bytes(4, "little")
)
tipo, nome, itens = ler_sto(d)
assert itens == [("", 5, True)]

# Limite estoque: 0, 1, 2**32-1
for estoque in (0, 1, 2**32 - 1):
    d = (
        b"\x00" * 8 +
        (3).to_bytes(4, "little") +
        (1).to_bytes(4, "little", signed=True) +
        b"\x00" * 36 +
        (96).to_bytes(4, "little") +
        (1).to_bytes(4, "little") +
        b"\x00" * 36 +
        b"item\0\0\0\0" +               # 8 bytes nome
        b"\x00" * 12 +
        estoque.to_bytes(4, "little") +
        (0).to_bytes(4, "little")
    )
    _, _, itens = ler_sto(d)
    assert itens[0][1] == estoque

# Limite infinito: 0 e 1 (bool)
for infinito in (0, 1):
    d = (
        b"\x00" * 8 +
        (4).to_bytes(4, "little") +
        (-1).to_bytes(4, "little", signed=True) +
        b"\x00" * 36 +
        (96).to_bytes(4, "little") +
        (1).to_bytes(4, "little") +
        b"\x00" * 36 +
        b"teste\0\0\0" +                # 8 bytes nome
        b"\x00" * 12 +
        (7).to_bytes(4, "little") +
        infinito.to_bytes(4, "little")
    )
    _, _, itens = ler_sto(d)
    assert itens[0][2] == bool(infinito)

# Limite tipo: 0, 1, 2**32-1
for tipo_val in (0, 1, 2**32 - 1):
    d = (
        b"\x00" * 8 +
        tipo_val.to_bytes(4, "little") +
        (99).to_bytes(4, "little", signed=True) +
        b"\x00" * 36 +
        (96).to_bytes(4, "little") +
        (0).to_bytes(4, "little") +
        b"\x00" * 36
    )
    tipo, _, _ = ler_sto(d)
    assert tipo == tipo_val

# Limite nome/strref: -2**31, -1, 0, 1, 2**31-1
for nome_val in (-2**31, -1, 0, 1, 2**31 - 1):
    d = (
        b"\x00" * 8 +
        (7).to_bytes(4, "little") +
        nome_val.to_bytes(4, "little", signed=True) +
        b"\x00" * 36 +
        (96).to_bytes(4, "little") +
        (0).to_bytes(4, "little") +
        b"\x00" * 36
    )
    _, nome, _ = ler_sto(d)
    assert nome == nome_val

# Múltiplos itens (3) verificando índice correto
d = (
    b"\x00" * 8 +
    (8).to_bytes(4, "little") +
    (100).to_bytes(4, "little", signed=True) +
    b"\x00" * 36 +
    (96).to_bytes(4, "little") +
    (3).to_bytes(4, "little") +
    b"\x00" * 36 +
    b"a\0\0\0\0\0\0\0" + b"\x00" * 12 + (1).to_bytes(4, "little") + (0).to_bytes(4, "little") +
    b"b\0\0\0\0\0\0\0" + b"\x00" * 12 + (2).to_bytes(4, "little") + (1).to_bytes(4, "little") +
    b"c\0\0\0\0\0\0\0" + b"\x00" * 12 + (3).to_bytes(4, "little") + (0).to_bytes(4, "little")
)
_, _, itens = ler_sto(d)
assert itens == [("a", 1, False), ("b", 2, True), ("c", 3, False)]

# res: maiúsculas viram minúsculas, corta no \0
d = (
    b"\x00" * 8 +
    (9).to_bytes(4, "little") +
    (0).to_bytes(4, "little", signed=True) +
    b"\x00" * 36 +
    (96).to_bytes(4, "little") +
    (1).to_bytes(4, "little") +
    b"\x00" * 36 +
    b"ESPADA\0\0" +                  # 8 bytes, com \0 no meio
    b"\x00" * 12 +
    (1).to_bytes(4, "little") +
    (0).to_bytes(4, "little")
)
_, _, itens = ler_sto(d)
assert itens[0][0] == "espada"

print("CERTO")
