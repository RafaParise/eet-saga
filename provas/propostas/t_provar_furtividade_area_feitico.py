from funcao import feitico


def molde_padrao(tamanho=300):
    return bytes((i % 256) for i in range(tamanho))


def cabecalho_base():
    m = molde_padrao(0x9A)
    b = bytearray(m)
    b[0x68:0x6A] = (1).to_bytes(2, "little")
    b[0x6A:0x6E] = (0x9A).to_bytes(4, "little")
    b[0x6E:0x72] = b"\x00\x00\x00\x00"
    b[0x7E] = 5
    b[0x82:0x84] = (1).to_bytes(2, "little")
    b[0x90:0x94] = (0).to_bytes(2, "little") + b"\x00\x00"
    b[0x98:0x9A] = (1).to_bytes(2, "little")
    return bytes(b)


BASE = cabecalho_base()


def test_tamanho_saida_sem_efeitos():
    molde = molde_padrao()
    out = feitico(molde)
    assert len(out) == 0x9A


def test_tamanho_saida_com_efeitos():
    molde = molde_padrao()
    e1 = b"\x11\x22"
    e2 = b"\x33\x44\x55"
    out = feitico(molde, e1, e2)
    assert len(out) == 0x9A + len(e1) + len(e2)


def test_cabecalho_exato_sem_efeitos():
    molde = molde_padrao()
    out = feitico(molde)
    assert out[:0x9A] == BASE


def test_cabecalho_exato_com_efeitos():
    molde = molde_padrao()
    e1 = b"\x11\x22"
    e2 = b"\x33\x44\x55"
    out = feitico(molde, e1, e2)
    esperado = BASE[:0x90] + (2).to_bytes(2, "little") + b"\x00\x00" + BASE[0x94:0x98] + (1).to_bytes(2, "little")
    assert out[:0x9A] == esperado
    assert out[0x9A:] == e1 + e2


def test_lista_vazia_efeitos():
    molde = molde_padrao()
    out = feitico(molde)
    assert out[0x90:0x94] == b"\x00\x00\x00\x00"


def test_molde_exato_0x9A_bytes():
    molde = molde_padrao(0x9A)
    out = feitico(molde)
    assert len(out) == 0x9A
    assert out[:0x9A] == BASE


def test_molde_0x9A_mais_1_ignora_extra():
    molde = molde_padrao(0x9B)
    out = feitico(molde)
    assert len(out) == 0x9A
    assert out[:0x9A] == BASE


def test_um_efeito():
    molde = molde_padrao()
    e = b"\xFF" * 10
    out = feitico(molde, e)
    assert out[0x90:0x92] == b"\x01\x00"
    assert out[0x9A:] == e


def test_dois_efeitos():
    molde = molde_padrao()
    out = feitico(molde, b"x", b"y")
    assert out[0x90:0x92] == b"\x02\x00"
    assert out[0x9A:] == b"xy"


def test_dez_efeitos():
    molde = molde_padrao()
    efs = [bytes([i]) * 3 for i in range(10)]
    out = feitico(molde, *efs)
    assert out[0x90:0x92] == b"\x0A\x00"
    assert out[0x9A:] == b"".join(efs)


def test_efeito_vazio_conta_como_um():
    molde = molde_padrao()
    out = feitico(molde, b"")
    assert out[0x90:0x92] == b"\x01\x00"
    assert out[0x9A:] == b""


def test_efeitos_concatenados_na_ordem():
    molde = molde_padrao()
    e1 = b"AAA"
    e2 = b"BBB"
    e3 = b"CCC"
    out = feitico(molde, e1, e2, e3)
    assert out[0x9A:0x9A+3] == e1
    assert out[0x9A+3:0x9A+6] == e2
    assert out[0x9A+6:0x9A+9] == e3


def test_offset_0x68_valor_1():
    molde = molde_padrao()
    out = feitico(molde)
    assert out[0x68] == 1 and out[0x69] == 0


def test_offset_0x6A_valor_0x9A():
    molde = molde_padrao()
    out = feitico(molde)
    assert out[0x6A] == 0x9A and out[0x6B] == 0 and out[0x6C] == 0 and out[0x6D] == 0


def test_offset_0x6E_valor_zeros():
    molde = molde_padrao()
    out = feitico(molde)
    assert out[0x6E:0x72] == b"\x00\x00\x00\x00"


def test_offset_0x7E_valor_5():
    molde = molde_padrao()
    out = feitico(molde)
    assert out[0x7E] == 5


def test_offset_0x82_valor_1():
    molde = molde_padrao()
    out = feitico(molde)
    assert out[0x82] == 1 and out[0x83] == 0


def test_offset_0x90_valor_len_efs():
    molde = molde_padrao()
    out = feitico(molde, b"x", b"y", b"z")
    assert out[0x90] == 3 and out[0x91] == 0


def test_offset_0x92_valor_0():
    molde = molde_padrao()
    out = feitico(molde)
    assert out[0x92] == 0 and out[0x93] == 0


def test_offset_0x98_valor_1():
    molde = molde_padrao()
    out = feitico(molde)
    assert out[0x98] == 1 and out[0x99] == 0


def test_bytes_nao_escritos_mantem_molde():
    molde = molde_padrao()
    out = feitico(molde)
    escritos = {0x68, 0x69, 0x6A, 0x6B, 0x6C, 0x6D, 0x6E, 0x6F, 0x70, 0x71, 0x7E, 0x82, 0x83, 0x90, 0x91, 0x92, 0x93, 0x98, 0x99}
    for i in range(0x9A):
        if i not in escritos:
            assert out[i] == molde[i]


def test_valores_fixos_independentes_dos_efeitos():
    molde = molde_padrao()
    out0 = feitico(molde)
    out1 = feitico(molde, b"x")
    out2 = feitico(molde, b"x", b"y")
    for o in (out0, out1, out2):
        assert o[0x68:0x6A] == b"\x01\x00"
        assert o[0x6A:0x6E] == b"\x9A\x00\x00\x00"
        assert o[0x7E] == 5
        assert o[0x82:0x84] == b"\x01\x00"
        assert o[0x98:0x9A] == b"\x01\x00"


def test_len_efs_255():
    molde = molde_padrao()
    efs = [b"x"] * 255
    out = feitico(molde, *efs)
    assert out[0x90:0x92] == b"\xFF\x00"


def test_len_efs_256():
    molde = molde_padrao()
    efs = [b"x"] * 256
    out = feitico(molde, *efs)
    assert out[0x90:0x92] == b"\x00\x01"


test_tamanho_saida_sem_efeitos()
test_tamanho_saida_com_efeitos()
test_cabecalho_exato_sem_efeitos()
test_cabecalho_exato_com_efeitos()
test_lista_vazia_efeitos()
test_molde_exato_0x9A_bytes()
test_molde_0x9A_mais_1_ignora_extra()
test_um_efeito()
test_dois_efeitos()
test_dez_efeitos()
test_efeito_vazio_conta_como_um()
test_efeitos_concatenados_na_ordem()
test_offset_0x68_valor_1()
test_offset_0x6A_valor_0x9A()
test_offset_0x6E_valor_zeros()
test_offset_0x7E_valor_5()
test_offset_0x82_valor_1()
test_offset_0x90_valor_len_efs()
test_offset_0x92_valor_0()
test_offset_0x98_valor_1()
test_bytes_nao_escritos_mantem_molde()
test_valores_fixos_independentes_dos_efeitos()
test_len_efs_255()
test_len_efs_256()

print("CERTO")
