"""imoen_no_save.py sobre um save montado a mao: acha no .gam e na area guardada, e le a variavel propria (01/01/2027)"""
import struct
import zlib

import imoen_no_save as m


def cre(nome, **var):
    c = bytearray(0x2D4)
    c[0x33] = 1
    c[0x280:0x280 + len(nome)] = nome.encode()
    c[0x248:0x24F] = b"BDIMOEN"
    struct.pack_into("<II", c, 0x2C4, 0x2D4, len(var) + 1)
    c += bytes(264)  # um efeito que nao e variavel
    for k, v in var.items():
        e = bytearray(264)
        struct.pack_into("<I", e, 8, 187)
        struct.pack_into("<I", e, 0x14, v)
        e[0xA0:0xA0 + len(k)] = k.encode()
        c += e
    return bytes(c)


def save(pasta, fora, na_area):
    g = bytearray(0x200)
    struct.pack_into("<II", g, 0x20, 0x200, 0)
    struct.pack_into("<II", g, 0x30, 0x200, 1)
    r = bytearray(352)
    struct.pack_into("<II", r, 4, 0x200 + 352, len(fora))
    struct.pack_into("<HH", r, 0x20, 7, 9)
    (pasta / "BALDUR.gam").write_bytes(g + r + fora)
    d = bytearray(0x200)
    struct.pack_into("<IH", d, 0x54, 0x200, 1)
    a = bytearray(272)
    struct.pack_into("<II", a, 0x88, 0x200 + 272, len(na_area))
    z, nome = zlib.compress(bytes(d + a + na_area)), b"BD0103.are\0"
    (pasta / "BALDUR.SAV").write_bytes(b"SAV V1.0" + struct.pack("<I", len(nome)) + nome + struct.pack("<II", 1, len(z)) + z)


def test_acha_as_duas_e_diz_quem_tem_a_marca(tmp_path, capsys):
    save(tmp_path, cre("IMOEN2"), cre("imoen2", **{"K#PARTYSOD": 1}))
    x = m.procura(tmp_path, "imoen2")
    assert [(c["onde"], c["area"], c["proprias"]) for c in x] == [("fora da equipe", "", {}), ("area guardada", "BD0103", {"K#PARTYSOD": 1})]
    assert x[0]["ponto"] == (7, 9) and x[1]["roteiro"] == "BDIMOEN"
    assert m.main([str(tmp_path)]) == 0 and m.main([str(tmp_path), "--nome", "minsc"]) == 1
