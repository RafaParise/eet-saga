"""provar_perda_de_nivel: o julgamento e o roteiro, sem abrir o jogo (os modulos do projeto entram como imitacao)"""
import struct
import sys
import types

import provar_perda_de_nivel as m

FICHA = (223000, 8, 79, 13)  # experiencia, nivel, vida maxima, TAC0
C, A, E = m.vaga(m.CONTROLE), m.vaga(m.ACAO), m.vaga(m.EFEITO)


def fichas(baixou_a=(0, 8, 79, 13), baixou_e=(0, 7, 70, 14), recarregou=None, controle=FICHA):
    antes = {C: FICHA, A: FICHA, E: FICHA}
    b = {C: FICHA, A: baixou_a, E: baixou_e}
    r = recarregou or b
    d = {C: controle, A: FICHA, E: (223000, 7, 70, 14)}
    return {"antes": antes, "baixou": b, "recarregou": r, "devolveu": d}


def botoes(**muda):
    base = {f: {C: False, A: False, E: False} for f in ("antes", "baixou", "recarregou", "devolveu")}
    base["controle"] = {C: True, A: False, E: False}
    for chave, valor in muda.items():
        fase, quem = chave.split("_")
        base[fase][{"c": C, "a": A, "e": E}[quem]] = valor
    return base


MARCAS = {"antes": False, "baixou": False, "recarregou": False, "devolveu": False}


def texto(linhas):
    return {(q, mom): r for q, mom, r in linhas}


def test_diz_nivel_fica_e_nivel_cai_por_jeito():
    linhas, ruim, sem = m.julgar(fichas(), MARCAS, botoes(devolveu_e=True))
    x = texto(linhas)
    assert x[(m.PESSOAS[m.ACAO], "depois de baixar")].startswith("nivel fica")
    assert x[(m.PESSOAS[m.EFEITO], "depois de baixar")].startswith("nivel cai")
    assert x[(m.PESSOAS[m.EFEITO], "vida maxima e TAC0 depois de baixar")] == "mudou vida maxima, TAC0"
    assert x[(m.PESSOAS[m.ACAO], "botao de subir com a experiencia de antes devolvida")] == "botao nao aparece antes da hora"
    assert not ruim and not sem and m.saida(linhas, ruim, sem) == 0


def test_botao_antes_da_hora_so_com_a_experiencia_igual_a_de_antes():
    linhas, ruim, sem = m.julgar(fichas(), MARCAS, botoes(devolveu_a=True))
    assert texto(linhas)[(m.PESSOAS[m.ACAO], "botao de subir com a experiencia de antes devolvida")] == "botao aparece antes da hora"
    x = texto(m.julgar(fichas(), MARCAS, botoes(devolveu_e=True))[0])
    assert x[(m.PESSOAS[m.EFEITO], "botao de subir com a experiencia de antes devolvida")].startswith("botao aparece para devolver o nivel perdido (nivel no save: 7")
    f = fichas()
    f["devolveu"][A] = (100000, 8, 79, 13)
    x = texto(m.julgar(f, MARCAS, botoes(devolveu_a=True))[0])
    assert x[(m.PESSOAS[m.ACAO], "botao de subir com a experiencia de antes devolvida")].startswith("SEM MEDIDA (a experiencia nao voltou")


def test_caso_falso_controle_que_muda_reprova_dizendo_onde():
    linhas, ruim, sem = m.julgar(fichas(controle=(223000, 7, 70, 14)), MARCAS, botoes())
    assert m.saida(linhas, ruim, sem) == 1 and "devolveu" in ruim[0] and m.CONTROLE in ruim[0]


def test_caso_falso_botao_do_controle_aceso_sem_experiencia_reprova():
    linhas, ruim, sem = m.julgar(fichas(), MARCAS, botoes(baixou_c=True))
    assert m.saida(linhas, ruim, sem) == 1 and "'baixou'" in ruim[0]


def test_leitura_vazia_e_sem_prova_nunca_zero():
    assert m.saida(*m.julgar({}, {}, {})) == 2
    assert m.saida([], [], []) == 2
    assert m.saida(*m.julgar(fichas(), MARCAS, {})) == 2


def test_recarga_que_nao_aconteceu_e_sem_prova():
    linhas, ruim, sem = m.julgar(fichas(), dict(MARCAS, recarregou=True), botoes())
    assert m.saida(linhas, ruim, sem) == 2 and "recarga" in sem[0]
    assert texto(linhas)[(m.PESSOAS[m.ACAO], "depois de recarregar")].startswith("SEM MEDIDA")


def test_recarga_que_muda_o_nivel_aparece_na_linha():
    rec = {C: FICHA, A: (0, 7, 70, 14), E: (0, 7, 70, 14)}
    x = texto(m.julgar(fichas(recarregou=rec), MARCAS, botoes())[0])
    assert x[(m.PESSOAS[m.ACAO], "depois de baixar")].startswith("nivel fica")
    assert x[(m.PESSOAS[m.ACAO], "depois de recarregar")].startswith("nivel cai")


def test_experiencia_que_nao_baixa_e_sem_medida():
    linhas, ruim, sem = m.julgar(fichas(baixou_a=FICHA), MARCAS, botoes())
    assert texto(linhas)[(m.PESSOAS[m.ACAO], "depois de baixar")].startswith("SEM MEDIDA") and m.saida(linhas, ruim, sem) == 2


def test_leitura_do_botao_sem_prova_de_que_funciona():
    b = botoes()
    b["controle"][C] = False
    x = texto(m.julgar(fichas(), MARCAS, b)[0])
    assert x[(m.PESSOAS[m.ACAO], "botao de subir com a experiencia de antes devolvida")].startswith("SEM MEDIDA (a leitura do botao")


def test_le_o_botao_do_log():
    log = "x\nUVREF botao antes 0=false 1=false 2=false 3=false 4=true 5=false\nUVREF botao antes 0=false 1=false 2=false 3=false 4=false 5=false\n"
    assert m.ler_botoes(log) == {"antes": {i: False for i in range(6)}}


def test_botao_do_motor_vem_em_0_e_1():
    assert m.ler_botoes("UVREF botao controle 0=0 1=0 2=0 3=1 4=0 5=0\n")["controle"][3] is True
    assert m.ler_botoes("UVREF botao antes 0=0 1=0 2=0 3=0 4=0 5=0\n")["antes"][3] is False


def test_efeito_104_e_permanente(monkeypatch):
    molde = bytearray(0x9A + 48)
    struct.pack_into("<HBBiiBBI", molde, 0x9A, 104, 1, 0, -5, 0, 0, 0, 600)
    monkeypatch.setattr(m, "mv", lambda: types.SimpleNamespace(des=types.SimpleNamespace(magia=lambda *a: bytes(molde))))
    op, _, _, valor, _, tempo, _, dura = struct.unpack_from("<HBBiiBBI", m.magias(5)["UVPNMENO"], 0x9A)
    assert (op, valor, tempo, dura) == (104, -5, 1, 0)


def imitar():
    """os modulos do projeto, de mentira, so com o que o roteiro usa"""
    r = types.SimpleNamespace(eval_=lambda a: f"uvA([[{a}]])", MOTOR="-- motor\n")
    p = types.SimpleNamespace(PRONTO="")
    v = types.SimpleNamespace(ABRE="abre ")
    sys.modules["medir_regras_vida"] = types.SimpleNamespace(r=r, p=p, v=v)


def test_cada_parada_tem_o_seu_save_e_a_recarga_vem_depois_do_baixou():
    imitar()
    xp = {"UVT2": 1, "UVT3": 223000, "UVT4": 200000}
    fs, ps = m.fases(xp), m.passos(xp)
    assert sum("SaveGame" in x for _, x in fs) == len(m.PARADAS) == sum(x.startswith("saves:") for x in ps)
    i = ps.index("saves:baixou,1")
    assert ps[i + 1].startswith("log:UVREF.fase.") and "clique:LOAD/LOAD_BUTTON" in ps and ps.index("clique:LOAD/LOAD_BUTTON") < ps.index("saves:recarregou,1")
    assert ps.index("log:UVREF.botao.controle") > ps.index("saves:devolveu,1")
    lua = m.lua(xp)
    assert 'AddXPObject("UVT3",-223000)' in lua and "Infinity_CanLevelUp(5)" in lua and 'AddXPObject("UVT2",5000000)' in lua
    assert lua.index(m.MARCA) > lua.index('AddXPObject("UVT3",-223000)')
