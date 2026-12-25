"""Testes da pintura da peça: a lógica em Lua (luajit, com um motor de mentira) e as magias."""
import struct
import subprocess
from pathlib import Path

import gerar_pintura_item as g
import icone_pintado as ip
import numpy as np
import pytest

FALSO = r"""
vars, feitos, horas, nomes = {}, {}, 0, {'Elow', 'Zé Ação'}
function Infinity_GetScriptVarInt(n) return vars[n] or 0 end
function Infinity_GetClockTicks() horas = horas + 500 return horas end
function Infinity_UpdateLuaStats() end
function Infinity_GetSelectedCharacterName() return nomes[id] end
function Infinity_GetNumCharacters() return #nomes end
function uvAparNaVaga(i) return nomes[i + 1] end
outras = 0
function uvAparTick() outras = outras + 1 return 'x' end
worldScreen, inventoryScreen = 'mundo', 'mochila'
tela = worldScreen
e = { GetActiveEngine = function() return tela end }
C = { Eval = function(_, a)
  local v, n = string.match(a, 'SetGlobal%("([^"]+)","GLOBAL",(%d+)%)')
  local mais = string.match(a, 'IncrementGlobal%("([^"]+)"')
  if v then vars[v] = tonumber(n) elseif mais then vars[mais] = (vars[mais] or 0) + 1 else feitos[#feitos + 1] = a end
end }
function veste(quem, arma, escudo, elmo)
  characters[quem] = { equipment = { weapon0 = { highlight = 0, item = { res = 'SW9' } }, weapon1 = { highlight = 3, item = arma and { res = arma } }, shield = { item = escudo and { res = escudo } }, helmet = { item = elmo and { res = elmo } } } }
end
characters, id = {}, 1
function volta() feitos = {} uvAparTick() local t = table.concat(feitos, ' ') return t end
function faz(l) for _, a in ipairs(l) do C:Eval(a) end end
uvItOrig = { ELMO = { [0] = 10, [5] = 11 }, OUTRO = { [0] = 20 }, SW1 = { [0] = 1 }, ESC = { [0] = 3 } }
uvItUnico = { ELMO = true }
uvItDes = { ELMO = 3, SW1 = 1 }
uvItIco = { ELMO = 4, SW1 = 2, SW9 = 9 }
"""


JANELA = r"""
uvPreco, uvPaleta, uvLugar, uvFila, ouro = 20, {}, {}, {}, 100
for i = 0, 255 do uvPaleta[i + 1] = i uvLugar[i] = i + 1 end
game = { GetPartyGold = function() return ouro end }
function Infinity_OnPortraitLClick(v) id = v + 1 end
function uvAparEntrega(nome, acoes, vaga, custo) uvFila[#uvFila + 1] = { nome = nome, acoes = acoes, vaga = vaga, ouro = custo } end
function entregue() local t = table.concat(uvFila[#uvFila].acoes, ' ') return t end
"""


def lua(codigo, janela=False):
    fonte = (g.FONTE / "m_uvitem.lua").read_text(encoding="utf-8") + (JANELA + (g.FONTE / "m_uvitja.lua").read_text(encoding="utf-8") if janela else "")
    r = subprocess.run(["luajit", "-"], input=FALSO + fonte + codigo, capture_output=True, text=True, timeout=20)
    assert r.returncode == 0, r.stderr
    return r.stdout.splitlines()


def test_quem_nunca_pintou_nao_paga_nada():
    assert lua("veste(1, 'SW1', 'ESC', 'ELMO') print(volta() == '', outras)") == ["true\t1"]


def test_unica_leva_a_cor_a_outro_dono_e_quem_a_tira_volta_ao_original():
    s = lua("""veste(1, 'SW1', 'ESC', 'ELMO') faz(uvItPinta('Elow', 'ELMO', { [0] = 122 }))
print(volta()) print(volta() == '')
veste(1, 'SW1', 'ESC', 'outro') print(volta())
id = 2 veste(2, nil, nil, 'ELMO') print(volta())""")
    assert 'ApplySpellRES("UVI307A",PartySlot1)' in s[0] and "ActionOverride" not in s[0] and "UVI350B" in s[0] and "UVI3Z" not in s[0]  # a parte não pintada fica na cor original
    assert "UVI1001" in s[0] and "UVI1Z" in s[0]  # os outros lugares: original e depois limpa
    assert s[0].index("UVI1001") < s[0].index("UVI1Z")
    assert s[1] == "true"  # nada mudou, nada a fazer
    assert "UVI3014" in s[2] and "UVI3Z" in s[2] and "UVI1" not in s[2] and "UVI2" not in s[2]  # só o lugar que mudou
    assert 'ApplySpellRES("UVI307A",PartySlot2)' in s[3]


def test_comum_e_de_cada_pessoa_mesmo_com_acento_no_nome():
    s = lua("""faz(uvItPinta('Zé Ação', 'SW1', { [0] = 200 })) veste(1, 'SW1') print(volta()) id = 2 veste(2, 'SW1') print(volta())
for k in pairs(vars) do print(k) end""")
    assert "UVI10C8" not in s[0] and "UVI10C8" in s[1]
    assert all(len(k) <= 32 and k.isascii() and " " not in k for k in s[2:]) and len(s) == 5


def test_voltar_ao_original_e_pintar_de_novo_valem_sem_trocar_de_peca():
    s = lua("""veste(1, nil, nil, 'ELMO') faz(uvItPinta('Elow', 'ELMO', { [0] = 5 })) volta() faz(uvItPinta('Elow', 'ELMO', { [0] = 6 })) print(volta())
faz(uvItOriginal('Elow', 'ELMO')) print(volta())""")
    assert "UVI3006" in s[0] and "UVI300A" in s[1] and "UVI3Z" in s[1]


def test_quem_morreu_e_voltou_com_as_mesmas_pecas_e_pintado_de_novo():
    s = lua("""veste(1, nil, nil, 'ELMO') veste(2, 'SW1') faz(uvItPinta('Elow', 'ELMO', { [0] = 5 })) volta() id = 2 volta() id = 1 print(volta() == '')
id = 2 for i = 1, 32 do volta() end id = 1 print(volta() ~= '', volta() == '')""")
    assert s == ["true", "true\ttrue"]


def test_fora_do_mundo_nao_mexe():
    assert lua("veste(1, nil, nil, 'ELMO') faz(uvItPinta('Elow', 'ELMO', { [0] = 5 })) tela = 'loja' print(volta() == '')") == ["true"]


def test_carregar_outra_partida_com_as_mesmas_pecas_confere_de_novo():
    s = lua("""veste(1, nil, nil, 'ELMO') faz(uvItPinta('Elow', 'ELMO', { [0] = 5 })) print(volta() ~= '', volta() == '') horas = horas + 5000 print(volta() ~= '', volta() == '')""")
    assert s == ["true\ttrue"] * 2


def test_no_inventario_acerta_quem_esta_aberto_e_confere_na_volta():
    s = lua("""veste(1, nil, nil, 'OUTRO') veste(2, nil, nil, 'ELMO') faz(uvItPinta('Elow', 'ELMO', { [0] = 5 })) volta()
tela, id = 'mochila', 2 print(volta()) print(volta() == '') tela = 'mundo' print(volta() ~= '')""")
    assert 'ApplySpellRES("UVI3005",PartySlot2)' in s[0] and s[1:] == ["true", "true"]


def test_janela_lista_so_o_que_se_pinta_cobra_por_parte_e_nao_vende_fiado():
    s = lua("""veste(1, 'SW1', 'SEMCOR', 'ELMO') uvItAbre() print(#uvItLinhas, uvItLinhas[1].res, uvItLinhas[2].res)
uvItLinha = 2 uvItEscolhe() uvItClica(6) uvItParte = 2 uvItClica(7) print(uvItCusto(), uvItPode()) uvItClica(7) print(uvItCusto()) uvItClica(7)
ouro = 30 print(uvItPode(), uvItTexto()) uvItPaga() print(#uvFila) ouro = 50 uvItPaga() print(entregue()) print(uvItOuro(), uvItCor(1), uvItCor(2), uvItPodeVoltar())""", True)
    assert s[:5] == ["2\tSW1\tELMO", "40\ttrue", "20", "false\tFaltam 10 de ouro.", "0"]
    assert s[5].startswith("TakePartyGold(40) ") and 'SetGlobal("UVI_ELMO_0","GLOBAL",6)' in s[5] and 'ApplySpellRES("UVI3506",Myself)' in s[5]
    assert s[6] == "10\t6\t7\ttrue"


def test_janela_pinta_quem_nao_volta_selecionado_e_duas_na_mesma_visita():
    s = lua("""veste(1, 'SW1') veste(2, nil, 'ESC') uvItAbre() uvItClica(6) uvItPaga() uvItOutra() print(uvItVaga, uvItPeca().res) uvItClica(9) uvItPaga()
for _, d in ipairs(uvFila) do faz(d.acoes) end print(vars.UVITEM, table.concat(feitos, ' ')) uvFila = {} uvItAbre() uvItOutra() print(uvItPodeVoltar()) uvItVolta() print(uvItOuro() == ouro, uvItPodeVoltar(), entregue())""", True)
    assert s[0] == "1\tESC" and s[1].startswith("2\t") and "UVI1005" in s[1] and "UVI2008" in s[1] and s[2] == "true"
    assert s[3].startswith("true\tfalse\t") and s[3].index("UVI2003") < s[3].index("UVI2Z")


def test_arma_guardada_se_pinta_sem_mudar_a_que_esta_na_mao():
    s = lua("""uvItOrig.SW9 = { [0] = 4 } veste(1, 'SW1') uvItAbre() print(uvItPeca().res) uvItClica(6) uvItPaga() print(entregue())""", True)
    assert s[0] == "SW9" and "UVI1005" not in s[1] and "SetGlobal" in s[1]


def test_previa_mostra_agora_e_so_a_parte_escolhida_muda_no_depois():
    s = lua("""veste(1, nil, 'ESC', 'ELMO') uvItAbre() uvItLinha = 2 uvItEscolhe() print(uvItPeca().res, uvItTemFig(false), uvItTemFig(true)) uvItClica(8)
print(uvItTemFig(true), uvItFigBam(1, false), uvItFigBam(1, true), uvItFigBam(5, true), uvItFigBam(4, true), uvItFigQuadro(1), uvItFigQuadro(5))
uvItLinha = 1 uvItEscolhe() print(uvItPeca().res, uvItTemFig(false)) uvItLinhas = {} print(uvItTemFig(false), uvItFigBam(1, true), uvItFigQuadro(2))""", True)
    assert s == ["ELMO\ttrue\tfalse", "true\tUVIF0A\tUVIF07\tUVIF0B\tUVIF17\t10\t14", "ESC\tfalse", "false\tUVIF17\t0"]


def test_figura_no_meio_dobrada_e_so_com_as_cinco_partes(monkeypatch):
    larg, alt = g.ga.TELA
    ms = [bytearray(larg * alt) for _ in range(7)]
    ms[0][5 * larg + 7], ms[5][6 * larg + 8] = 3, 9
    monkeypatch.setattr(g.ga, "mascaras", lambda b: ms)
    f = g.figura(b"")
    meio = [(x, y) for y in (78, 79) for x in (62, 63)]
    assert len(f) == 5 and {(i % larg, i // larg) for i, t in enumerate(f[0]) if t == 3} == set(meio) and sum(map(bool, f[4])) == 4 and f[4][80 * larg + 64] == 9
    ms[3][0] = 1
    with pytest.raises(ValueError):
        g.figura(b"")


def test_icone_so_ganha_cor_na_parte_pintada_e_so_na_mochila():
    s = lua("""tela = inventoryScreen veste(1, 'SW1', nil, 'ELMO') faz(uvItPinta('Elow', 'ELMO', { [5] = 122, [0] = 10 })) volta()
print(uvItIcTem('helmet', 5), uvItIcTem('helmet', 1), uvItIcTem('weapon1', 1), uvItIcTem('group3', 1), uvItIcBam('helmet', 5), uvItIcQuadro('helmet', 5))
characters[1].equipment.helmet.item.res = '' print(uvItIcTem('helmet', 5)) tela = worldScreen volta() print(next(uvItIc))""")
    assert s == ["true\tfalse\tfalse\tfalse\tUVIC7A\t19", "false", "nil"]  # cor igual à original não cobre o ícone; a peça tirada do lugar some na hora


def test_mochila_cobre_so_os_lugares_de_peca():
    m = g.mochila("""slot { name "a" area 1 2 46 46 bam X slotinfo "characters[id].equipment.helmet" }
\tslot\n\t{\n\t\tarea 3 4 46 46\n\t\tslotinfo "characters[id].equipment.group12"\n\t}
slot { area 5 6 46 46 slotinfo "characters[id].equipment.boots" }""")
    assert m.count("label") == 10 and "area 1 2 46 46" in m and m.count("ignoreEvents") == 10 and "uvItIcTem('group12',5)" in m and "boots" not in m and m.count("{") == m.count("}")
    with pytest.raises(ValueError):
        g.mochila("")


def espada(virada):
    """lâmina clara e comprida, cabo escuro e curto, na diagonal"""
    xy = np.array([(i, i + d) for i in range(40) for d in (0, 1, 2)])
    cabo = xy[:, 0] > 31 if not virada else xy[:, 0] < 8
    return xy, cabo


@pytest.mark.parametrize("virada", (False, True))
def test_reparte_acha_o_cabo_mesmo_com_a_espada_ao_contrario(virada):
    graus = {5: [(15 * i + 60,) * 3 for i in range(12)], 4: [(10 * i + 40, 4 * i + 10, 5) for i in range(12)]}
    fxy, fcabo = espada(False)
    fig = {5: (fxy[~fcabo], np.arange((~fcabo).sum()) % 12), 4: (fxy[fcabo], np.arange(fcabo.sum()) % 12)}
    xy, cabo = espada(virada)
    cor = np.array([graus[4 if c else 5][i % 12] for i, c in enumerate(cabo)])
    pref, lados = ip.reparte(cor, xy, fig, graus, True)
    parte, tom = lados[1 if pref >= 0 else -1]
    assert (pref > 0) is not virada and ((parte == 4) == cabo).mean() > 0.97
    assert np.corrcoef(tom[~cabo], cor[~cabo][:, 0])[0, 1] > 0.95 and set(tom) <= set(range(12))


def test_camadas_centram_e_encolhem_como_o_motor():
    xy = np.array([(x, y) for y in range(64) for x in range(64)])
    um = lambda n: g.camadas(np.zeros(len(n), int), np.zeros(len(n), int), n, n[:, 0].max() + 1, n[:, 1].max() + 1)  # noqa: E731
    def cheios(r):
        out, i = [], 0
        while i < len(r):
            out += [0] * (r[i + 1] + 1) if r[i] == 0 else [r[i]]
            i += 2 if r[i] == 0 else 1
        return np.array(out).reshape(g.LADO, g.LADO)
    a, b = cheios(um(xy)[0]), cheios(um(xy[(xy < 20).all(1)])[0])
    assert np.ptp(np.nonzero(a)[0]) + 1 in (41, 42, 43) and np.ptp(np.nonzero(b)[1]) + 1 in (19, 20, 21) and abs(np.nonzero(b)[0].mean() - 22.7) < 1.2


def test_menu_novo_e_botao_no_rupert():
    m = g.menus()
    assert m["UV_PECA"].count("{") == m["UV_PECA"].count("}") and "uvItPaga()" in m["UV_PECA"] and "uvItJanela" not in m["botao"]


def test_um_console_so():
    assert lua("""C = nil feitas = 0 CLUAConsole = { new = function() feitas = feitas + 1 return { Eval = function() end } end } vars.UVITEM = 1
for i = 1, 5 do veste(1, 'SW' .. i) volta() end print(feitas)""") == ["1"]


def test_as_magias_tem_o_feitio_da_janela_de_cores():
    m = g.magias()
    assert len(m) == 3 * 5 * 256 + 3 and all(len(n) <= 8 for n in m)
    b = m["UVI257A"]
    assert len(b) == len(g.ga.magia(2, 1)) and struct.unpack_from("<HBBII", b, 0x9A) == (337, 2, 0, 0x25, 7) and struct.unpack_from("<HBBII", b, 0x9A + 48) == (7, 2, 0, 0x7A, 0x25)
    assert struct.unpack_from("<H", m["UVI3Z"], 0x72 + 0x1E)[0] == 7 and len(m["UVI3Z"]) == 0x9A + 7 * 48


def test_a_tabela_e_lua_e_cabe_nome_com_cerquilha():
    t = g.tabela({"C#X": {0: 1, 5: 2}, "VAZIA": {}}, {"C#X"}, {"C#X": 7}, {"C#X": 8})
    r = subprocess.run(["luajit", "-"], input=t + "print(uvItOrig['C#X'][5], uvItUnico['C#X'], uvItOrig.VAZIA, uvItDes['C#X'], uvItIco['C#X'])", capture_output=True, text=True, timeout=20)
    assert r.stdout.split() == ["2", "true", "nil", "7", "8"] and Path(g.FONTE / "univo_item.tp2").is_file()
