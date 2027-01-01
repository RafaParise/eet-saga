from funcao import fala_original


class MockJ:
    def __init__(self, data):
        self._data = data

    def dado(self, nome):
        return self._data


def mock_t(x):
    return x * 2


# Caso comum: estado válido, retorna (r, t(r))
# n=3, o=32, estado=1 -> offset = 32 + 16*1 = 48, r=999
# buffer precisa ter pelo menos 52 bytes (offset 48 + 4)
# offset 0-7: padding, 8-11: n=3, 12-15: o=32, 16-47: padding (32 bytes), 48-51: r=999
b_comum = (
    b"\x00" * 8
    + (3).to_bytes(4, "little")
    + (32).to_bytes(4, "little")
    + b"\x00" * 32
    + (999).to_bytes(4, "little")
    + b"\x00" * 4
)
assert fala_original(MockJ(b_comum), mock_t, "teste", 1) == (999, 1998)

# Limite inferior: estado = 0 (primeiro elemento)
# n=3, o=32, estado=0 -> offset = 32, r=111
# buffer precisa ter pelo menos 36 bytes (offset 32 + 4)
# offset 0-7: padding, 8-11: n=3, 12-15: o=32, 16-31: padding (16 bytes), 32-35: r=111
b_estado_zero = (
    b"\x00" * 8
    + (3).to_bytes(4, "little")
    + (32).to_bytes(4, "little")
    + b"\x00" * 16
    + (111).to_bytes(4, "little")
    + b"\x00" * 4
)
assert fala_original(MockJ(b_estado_zero), mock_t, "teste", 0) == (111, 222)

# Limite superior válido: estado = n - 1 (último elemento)
# n=3, o=32, estado=2 -> offset = 32 + 16*2 = 64, r=777
# buffer precisa ter pelo menos 68 bytes (offset 64 + 4)
# offset 0-7: padding, 8-11: n=3, 12-15: o=32, 16-63: padding (48 bytes), 64-67: r=777
b_ultimo = (
    b"\x00" * 8
    + (3).to_bytes(4, "little")
    + (32).to_bytes(4, "little")
    + b"\x00" * 48
    + (777).to_bytes(4, "little")
    + b"\x00" * 4
)
assert fala_original(MockJ(b_ultimo), mock_t, "teste", 2) == (777, 1554)

# Limite: estado == n (fora do range, retorna None)
# n=3, estado=3 -> estado >= n, retorna None
b_limite_n = (
    b"\x00" * 8
    + (3).to_bytes(4, "little")
    + (32).to_bytes(4, "little")
    + b"\x00" * 48
)
assert fala_original(MockJ(b_limite_n), mock_t, "teste", 3) is None

# Limite: estado > n (fora do range, retorna None)
# n=3, estado=4 -> estado >= n, retorna None
assert fala_original(MockJ(b_limite_n), mock_t, "teste", 4) is None

# Dado vazio: j.dado retorna None -> retorna None
assert fala_original(MockJ(None), mock_t, "teste", 0) is None

# Dado vazio: j.dado retorna bytes vazios -> retorna None
assert fala_original(MockJ(b""), mock_t, "teste", 0) is None

# n = 0 (lista vazia), qualquer estado >= 0 retorna None
b_n_zero = b"\x00" * 8 + (0).to_bytes(4, "little") + (32).to_bytes(4, "little")
assert fala_original(MockJ(b_n_zero), mock_t, "teste", 0) is None

# estado negativo: -1 < n (True), então não retorna None
# offset = o + 16 * (-1) = 32 - 16 = 16 (lê antes do array)
# não levanta ValueError, apenas lê o que estiver no offset 16
b_negativo = (
    b"\x00" * 8
    + (3).to_bytes(4, "little")
    + (32).to_bytes(4, "little")
    + (42).to_bytes(4, "little")  # no offset 16
    + b"\x00" * 28
)
# estado=-1 lê no offset 16, onde colocamos 42
assert fala_original(MockJ(b_negativo), mock_t, "teste", -1) == (42, 84)

print("CERTO")
