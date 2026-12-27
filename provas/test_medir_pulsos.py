"""medir_pulsos.py: as contas e os arquivos, de mentira; a partida e a prova de verdade."""
import struct

import medir_pulsos as m


def test_projetil_so_muda_o_intervalo_e_o_contador():
    b = bytearray(768)
    b[:8] = b"PRO V1.0"
    struct.pack_into("<H", b, 8, 3)
    n = m.projetil(bytes(b), 250)
    assert [i for i in range(768) if n[i] != b[i]] == [0x210, 0x216] and n[0x216] == 250


def test_numero_livre_le_hexa_e_decimal():
    assert m.livre("IDS V1.0\r\n0x0001 ARROW\r\n0x215 UVMIVIS\r\n12 X\r\n") == 0x216


def test_magia_aponta_para_o_projetil_e_acerta_quem_esta_na_area():
    b = m.magia(0x216)
    assert struct.unpack_from("<H", b, 0x72 + 0x26)[0] == 0x217 and b[0x9A + 2] == 2


def test_conta_os_efeitos_de_cada_magia():
    b = bytearray(0x2D4 + 0x108 * 3)
    struct.pack_into("<II", b, 0x2C4, 0x2D4, 3)
    for i, x in enumerate((b"UVPU10", b"uvpu10", b"SPWI212")):
        b[0x2D4 + 0x108 * i + 0x8C:0x2D4 + 0x108 * i + 0x8C + len(x)] = x
    assert m.contar(bytes(b)) == {"UVPU10": 2, "SPWI212": 1}


def test_julga_pelo_que_mais_recebeu():
    casos = m.julgar({0: {"UVPU10": 10, "UVPU120": 80, "UVPU250": 1}, 1: {"UVPU10": 7, "UVPU120": 120}})
    assert casos == [(10, 10, True), (120, 120, True), (250, 1, False)]
