"""medir_regras_sorte: as contas, sem abrir o jogo"""
import medir_regras_sorte as m

LIVRO = {"antes": (1032, 223843), "resiste": (930, 223843), "dificil": (739, 249999), "facil": (730, 249999)}


def linhas(s=LIVRO, fraco=((1, -1, 1), (3, -1, 2)), niveis=(250000, 500000)):
    return {x[0].split(":")[0]: x for x in m.comparar(s, fraco, niveis)}


def test_o_que_segue_o_livro_sai_igual():
    assert all(x[3] for x in linhas().values())


def test_o_jogo_que_guarda_tudo_e_diferente():
    s = {**LIVRO, "dificil": (739, 2223843)}
    assert linhas(s)["um nivel por vez"][2:] == (2223843, False)


def test_sem_salvamento_no_20_e_diferente_e_magia_que_nao_saiu_fica_sem_medida():
    assert not linhas({**LIVRO, "dificil": (730, 249999), "facil": (730, 249999)})["salvamento impossivel"][3]
    assert linhas({**LIVRO, "resiste": (1032, 223843)})["resistencia de 50%"][2] is None


def test_dano_do_golpe_fraco():
    log = "UVREF ETAPA fraca\nUVREF REG ^0xff000000Fulana^-: ^0xffbed7d7Roll:1  +DamageMod:0  +Hand bonus:0 (+Melee bonus 0) +Strength:-1  +Hated Race:0^- // ^0xffOgro^-: Fulana causou 1 de dano em Ogro"
    assert m.golpes(log, "Fulana") == [(1, -1, 1)] and linhas(fraco=())["acerto causa ao menos 1 (dado 1, Forca -1)"][2] is None


def test_as_quatro_paradas_tem_save():
    assert sum("SaveGame" in x for _, x in m.fases()) == len(m.PARADAS) and sum(x.startswith("saves:") for x in m.passos()) == 4


def test_magia_que_nao_pede_salvamento_fica_sem_medida():
    x = linhas({**LIVRO, "dificil": (730, 249999), "facil": (530, 249999)})
    assert x["salvamento impossivel"][2] is None and x["salvamento facilimo"][2] is None
