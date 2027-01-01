from funcao import magia


def test_padrao():
    r = magia()
    assert len(r) == 202
    assert r[0:8] == b"SPL V1  "
    assert r[8:12] == b"\xFF\xFF\xFF\xFF"
    assert r[12:16] == b"\xFF\xFF\xFF\xFF"
    assert r[0x1C:0x1E] == b"\x04\x00"
    assert r[0x1E:0x22] == b"\x00\x00\x00\x00"
    assert r[0x34:0x38] == b"\x01\x00\x00\x00"
    assert r[0x50:0x54] == b"\xFF\xFF\xFF\xFF"
    assert r[0x54:0x58] == b"\xFF\xFF\xFF\xFF"
    assert r[0x64:0x6E] == b"\x72\x00\x00\x00\x01\x00\x9A\x00\x00\x00"
    assert r[0x72] == 1
    assert r[0x74] == 4
    assert r[0x7E] == 5
    assert r[0x80:0x86] == b"\x01\x00\x01\x00\x00\x00"
    assert r[0x90:0x94] == b"\x01\x00\x00\x00"
    assert r[0x9A:0x9C] == (91).to_bytes(2, "little")
    assert r[0x9C] == 1
    assert r[0x9D] == 0
    assert int.from_bytes(r[0x9E:0xA2], "little", signed=True) == 100
    assert int.from_bytes(r[0xA2:0xA6], "little", signed=True) == 0
    assert r[0xA6] == 0
    assert r[0xA7] == 0
    assert r[0xA8:0xAC] == b"\x58\x02\x00\x00"
    assert r[0xAC] == 100


def test_efeito_zero():
    r = magia(efeito=0)
    assert r[0x9A:0x9C] == b"\x00\x00"


def test_efeito_max_ushort():
    r = magia(efeito=65535)
    assert r[0x9A:0x9C] == b"\xFF\xFF"


def test_valor_negativo():
    r = magia(valor=-1)
    assert int.from_bytes(r[0x9E:0xA2], "little", signed=True) == -1


def test_valor_min_int():
    r = magia(valor=-2147483648)
    assert int.from_bytes(r[0x9E:0xA2], "little", signed=True) == -2147483648


def test_valor_max_int():
    r = magia(valor=2147483647)
    assert int.from_bytes(r[0x9E:0xA2], "little", signed=True) == 2147483647


def test_tipo_negativo():
    r = magia(tipo=-5)
    assert int.from_bytes(r[0xA2:0xA6], "little", signed=True) == -5


def test_tipo_max_int():
    r = magia(tipo=2147483647)
    assert int.from_bytes(r[0xA2:0xA6], "little", signed=True) == 2147483647


def test_combinacao_extremos():
    r = magia(efeito=65535, valor=-2147483648, tipo=2147483647)
    assert r[0x9A:0x9C] == b"\xFF\xFF"
    assert int.from_bytes(r[0x9E:0xA2], "little", signed=True) == -2147483648
    assert int.from_bytes(r[0xA2:0xA6], "little", signed=True) == 2147483647


def test_tamanho_fixo():
    for e, v, t in [(1, 1, 1), (91, 100, 0), (65535, -1, -1)]:
        assert len(magia(e, v, t)) == 202


def test_header_sempre_igual():
    r = magia(123, 456, 789)
    assert r[0:8] == b"SPL V1  "
    assert r[8:12] == b"\xFF\xFF\xFF\xFF"
    assert r[12:16] == b"\xFF\xFF\xFF\xFF"


def test_offset_0x1C_eh_4():
    r = magia()
    assert r[0x1C] == 4
    assert r[0x1D] == 0


def test_offset_0x34_eh_1():
    r = magia()
    assert r[0x34] == 1
    assert r[0x35] == 0
    assert r[0x36] == 0
    assert r[0x37] == 0


def test_offset_0x64_valores():
    r = magia()
    assert r[0x64] == 0x72
    assert r[0x65] == 0x00
    assert r[0x66] == 0x00
    assert r[0x67] == 0x00
    assert r[0x68] == 0x01
    assert r[0x69] == 0x00
    assert r[0x6A] == 0x9A
    assert r[0x6B] == 0x00
    assert r[0x6C] == 0x00
    assert r[0x6D] == 0x00


def test_offset_0x72_0x74_0x7E():
    r = magia()
    assert r[0x72] == 1
    assert r[0x74] == 4
    assert r[0x7E] == 5


def test_offset_0x80_0x86():
    r = magia()
    assert r[0x80:0x86] == b"\x01\x00\x01\x00\x00\x00"


def test_offset_0x90_0x94():
    r = magia()
    assert r[0x90:0x94] == b"\x01\x00\x00\x00"


def test_offset_0x9A_estrutura():
    r = magia()
    assert r[0x9A] == 91
    assert r[0x9B] == 0
    assert r[0x9C] == 1
    assert r[0x9D] == 0


def test_offset_0x9E_valor_100():
    r = magia()
    assert r[0x9E] == 100
    assert r[0x9F] == 0
    assert r[0xA0] == 0
    assert r[0xA1] == 0


def test_offset_0xA2_tipo_0():
    r = magia()
    assert r[0xA2] == 0
    assert r[0xA3] == 0
    assert r[0xA4] == 0
    assert r[0xA5] == 0


def test_offset_0xA6_0xA7_zero():
    r = magia()
    assert r[0xA6] == 0
    assert r[0xA7] == 0


def test_offset_0xA8_0xAC_600():
    r = magia()
    assert r[0xA8] == 0x58
    assert r[0xA9] == 0x02
    assert r[0xAA] == 0x00
    assert r[0xAB] == 0x00


def test_offset_0xAC_eh_100():
    r = magia()
    assert r[0xAC] == 100


def test_argumentos_explicitos_sobrescrevem_defaults():
    r = magia(efeito=91, valor=100, tipo=0)
    assert r[0x9A:0x9C] == (91).to_bytes(2, "little")
    assert int.from_bytes(r[0x9E:0xA2], "little", signed=True) == 100
    assert int.from_bytes(r[0xA2:0xA6], "little", signed=True) == 0


def test_tamanho_bytearray_exato():
    r = magia()
    assert len(r) == 0x72 + 0x28 + 0x30


def test_offset_h_calculado():
    r = magia()
    h = 0x72
    assert r[h] == 1
    assert r[h + 2] == 4
    assert r[h + 0xC] == 5


def test_struct_pack_into_h_mais_0x1E():
    r = magia()
    h = 0x72
    assert r[h + 0x1E:h + 0x22] == b"\x01\x00\x00\x00"


def test_struct_pack_into_0x9A():
    r = magia(efeito=123, valor=456, tipo=789)
    assert r[0x9A:0x9C] == (123).to_bytes(2, "little")
    assert r[0x9C] == 1
    assert r[0x9D] == 0
    assert int.from_bytes(r[0x9E:0xA2], "little", signed=True) == 456
    assert int.from_bytes(r[0xA2:0xA6], "little", signed=True) == 789
    assert r[0xA6] == 0
    assert r[0xA7] == 0
    assert r[0xA8:0xAC] == (600).to_bytes(4, "little")


def test_s_0xAC_eh_100_constante():
    r = magia(valor=999)
    assert r[0xAC] == 100


test_padrao()
test_efeito_zero()
test_efeito_max_ushort()
test_valor_negativo()
test_valor_min_int()
test_valor_max_int()
test_tipo_negativo()
test_tipo_max_int()
test_combinacao_extremos()
test_tamanho_fixo()
test_header_sempre_igual()
test_offset_0x1C_eh_4()
test_offset_0x34_eh_1()
test_offset_0x64_valores()
test_offset_0x72_0x74_0x7E()
test_offset_0x80_0x86()
test_offset_0x90_0x94()
test_offset_0x9A_estrutura()
test_offset_0x9E_valor_100()
test_offset_0xA2_tipo_0()
test_offset_0xA6_0xA7_zero()
test_offset_0xA8_0xAC_600()
test_offset_0xAC_eh_100()
test_argumentos_explicitos_sobrescrevem_defaults()
test_tamanho_bytearray_exato()
test_offset_h_calculado()
test_struct_pack_into_h_mais_0x1E()
test_struct_pack_into_0x9A()
test_s_0xAC_eh_100_constante()
print("CERTO")
