"""medir_regras_combate: a leitura da conta que o motor escreve de cada golpe, sem abrir o jogo"""
import medir_regras_combate as m

QUEM = {"Fulana": "ladrao", "Beltrano": "guerreiro"}
CAB = "INFO: LUA: UVREF "


def golpe(nome, dado, mao="Right", pericia=0, forca=0, acerta=False, onde="Range:0"):
    x = f"^0xff000000{nome}^-: ^0xffbed7d7Roll:{dado} +Luck:0 +SpecialAC:0  +{mao}:{pericia} (+Weapon Bonus 0+Proficiency {pericia}+STR {forca}+STREX 0) +Invisible:0  +Invisible Target:0  +{onde}^-"
    return x + (f" // {nome}: Roll:3  +DamageMod:0  +Hand bonus:0 (+Proficiency 2) +Strength:{forca} // Ogro: {nome} causou 5 de dano em Ogro" if acerta else "")


def log(etapa, *gs):
    return f"{CAB}ETAPA {etapa}\n" + "\n".join(f"{CAB}REG {g}" for g in gs) + "\n"


def test_le_a_conta_e_quem_acertou():
    g = m.registro(log("nu", golpe("Fulana", 6, pericia=-3), golpe("Beltrano", 1), golpe("Beltrano", 20, acerta=True)) , QUEM)
    assert [(x[1], x[2]["Roll"], x[3]) for x in g] == [("ladrao", 6, False), ("guerreiro", 1, False), ("guerreiro", 20, True)]
    assert g[0][2]["Proficiency"] == -3 and g[0][2]["Invisible Target"] == 0 and g[2][4]["DamageMod"] == 0


def test_o_golpe_de_quem_nao_e_da_prova_nao_conta():
    assert m.registro(log("nu", golpe("Vigilante", 6)), QUEM) == []


def test_o_1_que_acerta_e_o_20_que_erra_aparecem():
    linhas = {x[0]: x for x in m.comparar(m.registro(log("nu", golpe("Fulana", 1, acerta=True), golpe("Fulana", 20)), QUEM))}
    assert linhas["o 1 erra sempre"][3] is False and linhas["o 20 acerta sempre"][3] is False


def test_sem_golpe_nao_ha_medida():
    assert all(x[2] is None for x in m.comparar([]))


def arremesso(forca):
    return ("Beltrano: Roll:12 +HitMod:0  +Right:1 (+Weapon Bonus 0+Proficiency 0+" + (f"STR {forca}+STREX 0+" if forca else "") + "Dex 1+Missile 0+Racial 0+Effects 0) +Range:-8")


def test_forca_no_arremesso():
    for forca, certo in ((3, True), (0, False)):
        x = {x[0]: x for x in m.comparar(m.registro(log("arremesso", arremesso(forca)), QUEM))}["adaga arremessada, Forca no acerto"]
        assert x[2:] == ({"guerreiro": [forca]}, certo)


def test_a_multa_das_duas_armas_sai_da_diferenca():
    uma = "Beltrano: Roll:9 +HitMod:2  +{}:{} (+Weapon Bonus {}+Proficiency 2+STR 3+STREX 0+Melee bonus 0+Racial 0+Effects 0Estilo de Duas Armas 4Estilo de Duas Armas 8) +Invisible:0"
    g = m.registro(log("duas", uma.format("Right", 1, 0), uma.format("Left", -2, 1)), QUEM)
    assert (m.multa(g, "Right"), m.multa(g, "Left")) == ({"guerreiro": [-4]}, {"guerreiro": [-8]})


def test_a_camera_e_a_foto_seguem_cada_etapa():
    assert all(f"foto:{x}" in " ".join(m.passos()) for x in m.ETAPAS)


def test_dano_sem_jogada_e_acerto_automatico():
    so_dano = golpe("Beltrano", 9, acerta=True).split(" // ", 1)[1]
    g = m.registro(log("cegos", golpe("Beltrano", 9)) + log("atordoado", so_dano, so_dano), QUEM)
    assert [(x[0], "Roll" in x[2], x[3]) for x in g] == [("cegos", True, False), ("atordoado", False, True), ("atordoado", False, True)]
    assert {x[0]: x for x in m.comparar(g)}["alvo atordoado"][2:] == ("2 de 2 golpes acertaram sem jogada", False)


def test_atordoado_e_a_ultima_etapa():
    assert m.ETAPAS[-1] == "atordoado" and [x for x in m.passos() if x.startswith("foto:") and x[5:] in m.ETAPAS] == [f"foto:{x}" for x in m.ETAPAS]
