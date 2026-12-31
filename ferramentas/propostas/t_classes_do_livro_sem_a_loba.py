from funcao import sem_a_loba

def pack_i(buf, off, val):
    buf[off:off+4] = val.to_bytes(4, "little")
def pack_h(buf, off, val):
    buf[off:off+2] = val.to_bytes(2, "little")
def unpack_h(buf, off):
    return int.from_bytes(buf[off:off+2], "little")

def make_itm(e, n, count, base_offset, entries):
    max_offset = max([e] + [off for off, _, _ in entries]) if entries else e
    size = max(max_offset + 48, 256)
    base = bytearray(b"ITM " + b"\0" * (size - 4))
    pack_i(base, 0x64, base_offset)
    pack_h(base, 0x68, count)
    pack_i(base, 0x6A, e)
    pack_h(base, 0x6E, 0)
    pack_h(base, 0x70, n)
    for offset, is_uvloba, idx in entries:
        if is_uvloba:
            base[offset:offset+2] = b"\xb1\0"
            base[offset+20:offset+26] = b"UVLOBA"
        else:
            base[offset:offset+2] = b"\x00\0"
            base[offset+20:offset+26] = b"OUTRO"
        pack_h(base, base_offset + 56 * idx + 0x20, idx)
    return base

# Caso comum: ITM sem UVLOBA - retorna igual
assert sem_a_loba(b"ITM " + b"\0" * 200) == b"ITM " + b"\0" * 200

# Lista vazia (bytes vazio) - retorna vazio
assert sem_a_loba(b"") == b""

# Texto vazio (nao e bytes) - retorna igual (comportamento atual)
assert sem_a_loba("") == ""

# Nao-ITM: cabecalho diferente - retorna igual
assert sem_a_loba(b"ABCD" + b"\0" * 100) == b"ABCD" + b"\0" * 100

# ITM valido sem entradas (e=256, n=0, count=0, len=256)
base = make_itm(256, 0, 0, 0, [])
assert sem_a_loba(bytes(base)) == bytes(base)

# ITM com uma entrada UVLOBA (deve remover)
base = make_itm(200, 1, 1, 0, [(200, True, 0)])
resultado = sem_a_loba(bytes(base))
assert len(resultado) == len(base) - 48
assert unpack_h(resultado, 0x70) == 0

# ITM com duas entradas UVLOBA (ambas removidas)
base = make_itm(200, 2, 1, 0, [(200, True, 1), (248, True, 0)])
resultado = sem_a_loba(bytes(base))
assert len(resultado) == len(base) - 96
assert unpack_h(resultado, 0x70) == 0

# Limite: e exatamente no final (len(b) - e == 48) - uma entrada
base = make_itm(200, 1, 0, 0, [(200, True, 0)])
base = base[:248]
resultado = sem_a_loba(bytes(base))
assert len(resultado) == 200

# Limite: e com uma entrada a menos (len(b) - e == 47) - zero entradas
base = make_itm(200, 1, 0, 0, [(200, True, 0)])
base = base[:247]
resultado = sem_a_loba(bytes(base))
assert len(resultado) == len(base)

# Limite: e com uma entrada a mais (len(b) - e == 96) - duas entradas
base = make_itm(200, 2, 0, 0, [(200, True, 1), (248, True, 0)])
base = base[:296]
resultado = sem_a_loba(bytes(base))
assert len(resultado) == len(base) - 96

# Entrada com 0xb100 mas nome diferente - nao remove
base = make_itm(200, 1, 0, 0, [(200, False, 0)])
resultado = sem_a_loba(bytes(base))
assert len(resultado) == len(base)

# Entrada com nome UVLOBA mas bytes diferentes - nao remove
base = make_itm(200, 1, 0, 0, [(200, False, 0)])
base[200:202] = b"\x00\0"
base[220:226] = b"UVLOBA"
resultado = sem_a_loba(bytes(base))
assert len(resultado) == len(base)

print("CERTO")
