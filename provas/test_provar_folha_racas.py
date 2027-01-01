import struct

import provar_folha_racas as f


def ficha():
    b = bytearray(0x2D4 + 80)
    struct.pack_into("<I", b, 0x2B8, 0x2D4)
    b[0x2D4:0x2D4 + 76] = b"\xff" * 76
    return bytes(b)


def test_veste_poe_o_item_na_vaga_e_a_tabela_no_fim():
    b = f.veste(ficha(), [("HELM01", f.ELMO), ("SW1H01", f.ARMA)])
    o, n = struct.unpack_from("<II", b, 0x2BC)
    assert n == 2 and b[o:o + 6] == b"HELM01" and b[o + 20:o + 26] == b"SW1H01" and len(b) == o + 40
    vagas = struct.unpack_from("<38h", b, 0x2D4)
    assert vagas[f.ELMO] == 0 and vagas[f.ARMA] == 1 and vagas.count(-1) == 36


def test_nomes_nao_se_repetem_e_cabem_no_arquivo():
    ns = [f.nome_de(g, ln, c) for g in range(24) for ln in range(4) for c in range(15)]
    assert len(set(ns)) == len(ns) and max(map(len, ns)) <= 8


def test_gnomo_ao_lado_do_anao_e_todas_as_racas():
    assert sorted(f.ORDEM) == list(range(15)) and abs(f.ORDEM.index(2) - f.ORDEM.index(4)) == 1


def casas(n):
    """as casas da 1a linha da foto, na ordem"""
    import re
    return [int(x) for x in re.findall(r"CreateCreature\(.*?\[(\d+)\.", next(c for _, c in f.fases(1, 0, n) if "CreateCreature" in c))]


def test_quinze_racas_ficam_onde_sempre_ficaram():
    assert casas(15) == [f.MEIO[0] + 50 * (c - 7) for c in range(15)]


def test_poucas_racas_ficam_largas_centradas_e_dentro_do_corte():
    for n in (1, 2, 7, 8):
        x = casas(n)
        assert len(x) == n and abs(sum(x) / n - f.MEIO[0]) <= 1 and max(x) - min(x) <= 700
        assert all(b - a >= 99 for a, b in zip(x, x[1:]))
