from funcao import mago


def _u32(b, offset):
    return int.from_bytes(b[offset:offset+4], "little")


def _u16(b, offset):
    return int.from_bytes(b[offset:offset+2], "little")


def _ficha_base(tamanho=3000):
    b = bytearray(tamanho)
    ko = 0x300
    io = 0x500
    mo = 0x800
    for i, val in enumerate((ko, 0, io, 0, mo, 0)):
        b[0x2A0 + 4*i:0x2A0 + 4*i + 4] = val.to_bytes(4, "little")
    return b, ko, io, mo


def _nome_esperado(i):
    return f"SPWI1{i + 1:02d}".encode().ljust(8, b"\x00")


def test_caso_comum():
    ficha, ko, io, mo = _ficha_base()
    out = mago(ficha)
    for i in range(12):
        nome = out[ko + 12 * i : ko + 12 * i + 8]
        assert nome == _nome_esperado(i)
    for i in range(17):
        nivel = _u16(out, io + 16 * i)
        tipo = _u16(out, io + 16 * i + 2)
        n = 4 if (nivel, tipo) == (0, 1) else 0
        assert (_u16(out, io + 16 * i + 2), _u16(out, io + 16 * i + 4)) == (n, n)
        assert (_u32(out, io + 16 * i + 8), _u32(out, io + 16 * i + 12)) == (0, n)
    for i in range(4):
        nome = out[mo + 12 * i : mo + 12 * i + 8]
        assert nome == _nome_esperado(i)
    assert _u32(out, 0x2A4) == 12
    assert _u32(out, 0x2B4) == 4


def test_if_branch_nivel_tipo_0_1():
    ficha, ko, io, mo = _ficha_base()
    ficha[io + 0:io + 2] = (0).to_bytes(2, "little")
    ficha[io + 2:io + 4] = (0).to_bytes(2, "little")
    ficha[io + 4:io + 6] = (0).to_bytes(2, "little")
    ficha[io + 6:io + 8] = (1).to_bytes(2, "little")
    ficha[io + 8:io + 12] = (0).to_bytes(4, "little")
    ficha[io + 12:io + 16] = (0).to_bytes(4, "little")
    out = mago(ficha)
    n = 4
    assert (_u16(out, io + 2), _u16(out, io + 4)) == (n, n)
    assert (_u32(out, io + 8), _u32(out, io + 12)) == (0, n)


def test_if_branch_outros():
    ficha, ko, io, mo = _ficha_base()
    ficha[io + 16:io + 18] = (1).to_bytes(2, "little")
    ficha[io + 18:io + 20] = (0).to_bytes(2, "little")
    ficha[io + 20:io + 22] = (0).to_bytes(2, "little")
    ficha[io + 22:io + 24] = (0).to_bytes(2, "little")
    ficha[io + 24:io + 28] = (0).to_bytes(4, "little")
    ficha[io + 28:io + 32] = (0).to_bytes(4, "little")
    out = mago(ficha)
    n = 0
    assert (_u16(out, io + 18), _u16(out, io + 20)) == (n, n)
    assert (_u32(out, io + 24), _u32(out, io + 28)) == (0, n)


def test_limite_nivel_tipo_exato():
    ficha, ko, io, mo = _ficha_base()
    ficha[io + 32:io + 34] = (0).to_bytes(2, "little")
    ficha[io + 34:io + 36] = (0).to_bytes(2, "little")
    ficha[io + 36:io + 38] = (0).to_bytes(2, "little")
    ficha[io + 38:io + 40] = (1).to_bytes(2, "little")
    ficha[io + 40:io + 44] = (0).to_bytes(4, "little")
    ficha[io + 44:io + 48] = (0).to_bytes(4, "little")
    out = mago(ficha)
    assert (_u16(out, io + 34), _u16(out, io + 36)) == (4, 4)


def test_limite_nivel_tipo_um_a_mais_nivel():
    ficha, ko, io, mo = _ficha_base()
    ficha[io + 48:io + 50] = (1).to_bytes(2, "little")
    ficha[io + 50:io + 52] = (0).to_bytes(2, "little")
    ficha[io + 52:io + 54] = (0).to_bytes(2, "little")
    ficha[io + 54:io + 56] = (1).to_bytes(2, "little")
    ficha[io + 56:io + 60] = (0).to_bytes(4, "little")
    ficha[io + 60:io + 64] = (0).to_bytes(4, "little")
    out = mago(ficha)
    assert (_u16(out, io + 50), _u16(out, io + 52)) == (0, 0)


def test_limite_nivel_tipo_um_a_mais_tipo():
    ficha, ko, io, mo = _ficha_base()
    ficha[io + 64:io + 66] = (0).to_bytes(2, "little")
    ficha[io + 66:io + 68] = (0).to_bytes(2, "little")
    ficha[io + 68:io + 70] = (0).to_bytes(2, "little")
    ficha[io + 70:io + 72] = (2).to_bytes(2, "little")
    ficha[io + 72:io + 76] = (0).to_bytes(4, "little")
    ficha[io + 76:io + 80] = (0).to_bytes(4, "little")
    out = mago(ficha)
    assert (_u16(out, io + 66), _u16(out, io + 68)) == (0, 0)


def test_limite_nivel_tipo_um_a_menos_nivel():
    ficha, ko, io, mo = _ficha_base()
    ficha[io + 80:io + 82] = (0).to_bytes(2, "little")
    ficha[io + 82:io + 84] = (0).to_bytes(2, "little")
    ficha[io + 84:io + 86] = (0).to_bytes(2, "little")
    ficha[io + 86:io + 88] = (0).to_bytes(2, "little")
    ficha[io + 88:io + 92] = (0).to_bytes(4, "little")
    ficha[io + 92:io + 96] = (0).to_bytes(4, "little")
    out = mago(ficha)
    assert (_u16(out, io + 82), _u16(out, io + 84)) == (0, 0)


def test_loop_12_vezes_ko():
    ficha, ko, io, mo = _ficha_base()
    out = mago(ficha)
    assert out[ko + 12*11 : ko + 12*11 + 8] == _nome_esperado(11)
    assert out[ko + 12*12 : ko + 12*12 + 8] == b"\x00" * 8


def test_loop_17_vezes_io():
    ficha, ko, io, mo = _ficha_base()
    out = mago(ficha)
    assert _u16(out, io + 16*16 + 2) == 0
    assert _u16(out, io + 16*17 + 2) == 0


def test_loop_4_vezes_mo():
    ficha, ko, io, mo = _ficha_base()
    out = mago(ficha)
    assert out[mo + 12*3 : mo + 12*3 + 8] == _nome_esperado(3)
    assert out[mo + 12*4 : mo + 12*4 + 8] == b"\x00" * 8


def test_valores_fixos_2a4_2b4():
    ficha, ko, io, mo = _ficha_base()
    out = mago(ficha)
    assert _u32(out, 0x2A4) == 12
    assert _u32(out, 0x2B4) == 4


test_caso_comum()
test_if_branch_nivel_tipo_0_1()
test_if_branch_outros()
test_limite_nivel_tipo_exato()
test_limite_nivel_tipo_um_a_mais_nivel()
test_limite_nivel_tipo_um_a_mais_tipo()
test_limite_nivel_tipo_um_a_menos_nivel()
test_loop_12_vezes_ko()
test_loop_17_vezes_io()
test_loop_4_vezes_mo()
test_valores_fixos_2a4_2b4()

print("CERTO")
