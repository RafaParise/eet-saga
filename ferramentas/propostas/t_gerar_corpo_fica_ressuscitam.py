from funcao import ressuscitam


class LeitorMock:
    def __init__(self, dados):
        self.dados = dados

    def nomes(self, tipo):
        return self.dados.get(tipo, [])

    def ler(self, nome, tipo):
        return self.dados.get((tipo, nome), b"")


def spl_valido(efeitos_lista):
    """Cria bytes SPL com efeitos na posição 0x100 (256)."""
    header = b"SPL " + b"\0" * (0x6A - 4)
    header += (256).to_bytes(4, "little")
    header += b"\0" * (256 - len(header))
    for op, *resto in efeitos_lista:
        e = op.to_bytes(2, "little")
        e += b"\0\0"
        e += (0).to_bytes(4, "little")
        e += (0).to_bytes(4, "little")
        e += b"\0\0"
        e += (0).to_bytes(4, "little")
        e += b"\0\0"
        recurso = (resto[0] if resto else b"").ljust(8, b"\0")[:8]
        e += recurso
        e += b"\0" * (48 - len(e))
        header += e
    return header


def itm_valido(efeitos_lista):
    """Cria bytes ITM com efeitos na posição 0x100 (256)."""
    header = b"ITM " + b"\0" * (0x6A - 4)
    header += (256).to_bytes(4, "little")
    header += b"\0" * (256 - len(header))
    for op, *resto in efeitos_lista:
        e = op.to_bytes(2, "little")
        e += b"\0\0"
        e += (0).to_bytes(4, "little")
        e += (0).to_bytes(4, "little")
        e += b"\0\0"
        e += (0).to_bytes(4, "little")
        e += b"\0\0"
        recurso = (resto[0] if resto else b"").ljust(8, b"\0")[:8]
        e += recurso
        e += b"\0" * (48 - len(e))
        header += e
    return header


# Caso comum: SPL com efeito 32, sem UVCORPO
leitor = LeitorMock({
    "spl": ["cura"],
    ("spl", "cura"): spl_valido([(32,)]),
})
assert ressuscitam(leitor) == [("cura", "spl", False)]

# Caso comum: ITM com efeito 32 e UVCORPO (efeito 146 com recurso UVCORPO)
leitor = LeitorMock({
    "itm": ["varinha"],
    ("itm", "varinha"): itm_valido([(32,), (146, b"UVCORPO")]),
})
assert ressuscitam(leitor) == [("varinha", "itm", True)]

# Efeito 32 presente, mas efeito 146 com recurso diferente
leitor = LeitorMock({
    "spl": ["outro"],
    ("spl", "outro"): spl_valido([(32,), (146, b"OUTRO")]),
})
assert ressuscitam(leitor) == [("outro", "spl", False)]

# Sem efeito 32: não entra na lista
leitor = LeitorMock({
    "spl": ["sem32"],
    ("spl", "sem32"): spl_valido([(1,), (2,)]),
})
assert ressuscitam(leitor) == []

# Lista vazia de nomes
leitor = LeitorMock({"spl": [], "itm": []})
assert ressuscitam(leitor) == []

# Bytes vazios do leitor.ler
leitor = LeitorMock({
    "spl": ["vazio"],
    ("spl", "vazio"): b"",
})
assert ressuscitam(leitor) == []

# Bytes que não começam com SPL nem ITM
leitor = LeitorMock({
    "spl": ["invalido"],
    ("spl", "invalido"): b"XXXX" + b"\0" * 300,
})
assert ressuscitam(leitor) == []

# Limite: opcode exatamente 32 (já testado acima), 31 e 33
leitor = LeitorMock({
    "spl": ["op31"],
    ("spl", "op31"): spl_valido([(31,)]),
})
assert ressuscitam(leitor) == []

leitor = LeitorMock({
    "spl": ["op33"],
    ("spl", "op33"): spl_valido([(33,)]),
})
assert ressuscitam(leitor) == []

# Limite: recurso UVCORPO exato, um a menos, um a mais
leitor = LeitorMock({
    "itm": ["uv_exato"],
    ("itm", "uv_exato"): itm_valido([(32,), (146, b"UVCORPO")]),
})
assert ressuscitam(leitor) == [("uv_exato", "itm", True)]

leitor = LeitorMock({
    "itm": ["uv_curto"],
    ("itm", "uv_curto"): itm_valido([(32,), (146, b"UVCORP")]),
})
assert ressuscitam(leitor) == [("uv_curto", "itm", False)]

leitor = LeitorMock({
    "itm": ["uv_longo"],
    ("itm", "uv_longo"): itm_valido([(32,), (146, b"UVCORPOO")]),
})
assert ressuscitam(leitor) == [("uv_longo", "itm", False)]

# Múltiplos arquivos: só os com efeito 32 entram
leitor = LeitorMock({
    "spl": ["a", "b", "c"],
    ("spl", "a"): spl_valido([(32,)]),
    ("spl", "b"): spl_valido([(1,)]),
    ("spl", "c"): spl_valido([(32,), (146, b"UVCORPO")]),
})
assert ressuscitam(leitor) == [("a", "spl", False), ("c", "spl", True)]

print("CERTO")
