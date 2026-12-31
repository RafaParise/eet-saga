from funcao import fichas

def ler_valido(nome, tipo):
    return b"CRE V1.0" + b"\x00" * 0x2CC

def ler_curto(nome, tipo):
    return b"CRE V1.0" + b"\x00" * 0x2C3

def ler_exato(nome, tipo):
    return b"CRE V1.0" + b"\x00" * 0x2CC

def ler_um_a_mais(nome, tipo):
    return b"CRE V1.0" + b"\x00" * 0x2CD

def ler_header_errado(nome, tipo):
    return b"CRE V1.1" + b"\x00" * 0x2CC

def ler_vazio(nome, tipo):
    return b""

def ler_curto_header(nome, tipo):
    return b"CRE V1."

assert fichas(ler_valido, ["a"]) == {"a": b"CRE V1.0" + b"\x00" * 0x2CC}
assert fichas(ler_valido, []) == {}
assert fichas(ler_vazio, ["x"]) == {}
assert fichas(ler_curto, ["x"]) == {}
assert fichas(ler_exato, ["x"]) == {"x": b"CRE V1.0" + b"\x00" * 0x2CC}
assert fichas(ler_um_a_mais, ["x"]) == {"x": b"CRE V1.0" + b"\x00" * 0x2CD}
assert fichas(ler_header_errado, ["x"]) == {}
assert fichas(ler_curto_header, ["x"]) == {}
assert fichas(ler_valido, ["a", "b"]) == {"a": b"CRE V1.0" + b"\x00" * 0x2CC, "b": b"CRE V1.0" + b"\x00" * 0x2CC}
assert fichas(lambda n, t: b"CRE V1.0" + b"\x00" * 0x2D4, ["x"]) == {"x": b"CRE V1.0" + b"\x00" * 0x2D4}
print("CERTO")
