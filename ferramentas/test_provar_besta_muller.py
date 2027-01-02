"""python3 -m pytest -q test_provar_besta_muller.py"""
import re
import shutil
import subprocess

import pytest

import provar_besta_muller as p

LINHAS = ["comeca", "gravou 1.", p.PEDIU, "falas 6", "gravou 2.", "fim"]
ANTES = {"Player1": ["sw1h01"], p.LEVA: [p.ANTIGA]}
CERTO = {"Player1": ["sw1h01", p.NOVA], p.LEVA: []}


def saida(linhas=LINHAS, antes=ANTES, depois=CERTO):
    return p.julgar(linhas, antes, depois)[0]


def test_a_melhorada_com_o_player1_e_o_certo():
    assert saida() == 0


def test_o_defeito_de_fabrica_reprova_e_diz_com_quem_ficou():
    s, texto = p.julgar(LINHAS, ANTES, ANTES)
    assert s == 1 and f"{p.NOVA} com ninguem; {p.ANTIGA} com {p.LEVA}" in texto[0]


@pytest.mark.parametrize("depois", [
    {"Player1": [], p.LEVA: []},                                # sumiu
    {"Player1": [], p.LEVA: [p.NOVA]},                          # com outro
    {"Player1": [p.NOVA, p.NOVA], p.LEVA: []},                  # repetida
    {"Player1": [p.NOVA], p.LEVA: [p.ANTIGA]},                  # a antiga sobrou
])
def test_reprova(depois):
    assert saida(depois=depois) == 1


@pytest.mark.parametrize("muda", [
    {"linhas": LINHAS[:-1]}, {"antes": None}, {"depois": None}, {"antes": {"Player1": [p.ANTIGA]}}, {"depois": {"Player1": [p.NOVA]}},
    {"antes": {**ANTES, p.LEVA: []}}, {"antes": {**ANTES, "Player1": [p.NOVA]}}, {"linhas": [x for x in LINHAS if x != p.PEDIU]},
    {"linhas": [x.replace("falas 6", "falas 4") for x in LINHAS]}, {"linhas": [x for x in LINHAS if not x.startswith("falas")]},
])
def test_partida_que_nao_prova_nada_sai_2(muda):
    assert saida(**muda) == 2


def test_cinco_falas_depois_da_pergunta_bastam():
    assert saida([x.replace("falas 6", f"falas {p.DEPOIS}") for x in LINHAS]) == 0


def test_as_fases_gravam_antes_e_depois_da_conversa():
    t = [x for _, x in p.fases("e a besta?")]
    junto = "\n".join(t)
    assert "uvPede = [[e a besta?]]" in t[0] and junto.count("SaveGame(1)") == 2
    onde = {k: next(i for i, x in enumerate(t) if k in x) for k in ("GiveItemCreate", "IWD_CHAPTER", "gravou 1.", "COPSPIR", "StartDialogNoSet", "gravou 2.")}
    assert list(onde.values()) == sorted(onde.values())
    marcas = re.findall(r"log:UVREF\.(\S+)", p.PASSOS)
    assert all(any(re.search(m, f"uvLog('{x}')") or m in x for x in t) for m in marcas)


@pytest.mark.skipif(not shutil.which("luajit"), reason="sem luajit")
def test_o_lua_pergunta_da_besta_e_conta_as_falas_a_partir_dai():
    assert p.FALA != p.esp.FALA
    cena = """
Infinity_GetINIValue = function() return 0 end
local agora, log, clicou = 1000, {}, nil
Infinity_GetClockTicks = function() return agora end
Infinity_Log = function(x) log[#log + 1] = x end
worldScreen = {StepDialog = function() clicou = 'passo' end, OnDialogReplyClick = function(_, m) clicou = m end}
""" + p.p.lua({"besta": p.fases("e a besta?")}, p.FALA) + f"""
uvPede = 'e a besta?'
local function vez(ops) agora = agora + 1000 clicou = nil worldPlayerDialogChoices = ops uvFala() return clicou end
assert(vez({{}}) == 'passo' and uvFalas == 1)
assert(vez({{{{text = '1. e a besta?', marker = 1}}, {{text = 'b', marker = 2}}}}) == 1)
assert(log[1] == 'UVREF {p.PEDIU}' and uvFalas == 0)
assert(vez({{}}) == 'passo' and uvFalas == 1)
"""
    r = subprocess.run(["luajit", "-"], input=cena, capture_output=True, text=True, timeout=20)
    assert r.returncode == 0, r.stderr
