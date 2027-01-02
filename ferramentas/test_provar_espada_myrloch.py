"""python3 -m pytest -q test_provar_espada_myrloch.py"""
import re
import shutil
import struct
import subprocess
import zlib

import pytest

import provar_espada_myrloch as p

LINHAS = ["comeca", "gravou 1.", "pediu a balada", "CDDaen 6", "CDDaen 6", "CDDaen 0", "gravou 2.", "fim"]
ANTES = {"Player1": ["sw1h01"], p.BARDO: ["myrloch", "cddaen"]}
CERTO = {"Player1": ["sw1h01", "cdmyr", "cddaen2"], p.BARDO: []}
SEM_NADA = {"Player1": ["sw1h01"], p.BARDO: []}


def saida(linhas=LINHAS, antes=ANTES, depois=CERTO, area=None):
    return p.julgar(linhas, antes, depois, area or {"Telanis": []})[0]


def test_as_duas_com_o_player1_e_o_certo():
    assert saida() == 0
    assert saida([x.replace("CDDaen 0", "CDDaen 99") for x in LINHAS]) == 0


def test_o_defeito_de_fabrica_reprova_e_diz_com_quem_ficaram():
    s, texto = p.julgar(LINHAS, ANTES, SEM_NADA, {"Telanis": ["cdmyr", "cddaen2"]})
    assert s == 1 and len(texto) == 2 and all("fora dela com Telanis" in x for x in texto)


@pytest.mark.parametrize("depois, area", [
    ({**CERTO, "Player1": ["cdmyr"]}, None),                                  # falta a balada
    ({"Player1": [], p.BARDO: ["cdmyr", "cddaen2"]}, None),                   # com o bardo
    ({**CERTO, "Player1": ["cdmyr", "cdmyr", "cddaen2"]}, None),              # repetida
    (CERTO, {"Telanis": ["cdmyr"]}),                                          # uma a mais com ele
    (CERTO, {"Telanis": ["cddaen"]}),                                         # a antiga sobrou
])
def test_reprova(depois, area):
    assert saida(depois=depois, area=area) == 1


@pytest.mark.parametrize("muda", [
    {"linhas": LINHAS[:-1]}, {"antes": None}, {"depois": None}, {"antes": {"Player1": ["myrloch", "cddaen"]}},
    {"antes": {**ANTES, p.BARDO: ["myrloch"]}}, {"antes": {**ANTES, "Player1": ["cdmyr"]}}, {"linhas": [x for x in LINHAS if x != "pediu a balada"]},
    {"linhas": [x for x in LINHAS if x != "CDDaen 0"]}, {"linhas": [x for x in LINHAS if not x.startswith("CDDaen")]}, {"depois": {**SEM_NADA, p.BARDO: ["myrloch"]}},
])
def test_partida_que_nao_prova_nada_sai_2(muda):
    assert saida(**muda) == 2


def ficha(itens):
    b = bytearray(0x2D4)
    b[:8] = b"CRE V1.0"
    struct.pack_into("<II", b, 0x2BC, len(b), len(itens))
    for i in itens:
        b += i.encode().ljust(8, b"\0") + bytes(12)
    return bytes(b)


def test_le_a_mochila_de_quem_esta_na_area_do_save(tmp_path):
    f, are = ficha(["CDMYR", "CDDAEN2"]), bytearray(0x11C + 2 * 0x110)
    struct.pack_into("<IH", are, 0x54, 0x11C, 2)
    are[0x11C:0x11C + 7], are[0x22C:0x22C + 7] = b"Telanis", b"Lehland"   # o segundo ainda sem ficha guardada
    struct.pack_into("<II", are, 0x11C + 0x88, len(are), len(f))
    assert p.na_area(bytes(are) + f) == {"Telanis": ["cdmyr", "cddaen2"]}
    z = zlib.compress(bytes(are) + f)
    (tmp_path / "BALDUR.SAV").write_bytes(b"SAV V1.0" + struct.pack("<I", 11) + b"id5004.are\0" + struct.pack("<II", len(are) + len(f), len(z)) + z)
    assert p.dev.do_sav(p.do_disco(tmp_path), f"{p.AREA}.ARE") == bytes(are) + f


def test_as_fases_poem_os_dois_itens_falam_duas_vezes_e_gravam_antes_e_depois():
    t = [x for _, x in p.fases("toca?")]
    junto = "\n".join(t)
    assert "uvPede = [[toca?]]" in t[0]
    assert junto.count('"telanis",StartDialogNoSet(Player1)') == 2 and junto.count("SaveGame(1)") == 2
    assert 'GiveItemCreate("myrloch",Myself,0,0,0)' in junto and 'GiveItemCreate("cddaen",Myself,1000,0,0)' in junto
    fala = [i for i, x in enumerate(t) if "StartDialogNoSet" in x]
    grava = [i for i, x in enumerate(t) if "SaveGame" in x]
    assert grava[0] < fala[0] < fala[1] < grava[1]
    marcas = re.findall(r"log:UVREF\.(\S+)", p.PASSOS)
    assert all(any(re.search(m, f"uvLog('{x}')") or m in x for x in t) for m in marcas)


@pytest.mark.skipif(not shutil.which("luajit"), reason="sem luajit")
def test_o_lua_escolhe_o_pedido_e_sem_ele_a_ultima():
    motor = p.p.lua({"espada": p.fases("toca a balada?")}, p.FALA)
    cena = """
Infinity_GetINIValue = function() return 0 end
local agora, log, clicou = 1000, {}, nil
Infinity_GetClockTicks = function() return agora end
Infinity_Log = function(x) log[#log + 1] = x end
worldScreen = {StepDialog = function() clicou = 'passo' end, OnDialogReplyClick = function(_, m) clicou = m end}
""" + motor + """
uvPede = 'toca a balada?'
local function vez(ops) agora = agora + 1000 clicou = nil worldPlayerDialogChoices = ops uvFala() return clicou end
assert(vez({}) == 'passo')
assert(vez({{text = 'a', marker = 1}, {text = 'b', marker = 2}}) == 2)
assert(#log == 0)
assert(vez({{text = '1. toca a balada?', marker = 1}, {text = 'b', marker = 2}}) == 1)
assert(log[1] == 'UVREF pediu a balada' and uvFalas == 3 and #uvP > 20)
"""
    r = subprocess.run(["luajit", "-"], input=cena, capture_output=True, text=True, timeout=20)
    assert r.returncode == 0, r.stderr
