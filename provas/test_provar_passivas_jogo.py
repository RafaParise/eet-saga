import struct

import provar_passivas_jogo as j


def ficha(raca, *efs):
    b = bytearray(0x2D4)
    b[0x272] = raca
    struct.pack_into("<II", b, 0x2C4, len(b), len(efs))
    for op, magia in efs:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        e[0x8C:0x94] = magia.encode().ljust(8, b"\0")
        b += e
    return bytes(b)


def test_a_folga_separa_a_regra_do_jogo_sem_o_teste():
    assert j.cabe(20, 18, 0.9) and j.cabe(20, 6, 0.3) and j.cabe(6, 0, 0)
    assert not j.cabe(20, 0, 0.9) and not j.cabe(20, 0, 0.3) and not j.cabe(20, 18, 0.3) and not j.cabe(20, 6, 0.9) and not j.cabe(6, 1, 0)


def test_conta_quem_resistiu_e_ignora_quem_sumiu():
    gente = [("a", "SPWI936", "elfo"), ("b", "SPWI936", "elfo"), ("c", "SPWI936", "elfo"), ("d", "SPWI936", "humano")]
    antes = {"a": ficha(2), "b": ficha(2), "c": ficha(2), "d": ficha(1)}
    depois = {"a": ficha(2, (5, "SPWI936")), "b": ficha(2, (5, "OUTRA"), (142, "SPWI936")), "d": ficha(1, (5, "SPWI936"))}
    assert j.contar(gente, antes, depois) == {("SPWI936", "elfo"): (1, 2), ("SPWI936", "humano"): (0, 1)}


def test_sem_efeito_no_humano_nao_ha_prova():
    contas = {("IWIN169", "elfo"): (8, 8), ("IWIN169", "humano"): (4, 4)}
    assert [ok for ok, _ in j.julgar(contas)] == [None, False]
    contas["IWIN169", "humano"] = (0, 4)
    assert [ok for ok, _ in j.julgar(contas)] == [True, True]  # 8 de 8 com 90% sai 43% das vezes

