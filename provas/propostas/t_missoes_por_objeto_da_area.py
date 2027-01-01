from funcao import da_area


def _ler_mock(dados):
    def ler(nome, tipo):
        return dados.get((nome.lower(), tipo), b"")
    return ler


def _are(vazio=False, atores=0, itens=0, ator_offset=0x1000, item_offset=0x2000):
    if vazio:
        return b""
    d = bytearray(0x3000)
    # ao at 0x54, na at 0x58
    d[0x54:0x58] = ator_offset.to_bytes(4, "little")
    d[0x58:0x5A] = atores.to_bytes(2, "little")
    # io at 0x78, ni at 0x76
    d[0x78:0x7C] = item_offset.to_bytes(4, "little")
    d[0x76:0x78] = itens.to_bytes(2, "little")
    # ator entries at ator_offset, each 0x110, name at +0x80 (8 bytes)
    for i in range(atores):
        base = ator_offset + i * 0x110
        nome = f"CRE{i}".encode("latin1") + b"\0" * (8 - len(f"CRE{i}"))
        d[base + 0x80:base + 0x88] = nome
    # item entries at item_offset, each 20, name at +0 (8 bytes)
    for i in range(itens):
        base = item_offset + i * 20
        nome = f"ITM{i}".encode("latin1") + b"\0" * (8 - len(f"ITM{i}"))
        d[base:base + 8] = nome
    return bytes(d)


def _cre(itens=0, item_offset=0x100, cre_index=0):
    d = bytearray(0x3000)
    # o at 0x2BC (4 bytes), n at 0x2C0 (4 bytes) = 8 bytes total
    d[0x2BC:0x2C4] = item_offset.to_bytes(4, "little") + itens.to_bytes(4, "little")
    for i in range(itens):
        base = item_offset + i * 20
        nome = f"C{cre_index}I{i}".encode("latin1") + b"\0" * (8 - len(f"C{cre_index}I{i}"))
        d[base:base + 8] = nome
    return bytes(d)


# 1) area nao existe -> None
assert da_area(_ler_mock({}), "AR0100") is None

# 2) area vazia (ler devolve bytes vazios) -> None
assert da_area(_ler_mock({("ar0100", "are"): b""}), "AR0100") is None

# 3) area sem atores nem itens -> set()
ler = _ler_mock({("ar0100", "are"): _are(atores=0, itens=0)})
assert da_area(ler, "AR0100") == set()

# 4) area com 1 ator, 0 itens -> {cre0}
ler = _ler_mock({
    ("ar0100", "are"): _are(atores=1, itens=0),
    ("cre0", "cre"): _cre(itens=0),
})
assert da_area(ler, "AR0100") == {"cre0"}

# 5) area com 0 atores, 1 item -> {itm0}
ler = _ler_mock({("ar0100", "are"): _are(atores=0, itens=1)})
assert da_area(ler, "AR0100") == {"itm0"}

# 6) limite: ator_offset alem do buffer -> le bytes vazios -> nome vazio ''
ler = _ler_mock({("ar0100", "are"): _are(atores=1, ator_offset=0x2FF0)})  # 0x2FF0 + 0x110 > 0x3000
assert da_area(ler, "AR0100") == {""}

# 7) limite: item_offset no fim mas nome ainda dentro do buffer -> le o nome
ler = _ler_mock({("ar0100", "are"): _are(itens=1, item_offset=0x2FF0)})  # nome em 0x2FF0-0x2FF8 < 0x3000
assert da_area(ler, "AR0100") == {"itm0"}

# 8) criatura com itens -> une os itens da criatura
ler = _ler_mock({
    ("ar0100", "are"): _are(atores=1, itens=0),
    ("cre0", "cre"): _cre(itens=2, cre_index=0),
})
assert da_area(ler, "AR0100") == {"cre0", "c0i0", "c0i1"}

# 9) criatura sem CRE (ler devolve vazio) -> so o nome da criatura
ler = _ler_mock({
    ("ar0100", "are"): _are(atores=1, itens=0),
    ("cre0", "cre"): b"",
})
assert da_area(ler, "AR0100") == {"cre0"}

# 10) multiplo atores e itens de area
ler = _ler_mock({
    ("ar0100", "are"): _are(atores=2, itens=2),
    ("cre0", "cre"): _cre(itens=1, item_offset=0x100, cre_index=0),
    ("cre1", "cre"): _cre(itens=1, item_offset=0x200, cre_index=1),
})
assert da_area(ler, "AR0100") == {"cre0", "cre1", "itm0", "itm1", "c0i0", "c1i0"}

# 11) nome com null no meio -> so ate o null
d = _are(atores=1, itens=0)
# sobrescreve nome do ator 0 com "CRE\0X"
d = bytearray(d)
d[0x1080:0x1088] = b"CRE\0XXX"
ler = _ler_mock({("ar0100", "are"): bytes(d), ("cre0", "cre"): _cre(itens=0)})
assert da_area(ler, "AR0100") == {"cre"}

# 12) area com na=0 mas ao aponta para lixo -> nao itera
ler = _ler_mock({("ar0100", "are"): _are(atores=0, ator_offset=0x1000)})
assert da_area(ler, "AR0100") == set()

# 13) area com ni=0 mas io aponta para lixo -> nao itera
ler = _ler_mock({("ar0100", "are"): _are(itens=0, item_offset=0x2000)})
assert da_area(ler, "AR0100") == set()

print("CERTO")
