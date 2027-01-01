from funcao import inato


def _ler_normal(arquivo, ext):
    if arquivo == "ring28" and ext == "itm":
        return b"HEADER_SPWI405\0_TAIL"
    if arquivo == "spwi405" and ext == "spl":
        return bytes(40)
    raise ValueError(f"inesperado: {arquivo}.{ext}")


def _ler_minusculo(arquivo, ext):
    if arquivo == "ring28" and ext == "itm":
        return b"header_spwi405\0_tail"
    if arquivo == "spwi405" and ext == "spl":
        return bytes(40)
    raise ValueError(f"inesperado: {arquivo}.{ext}")


def _ler_spl_exato(arquivo, ext):
    if arquivo == "ring28" and ext == "itm":
        return b"HEADER_SPWI405\0_TAIL"
    if arquivo == "spwi405" and ext == "spl":
        return bytes(0x1E)
    raise ValueError(f"inesperado: {arquivo}.{ext}")


def _ler_spl_maior(arquivo, ext):
    if arquivo == "ring28" and ext == "itm":
        return b"HEADER_SPWI405\0_TAIL"
    if arquivo == "spwi405" and ext == "spl":
        return bytes(0x20)
    raise ValueError(f"inesperado: {arquivo}.{ext}")


# Caso comum: SPWI405 maiusculo, SPL 40 bytes
r = inato(_ler_normal)
assert r["ring28.itm"] == b"HEADER_UVPROVA\0_TAIL"
assert r["uvprova.spl"][0x1C:0x1E] == (4).to_bytes(2, "little")

# SPWI405 minusculo: upper() normaliza
r = inato(_ler_minusculo)
assert r["ring28.itm"] == b"header_UVPROVA\0_tail"
assert r["uvprova.spl"][0x1C:0x1E] == (4).to_bytes(2, "little")

# SPL tamanho exato (0x1E = 0x1C+2): pack_into funciona no limite
r = inato(_ler_spl_exato)
assert r["ring28.itm"] == b"HEADER_UVPROVA\0_TAIL"
assert r["uvprova.spl"][0x1C:0x1E] == (4).to_bytes(2, "little")

# SPL maior que o minimo
r = inato(_ler_spl_maior)
assert r["ring28.itm"] == b"HEADER_UVPROVA\0_TAIL"
assert r["uvprova.spl"][0x1C:0x1E] == (4).to_bytes(2, "little")

print("CERTO")
