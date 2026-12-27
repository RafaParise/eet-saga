"""provar_convidado_luta: a comparacao e o Legado no save, sem abrir o jogo"""
import copy
import struct

import provar_convidado_luta as m

LOG = "UVREF acao pausa 0 vida 12\nUVREF pausado true\nUVREF acao andou 23 vida 12\nUVREF ia false\nUVREF ia true\nUVREF acao minsc 3 vida 12\nUVREF acao dynaheir 3 vida 5\nUVREF acao sozinho 0 vida 12\nUVREF acao ligado 134 vida 12\n"


def boa():
    dyn = {"equipe": False, "ea": 3, "lugar": (1, 1), "itens": {"POTN37": 6, "BOOK": 1}, "magias": {"SPWI112": 3}}
    minsc = {"equipe": False, "ea": 3, "lugar": (5, 5), "itens": {}, "magias": {}}
    seis = {f"P{i}": {"equipe": True, "ea": 2} for i in range(6)}
    s = {q: {"inimigos": {"Ogre": 176, "TROLL01": 242}, "quem": {**copy.deepcopy(seis), "DYNAHEIR": copy.deepcopy(dyn), "MINSC": copy.deepcopy(minsc)}} for q in m.PARADAS}
    s["cansados"]["quem"]["DYNAHEIR"]["magias"] = {"SPWI112": 0}
    for i, q in enumerate(m.PARADAS):
        s[q]["inimigos"]["Ogre"] -= 10 * (i >= m.PARADAS.index("minsc")) + 5 * (i >= m.PARADAS.index("dynaheir")) + 9 * (i >= m.PARADAS.index("magia"))
        s[q]["quem"]["DYNAHEIR"]["itens"]["POTN37"] -= i >= m.PARADAS.index("pocao")
        s[q]["quem"]["DYNAHEIR"]["magias"]["SPWI112"] -= i >= m.PARADAS.index("magia")
        if i >= m.PARADAS.index("andou"):
            s[q]["quem"]["MINSC"]["lugar"] = (9, 9)
    return s


def test_partida_certa():
    assert m.comparar(boa(), LOG) == []


def test_sem_o_legado_nao_prova():
    s = boa()
    s["antes"]["inimigos"]["Ogre"] = 32
    assert m.comparar(s, LOG)[0].startswith("SEM PROVA")


def test_cada_ordem_desobedecida_aparece():
    for q, onde, muda in (("minsc", "alvo clicado", lambda s: s["minsc"]["inimigos"].update(Ogre=176)),
                          ("minsc", "quem nao foi clicado", lambda s: s["minsc"]["inimigos"].update(TROLL01=200)),
                          ("pocao", "pocao", lambda s: s["pocao"]["quem"]["DYNAHEIR"]["itens"].update(POTN37=6)),
                          ("magia", "magia escolhida", lambda s: s["magia"]["quem"]["DYNAHEIR"]["magias"].update(SPWI112=3)),
                          ("andou", "solta a pausa", lambda s: s["andou"]["quem"]["MINSC"].update(lugar=(5, 5)))):
        s = boa()
        muda(s)
        assert any(onde in x for x in m.comparar(s, LOG)), (q, onde)


def test_andar_em_pausa_reprova():
    andou = "UVREF acao pausa 23 vida 12\nUVREF acao pausa 0 vida 12\n"
    assert any("em pausa" in x for x in m.comparar(boa(), andou + LOG))
    assert any("em pausa" in x for x in m.comparar(boa(), LOG.replace("pausado true", "pausado false")))


def test_roteiro_que_nao_desliga_reprova():
    assert any("sozinho" in x for x in m.comparar(boa(), LOG.replace("sozinho 0", "sozinho 134")))
    assert any("nao lutou" in x for x in m.comparar(boa(), LOG.replace("ligado 134", "ligado 0")))


def test_legado_cria_ou_liga_a_variavel_uma_vez():
    g = bytearray(0x100)
    struct.pack_into("<II", g, 0x38, 0x100, 0)
    um = m.legado(bytes(g))
    assert struct.unpack_from("<I", um, 0x3C)[0] == 1 and um.count(b"BD_NIGHTMARE_MODE") == 1 and m.legado(um) == um


def test_a_barra_fica_dentro_da_tela():
    assert m.botao(0) == "190,557" and m.botao(9) == "632,557"


def test_a_magia_proibida_volta_ao_que_era(tmp_path):
    (tmp_path / "override").mkdir()
    f, antes = tmp_path / "override/SPWI112.spl", bytes(0x72)
    f.write_bytes(antes)
    volta = m.proibir(tmp_path)
    assert struct.unpack_from("<I", f.read_bytes(), 0x1E)[0] == 0x3FC0 and len(f.read_bytes()) == len(antes)
    volta()
    assert f.read_bytes() == antes


def test_a_ordem_guardada_na_pausa_e_certa():
    log = LOG.replace("UVREF pausado true", "UVREF acao pausa 23 vida 12\n" * 22 + "UVREF pausado true")
    assert m.comparar(boa(), log) == []


def test_o_roteiro_automatico_fica_desligado_durante_as_ordens():
    nomes = [x[0] for x in m.fases()]
    assert "ToggleAI" in m.fases()[nomes.index("surge")][3] and nomes.index("surge") < nomes.index("minsc")


def test_o_golpe_do_guarda_no_trol_nao_reprova():
    s, log = boa(), LOG
    s["dynaheir"]["inimigos"].update(TROLL01=200)
    guarda = log + "\nREG ^0xff112233Trol^-: Vigilante causou 7 de dano em Trol // Ogro: Dynaheir causou 5 de dano em Ogro"
    assert m.comparar(s, guarda) == []
    assert any("nao foi clicado" in x for x in m.comparar(s, guarda + "\nTrol: Dynaheir causou 3 de dano em Trol"))
