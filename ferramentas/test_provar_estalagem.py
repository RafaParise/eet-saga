import struct

import provar_estalagem as p


def test_tabela_junta_os_dois_componentes():
    t = p.tabela()
    assert len(t) == 10 and t["ajanti"] == ("bg2301", 376, 690) and t["eldoth"][0] == "bg2303"
    assert len({v for v in t.values()}) == 10  # ninguem em cima de ninguem


def test_conferir_quer_a_pessoa_viva_no_andar_certo():
    t = {"faldor": ("bg2302", 696, 690)}
    assert p.conferir(t, [("faldorn", "bg2302", 700, 690, 9)])[0][0]
    for z in (("faldorn", "bg1600", 646, 2882, 9), ("faldorn", "bg2302", 700, 690, 0), ("faldorn", "bg2302", 1200, 690, 9)):
        assert not p.conferir(t, [z])[0][0]
    assert not p.conferir(t, [])[0][0]


def test_carisma_neutro_muda_um_byte_so_e_so_no_protagonista():
    g = bytearray(3000)
    struct.pack_into("<I", g, 0x20, 200)  # a equipe
    struct.pack_into("<I", g, 200 + 4, 700)  # a ficha do protagonista
    g[700 + 0x23E] = 7
    novo = p.com_carisma(bytes(g))
    assert novo[700 + 0x23E] == 12 and [i for i in range(3000) if novo[i] != g[i]] == [700 + 0x23E]
