import struct

import quem_recebeu as q


def ficha(*efs):
    f = bytearray(0x2D4)
    struct.pack_into("<2I", f, 0x2C4, 0x2D4, len(efs))
    for op, a, b, nome in efs:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        struct.pack_into("<2i", e, 0x14, a, b)
        e[0x8C:0x8C + len(nome)] = nome.encode()
        f += e
    return bytes(f)


def gam(tmp_path, *fichas):
    g = bytearray(0x100 + 0x160 * len(fichas))
    struct.pack_into("<2I", g, 0x20, 0x100, len(fichas))
    for k, f in enumerate(fichas):
        o = 0x100 + 0x160 * k
        struct.pack_into("<H", g, o + 2, k)
        struct.pack_into("<2I", g, o + 4, len(g), len(f))
        g[o + 0xC0:o + 0xC2] = b"P" + str(k).encode()
        g += f
    (tmp_path / "BALDUR.gam").write_bytes(g)
    return [str(tmp_path), "aura", "--iguais", "2"]


def test_iguais_passa_e_ignora_a_conta_do_motor(tmp_path, capsys):
    assert q.main(gam(tmp_path, ficha((0, 4, 0, "AURA"), (318, 0, 0, "AURA")), ficha((0, 4, 0, "AURA"), (0, 9, 0, "OUTRO")))) == 0
    assert "0 P0: 0(4,0)" in capsys.readouterr().out


def test_um_sem_um_efeito_reprova(tmp_path):
    assert q.main(gam(tmp_path, ficha((0, 4, 0, "AURA"), (232, 0, 0, "AURA")), ficha((0, 4, 0, "AURA")))) == 1


def test_so_uma_pessoa_com_o_feitico_reprova_e_sem_save_e_2(tmp_path):
    assert q.main(gam(tmp_path, ficha((0, 4, 0, "AURA")), ficha())) == 1
    assert q.main([str(tmp_path / "nada"), "aura"]) == 2
