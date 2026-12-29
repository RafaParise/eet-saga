"""medir_regras_sorte: as contas, sem abrir o jogo"""
import medir_regras_sorte as m

LIVRO = {"antes": (1032, 223843), "meio": (930, 223843), "dificil": (739, 249999), "facil": (730, 249999), "negativo": (719, 249999)}
SALVA = ("salvamento 11", "salvamento 40", "salvamento 1", "salvamento 1 com +10 de bonus")


def linhas(s=LIVRO, fraco=((1, -1, 1), (3, -1, 2)), niveis=(250000, 500000)):
    return {x[0].split(":")[0]: x for x in m.comparar(s, fraco, niveis)}


def test_o_que_segue_o_livro_sai_igual():
    assert set(SALVA) < set(linhas()) and all(x[3] for x in linhas().values())


def test_o_jogo_que_guarda_tudo_e_diferente():
    s = {**LIVRO, "dificil": (739, 2223843)}
    assert linhas(s)["um nivel por vez"][2:] == (2223843, False)


def test_quem_nunca_salva_abaixo_de_zero_aparece():
    x = linhas({**LIVRO, "negativo": (530, 249999)})
    assert x[SALVA[3]][2:] == (0, False) and x["salvamento 1"][3]


def test_magia_que_nao_pede_salvamento_fica_sem_medida():
    x = linhas({**LIVRO, "meio": (832, 223843), "dificil": (632, 249999), "facil": (432, 249999), "negativo": (232, 249999)})
    assert all(x[n][2] is None for n in SALVA)


def test_dano_do_golpe_fraco():
    log = "UVREF ETAPA fraca\nUVREF REG ^0xff000000Fulana^-: ^0xffbed7d7Roll:1  +DamageMod:0  +Hand bonus:0 (+Melee bonus 0) +Strength:-1  +Hated Race:0^- // ^0xffOgro^-: Fulana causou 1 de dano em Ogro"
    assert m.golpes(log, "Fulana") == [(1, -1, 1)] and linhas(fraco=())["acerto causa ao menos 1 (dado 1, Forca -1)"][2] is None


def test_o_critico_dobra_e_nao_conta_no_minimo_de_1():
    dano = "Fulana: Roll:1  +DamageMod:0  +Strength:-1  +Hated Race:0 // Ogro: Fulana causou {} de dano em Ogro\n"
    log = "UVREF ETAPA fraca\nFulana: Roll:3 +Luck:0 // " + dano.format(1) + "Fulana: Roll:20 +Luck:0 // Fulana: Golpe Crítico // Fulana: Larz // " + dano.format(2) + "Fulana: Roll:9 +Luck:0 // " + dano.format(1)
    assert m.golpes(log, "Fulana") == [(1, -1, 1)] * 2
    assert m.golpes(log.replace("Golpe Crítico", "nada"), "Fulana") == [(1, -1, 1), (1, -1, 2), (1, -1, 1)]


def test_as_paradas_tem_save_e_as_magias_saem_uma_por_vez():
    assert sum("SaveGame" in x for _, x in m.fases()) == len(m.PARADAS) == sum(x.startswith("saves:") for x in m.passos())
    assert sum("uvGota" in x for _, x in m.fases()) == len(m.PARADAS) - 1 and "ApplySpellRES(\"UVRSALVA\"" in m.lua()
    assert m.lua().count(m.ESPERA) == len(m.fases())
