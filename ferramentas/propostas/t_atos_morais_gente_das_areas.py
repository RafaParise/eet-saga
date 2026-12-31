from funcao import gente_das_areas


class MockL:
    def __init__(self, areas_data):
        self.areas_data = areas_data

    def nomes(self, tipo):
        return list(self.areas_data.keys())

    def ler(self, nome, tipo):
        return self.areas_data[nome]


def make_area(offset, fichas):
    """Cria dados de uma área com offset e lista de (ficha, conv)"""
    # Header: "AREAV1.0" (8) + padding até 0x54 + struct.pack("<IH", offset, n)
    header = b"AREAV1.0" + b"\0" * (0x54 - 8) + offset.to_bytes(4, "little") + len(fichas).to_bytes(2, "little")
    # As fichas começam em 'offset'. Cada ficha ocupa 0x110 bytes.
    # ficha em offset + 0x80 (8 bytes), conv em offset + 0x48 (8 bytes)
    # Precisamos preencher até offset + 0x110 * n
    total_size = offset + 0x110 * len(fichas)
    data = bytearray(total_size)
    data[:len(header)] = header
    for i, (ficha_bytes, conv_bytes) in enumerate(fichas):
        base = offset + 0x110 * i
        f = ficha_bytes.ljust(8, b"\0")[:8]
        c = conv_bytes.ljust(8, b"\0")[:8]
        data[base + 0x80:base + 0x88] = f
        data[base + 0x48:base + 0x50] = c
    return bytes(data)


# Caso comum: uma área válida com duas fichas
dados_comum = {"area1": make_area(0x100, [(b"FICHA1", b"CONV1"), (b"FICHA2", b"CONV2")])}
assert gente_das_areas(MockL(dados_comum)) == [
    ("area1", "ficha1", "conv1"),
    ("area1", "ficha2", "conv2"),
]

# Lista vazia: l.nomes retorna vazio
assert gente_das_areas(MockL({})) == []

# Área com header inválido (não é AREAV1.0) - deve ser pulada
dados_header_invalido = {"areaX": b"INVALID\0" + b"\0" * 100}
assert gente_das_areas(MockL(dados_header_invalido)) == []

# Limite: n = 0 (área válida mas sem fichas)
dados_n_zero = {"area0": make_area(0x100, [])}
assert gente_das_areas(MockL(dados_n_zero)) == []

# Limite: n = 1 (uma ficha só)
dados_n_um = {"area1": make_area(0x100, [(b"FICHA1", b"CONV1")])}
assert gente_das_areas(MockL(dados_n_um)) == [("area1", "ficha1", "conv1")]

# Strings com 8 bytes exatos (sem null terminador no meio)
dados_8bytes = {"area8": make_area(0x100, [(b"12345678", b"ABCDEFGH")])}
assert gente_das_areas(MockL(dados_8bytes)) == [("area8", "12345678", "abcdefgh")]

# Múltiplas áreas válidas
dados_multi = {
    "areaA": make_area(0x100, [(b"FA", b"CA")]),
    "areaB": make_area(0x200, [(b"FB", b"CB")]),
}
resultado_multi = gente_das_areas(MockL(dados_multi))
assert len(resultado_multi) == 2
assert ("areaa", "fa", "ca") in resultado_multi
assert ("areab", "fb", "cb") in resultado_multi

# Área com header válido mas offset aponta fora (não testa crash, só que não explode)
# O código não valida limites, então assumimos dados bem formados

print("CERTO")
