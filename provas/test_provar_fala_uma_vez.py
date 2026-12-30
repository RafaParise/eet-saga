"""testes do provar_fala_uma_vez.py, sem abrir o jogo (parise-linux, 30/12/2026)"""
import gerar_fala_uma_vez as q
import provar_fala_uma_vez as v
from test_gerar_fala_uma_vez import TRES, tudo


def test_contador_em_cada_abertura_e_na_final_com_o_nome_da_conversa():
    p, lida, *_ = tudo(TRES)
    d = v.contar(q.escrever({"x": p, "outra": p})[0], {"x": p, "outra": p}, {"x": lida, "outra": lida})
    assert "UVN@" not in d and "SAY @" not in d
    assert d.count('IncrementGlobal("UVNX_F"') == 1 and d.count('IncrementGlobal("UVNOUTRA_F"') == 1 and d.count('IncrementGlobal("UVNX_') == 4
    assert "REPLACE" not in v.contar("", {"x": p}, {"x": lida}, como_hoje=True)


def test_julgar():
    p, *_ = tudo(TRES)
    assert v.julgar("x", p, {0: 1, 1: 1, 2: 1, "F": 3}, 3)[1]
    for ruim in ({0: 2, 1: 1, 2: 1, "F": 3}, {0: 1, 1: 1, "F": 3}, {0: 1, 1: 1, 2: 1, "F": 1}, {}):
        assert not v.julgar("x", p, ruim, 3)[1]


def test_cena_fala_o_numero_certo_de_vezes_e_a_vizinha_uma():
    c = " ".join(x[1] for x in v.cena(lambda s: s, ("a1", "b1"), lambda n: 3))
    assert c.count("diz minsc a1") == 3 and c.count("diz dynaheir b1") == 1 and c.count("SaveGame") == 1


def test_cada_ordem_espera_a_conversa_anterior_fechar():
    fases = [x[1] for x in v.cena(lambda s: s, ("a1",), lambda n: 2)]
    assert all(x.startswith(v.VEZ) for x in fases if "diz " in x or "SaveGame" in x)
    assert sum("uvPede()" in x for x in fases) == 3


def test_o_engasgo_nao_empilha_ordens():
    """o relogio pula 20 s com a conversa aberta: a ordem seguinte so sai depois de ela fechar"""
    import shutil
    import subprocess
    import pytest
    import provar_registro_primeiro as r
    lua = shutil.which("lua") or shutil.which("luajit")
    if not lua:
        pytest.skip("sem lua")
    programa = """
    agora, aberta, uvN, uvQ, ordens, juntas = 0, 0, 1, 0, 0, 0
    function Infinity_GetClockTicks() return agora end
    function uvLog() end
    worldPlayerDialogChoices = {}
    worldScreen = {StepDialog = function() aberta = aberta - 1 end}
    """ + r.FALA + v.ESPERA + """
    function fala() """ + v.VEZ + """ uvPede() ordens = ordens + 1 if aberta > 0 then juntas = juntas + 1 end aberta = 2 end
    for q = 1, 4000 do
      agora = agora + (q % 90 == 0 and 20000 or 33)
      if aberta > 0 and q % 7 == 0 then uvFala() end
      if uvN <= 6 and agora >= uvQ then uvN, uvQ = uvN + 1, agora + 900 fala() end
    end
    print(ordens, juntas, uvFim)
    """
    saida = subprocess.run([lua, "-"], input=programa, capture_output=True, text=True, timeout=20)
    assert saida.stdout.split() == ["6", "0", "12"], saida.stderr


def test_na_loja_a_resposta_e_o_sim():
    import provar_registro_primeiro as r
    assert "Choices[1].marker" in v.ACEITA and "Choices[n].marker" in r.FALA and v.ACEITA != r.FALA


def test_duas_provas_nao_usam_a_mesma_copia(tmp_path):
    um = v.reservar(tmp_path / "_prova-x", tmp_path / "travas")
    assert um and v.reservar(tmp_path / "_prova-x", tmp_path / "travas") is None
    assert v.reservar(tmp_path / "_prova-y", tmp_path / "travas")
    um.close()
    assert v.reservar(tmp_path / "_prova-x", tmp_path / "travas")
