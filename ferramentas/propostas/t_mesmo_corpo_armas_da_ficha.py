from funcao import armas_da_ficha


def item_mock(codigo: str) -> bytes:
    """Mock do item: devolve estrutura ITM com tipo e código nos offsets esperados."""
    if codigo == "sw1h01":
        return b"ITM " + b"\0" * 24 + (100).to_bytes(2, "little") + b"\0\0\0\0" + b"SW" + b"\0" * 8
    if codigo == "bow01":
        return b"ITM " + b"\0" * 24 + (200).to_bytes(2, "little") + b"\0\0\0\0" + b"BW" + b"\0" * 8
    if codigo == "sw1h02":
        return b"ITM " + b"\0" * 24 + (300).to_bytes(2, "little") + b"\0\0\0\0" + b"AX" + b"\0" * 8
    if codigo == "staff01":
        return b"ITM " + b"\0" * 24 + (400).to_bytes(2, "little") + b"\0\0\0\0" + b"ST" + b"\0" * 8
    return b"XXX " + b"\0" * 40


def monta_ficha(lugares: int, onde: int, slots: list[int], codigos: list[bytes]) -> bytes:
    """Monta bytes da ficha: cabeçalho + array de 4 slots + dados dos itens.
    codigos[k] = código do item no índice k do array de itens."""
    b = bytearray(2000)
    b[0x2B8:0x2C0] = lugares.to_bytes(4, "little") + onde.to_bytes(4, "little")
    pos_slots = lugares + 18
    for i, s in enumerate(slots):
        b[pos_slots + 2*i:pos_slots + 2*i + 2] = s.to_bytes(2, "little", signed=True)
    for k, cod in enumerate(codigos):
        if k >= 0:
            pos = onde + 20 * k
            b[pos:pos + len(cod)] = cod
    return bytes(b)


# Caso comum: 4 armas válidas (slots 0,1,2,3 apontam para itens 0,1,2,3)
b = monta_ficha(0x100, 0x200, [0, 1, 2, 3], [b"sw1h01", b"bow01", b"sw1h02", b"staff01"])
r = armas_da_ficha(b, item_mock)
assert r == [(100, "SW"), (200, "BW"), (300, "AX"), (400, "ST")]

# Lista vazia: todos os slots -1
b = monta_ficha(0x100, 0x200, [-1, -1, -1, -1], [])
r = armas_da_ficha(b, item_mock)
assert r == []

# Limite k >= 0: k = -1 (não entra), k = 0 (entra), k = 1 (entra)
# slots[1]=0 -> item 0 (sw1h01), slots[2]=1 -> item 1 (bow01)
b = monta_ficha(0x100, 0x200, [-1, 0, 1, -1], [b"sw1h01", b"bow01", b"", b""])
r = armas_da_ficha(b, item_mock)
assert r == [(100, "SW"), (200, "BW")]

# Item não é ITM (prefixo diferente) -> não entra na lista
b = monta_ficha(0x100, 0x200, [0, 1, -1, -1], [b"sw1h01", b"bow01", b"", b""])
def item_nao_itm(codigo: str) -> bytes:
    return b"XXX " + b"\0" * 40
r = armas_da_ficha(b, item_nao_itm)
assert r == []

# Item ITM mas tipo no limite (0 e 65535) - usa mocks específicos
b = monta_ficha(0x100, 0x200, [0, 1, -1, -1], [b"sw1h01", b"bow01", b"", b""])
def item_tipo_zero(codigo: str) -> bytes:
    if codigo == "sw1h01":
        return b"ITM " + b"\0" * 24 + (0).to_bytes(2, "little") + b"\0\0\0\0" + b"SW" + b"\0" * 8
    if codigo == "bow01":
        return b"ITM " + b"\0" * 24 + (1).to_bytes(2, "little") + b"\0\0\0\0" + b"BW" + b"\0" * 8
    return b"XXX " + b"\0" * 40
def item_tipo_max(codigo: str) -> bytes:
    if codigo == "sw1h01":
        return b"ITM " + b"\0" * 24 + (65535).to_bytes(2, "little") + b"\0\0\0\0" + b"SW" + b"\0" * 8
    if codigo == "bow01":
        return b"ITM " + b"\0" * 24 + (65534).to_bytes(2, "little") + b"\0\0\0\0" + b"BW" + b"\0" * 8
    return b"XXX " + b"\0" * 40
r = armas_da_ficha(b, item_tipo_zero)
assert r == [(0, "SW"), (1, "BW")]
r = armas_da_ficha(b, item_tipo_max)
assert r == [(65535, "SW"), (65534, "BW")]

# Código do item com 2 chars, strip remove \0 e espaço
b = monta_ficha(0x100, 0x200, [0, -1, -1, -1], [b"sw1h01", b"", b"", b""])
def item_cod_com_lixo(codigo: str) -> bytes:
    if codigo == "sw1h01":
        return b"ITM " + b"\0" * 24 + (50).to_bytes(2, "little") + b"\0\0\0\0" + b"SW\0 " + b"\0" * 8
    return b"XXX " + b"\0" * 40
r = armas_da_ficha(b, item_cod_com_lixo)
assert r == [(50, "SW")]

# Slot aponta para índice fora do range dos códigos (onde + 20*k além do buffer) -> item() recebe vazio
b = bytearray(2000)
b[0x2B8:0x2C0] = (0x100).to_bytes(4, "little") + (0x200).to_bytes(4, "little")
pos_slots = 0x100 + 18
for i, s in enumerate([5, -1, -1, -1]):
    b[pos_slots + 2*i:pos_slots + 2*i + 2] = s.to_bytes(2, "little", signed=True)
r = armas_da_ficha(bytes(b), item_mock)
assert r == []

print("CERTO")
