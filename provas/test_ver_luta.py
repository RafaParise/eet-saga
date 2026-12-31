import struct
import zlib

import ver_luta as v

LOG = """INFO: LUA: UVREF luta
INFO: LUA: UVREF DIARIO Madae: Sofre 11 de dano corte de Kaira (5 de dano resistido)
INFO: LUA: UVREF luta
INFO: LUA: UVREF luta
INFO: LUA: UVREF DIARIO Tazok: Kaira causou 9 de dano em Madae
INFO: LUA: UVREF DIARIO Tazok: Morreu
INFO: LUA: UVREF DIARIO Tazok: Morra...
"""


def test_soma_os_dois_jeitos_de_dizer_o_dano_e_marca_a_hora():
    assert v.diario(LOG) == ({"Madae": [20, 2, 2, 6]}, [(6, "Tazok")], 6)


def test_le_as_criaturas_do_save():
    cre = bytearray(0x2D4) + b"RING99".ljust(20, b"\0")
    struct.pack_into("<hH", cre, 0x24, 1, 400)
    cre[0x280:0x286] = b"Madae2"
    struct.pack_into("<II", cre, 0x2BC, 0x2D4, 1)
    are = bytearray(0x60 + 0x110) + cre
    struct.pack_into("<IH", are, 0x54, 0x60, 1)
    are[0x60 + 0x80:0x60 + 0x85] = b"UVCH5"
    struct.pack_into("<HH", are, 0x60 + 0x20, 1104, 528)
    struct.pack_into("<II", are, 0x60 + 0x88, 0x60 + 0x110, len(cre))
    z, nome = zlib.compress(bytes(are)), b"BG2600.ARE\0"
    sav = b"SAV V1.0" + struct.pack("<I", len(nome)) + nome + struct.pack("<II", len(are), len(z)) + z
    (n, b), = v.arquivos(sav)
    assert n == "bg2600.are" and v.criaturas(b) == [("UVCH5", "Madae2", (1104, 528), 1, 400, ["RING99"])]


def test_pasta_vazia_nao_passa_por_boa(tmp_path):
    assert v.main([str(tmp_path)]) == 2


def test_diz_quem_bateu_em_quem():
    log = "UVREF DIARIO Mago 1: Sofreu 40 de dano esmagamento de Paladino (20 de dano bonus)\nUVREF DIARIO X: Paladino causou 3 de dano em Belhifet"
    assert v.autores(log) == {"Paladino": {"Mago 1": 40, "Belhifet": 3}}
