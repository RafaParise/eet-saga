import struct

import provar_furia_longe as fl


def ficha(efeitos, conhecida=True):
    """ficha V1 com a magia conhecida SPCL321 e os efeitos dados, no formato longo"""
    b = bytearray(0x2D4) + (b"SPCL321\0" + bytes(4) if conhecida else b"")
    b[0x33] = 1
    struct.pack_into("<II", b, 0x2C4, len(b), len(efeitos))
    for r in efeitos:
        e = bytearray(264)
        e[0x8C:0x8C + len(r)] = r
        b += e
    return bytes(b)


def test_a_magia_conhecida_nao_conta_como_furia_acesa():
    assert fl.furia_na(ficha([])) == 0 and fl.furia_na(ficha([b"UVX"])) == 0 and fl.furia_na(ficha([b"Spcl321", b"UVX"])) == 1


def test_sem_a_furia_na_ficha_nao_ha_prova_e_sem_o_fim_o_jogo_caiu():
    boa, tudo = {"zhalim": True, "gardus": True}, ["comeca", "salvo", "espera 0", "fim"]
    assert fl.julgar(tudo, True, boa, False)[0] == 0 and fl.julgar(tudo, False, {}, False)[0] == 0
    assert fl.julgar(tudo[:-1], True, boa, True)[0] == 1
    assert fl.julgar(tudo[:-1], True, boa, False)[0] == 2  # de pe e sem o fim: foi a espera que acabou
    for f in ({}, {"zhalim": True}, {"zhalim": True, "gardus": False}):
        assert fl.julgar(tudo, True, f, False)[0] == 2
    assert fl.julgar(["comeca"], True, boa, False)[0] == 2 and fl.julgar([], False, {}, True)[0] == 2


def test_so_o_controle_vai_sem_furia_e_so_o_fora_nao_carrega():
    texto = {n: " ".join(x for _, x in fl.fases(*c)) for n, c in fl.CASOS.items()}
    assert ["SPCL321" in texto[n] for n in ("fora", "carrega", "controle")] == [True, True, False]
    assert ["LoadGame" in texto[n] for n in ("fora", "carrega", "controle")] == [False, True, True]
    assert all(sum(ms for ms, x in fl.fases(*c) if "espera" in x) > 60000 for c in fl.CASOS.values())  # a Furia dura 60 s


def test_a_espera_cobre_as_fases():
    depois = [next(i for i, (_, x) in enumerate(f) if "'salvo'" in x) for f in (fl.fases(*c) for c in fl.CASOS.values())]
    precisa = max(sum(ms for ms, _ in fl.fases(*c)[i + 1:]) for c, i in zip(fl.CASOS.values(), depois)) / 1000
    assert fl.PASSOS.count("log:UVREF.fim") * 40 > precisa * 1.5
