import re
import struct
import subprocess
from pathlib import Path

import bam_foto
import gerar_tintas as t
import iwd2_ui
import pytest
from PIL import Image

MOD = Path(__file__).resolve().parent.parent / "mods/univo_aparencia"
MOTOR = r"""
nomes, dinheiro, feito, tela = { 'Ana', 'Beto' }, 100, {}, 'loja'
worldScreen, createCharScreen = 'mundo', 'criacao'
e = { GetActiveEngine = function() return tela end, SelectEngine = function(_, x) tela = x end }
game = { GetPartyGold = function() return dinheiro end }
storeScreen = { GetStoreName = function() return 9 end, OnMainDoneButtonClick = function() tela = 'mundo' end }
textos = { [1] = 'Humano', [2] = 'Elfo', [11] = 'Humano(a)', [12] = 'Elfo(a)', [3] = 'Lutador', [4] = 'Mago', [5] = 'Feminino', [6] = 'Masculino', [9] = 'Rupert: pintar ou levar a tinta' }
ini, relogio, itemDesc = {}, 0, {}
Infinity_FetchString = function(n) return textos[n] end
Infinity_GetPortraitTooltip = function(i) return nomes[i + 1] and nomes[i + 1] .. '\n10/10' end
Infinity_GetNumCharacters = function() return #nomes end
Infinity_SetINIValue = function(_, k, v) ini[k] = v end
Infinity_GetINIValue = function(_, k, p) return ini[k] or p end
Infinity_GetClockTicks = function() relogio = relogio + 1000 return relogio end
Infinity_Log = function() end
Infinity_PopMenu = function() end
Infinity_PushMenu = function(n) aberto = n uvAparAbre() end
Infinity_OnPortraitLClick = function(i) id = 71 + i end
Infinity_UpdateLuaStats = function() end
getUiString = function(x) return x end
C = { Eval = function(_, a) feito[#feito + 1] = a end }
characters = { [71] = { name = 'Ana', race = 11, gender = 5, class = 'Lutadora', colors = { hair = 3, skin = 12, major = 40, minor = 200 } },
               [72] = { name = 'Beto', race = 12, gender = 6, class = 'Mago', colors = { hair = 0, skin = 12, major = 57, minor = 47 } } }
id = 71
uvRacas, uvClasses = { [1] = 1, [2] = 2 }, { [3] = 2, [4] = 1 }
uvPaleta, uvModelos, uvHair, uvSkin, uvCloth = {}, {}, {}, {}, {}
for c = 0, 255 do uvHair[c], uvSkin[c], uvCloth[c] = c, c, c end
for c = 0, 255 do uvPaleta[c + 1] = 255 - c end
for _, n in ipairs({ 0x6110, 0x6201, 0x6100 }) do uvModelos[#uvModelos + 1] = { id = n, raca = n % 16, sexo = math.floor(n / 16) % 16 + 1, tipo = 0, figs = { 1, 2, 3, 4 }, nome = 'M' .. n } end
function cor(c) return uvLugar[c] end
"""


def lua(prova):
    codigo = MOTOR + "".join((MOD / n).read_text(encoding="utf-8") + "\n" for n in ("m_uvapar.lua", "m_uvrupe.lua")) + prova
    r = subprocess.run(["luajit", "-"], input=codigo, capture_output=True, text=True, timeout=20)
    assert r.returncode == 0, r.stderr
    return r.stdout.split("\n")[:-1]


def test_pintar_na_hora_cobra_so_o_marcado_e_na_tela_do_jogo():
    s = lua("""uvRupLoja() print(uvEsc.H == cor(3), uvEsc.P == cor(40), uvModelos[uvEsc.modelo].id == 0x6110, uvModoPode())
      uvAparParte(1) uvAparPinta(cor(250)) uvAparParte(3) uvAparPinta(cor(7)) uvAparParte(4) uvAparPinta(cor(9)) uvAparPinta(cor(9))
      print(uvModoTexto()) uvAparModelo(1) local sai = uvAparPronto() print(#feito, dinheiro) sai() print(tela) uvAparTick() print(table.concat(feito, ' ')) print(uvModo, #uvFila, ini.Ana_H, ini.Ana_N, ini.Ana_modelo)""")
    assert s[0] == "true\ttrue\ttrue\tfalse"
    assert s[1] == "Ana: 2 partes, 40 de ouro. A equipe tem 100."
    assert s[2:4] == ["0\t100", "mundo"]
    assert s[4] == 'ActionOverride(PartySlot1,TakePartyGold(40)) ActionOverride(PartySlot1,ApplySpellRES("UVKHFA",Myself)) ActionOverride(PartySlot1,ApplySpellRES("UVKP07",Myself))'
    assert s[5] == "nil\t0\t250\tnil\tnil"


def test_levar_a_tinta_da_o_frasco_certo_e_desconta_o_que_esta_na_fila():
    s = lua("""uvRupLoja() uvRupOutra() print(uvAparNaVaga(uvModo.vaga), uvModelos[uvEsc.modelo].id == 0x6201)
      for p = 1, 3 do uvAparParte(p) uvAparPinta(cor(p == 2 and 5 or 100 + 40 * (p - 1))) end uvRupLeva() print(uvModoTexto()) print(uvModoPode(), uvModoCancela())
      for p = 1, 3 do uvAparParte(p) uvAparPinta(cor(90)) end print(uvModoPode(), uvModoTexto()) uvRupLeva() uvAparVolta()() uvAparTick() print(table.concat(feito, ' '))""")
    assert s[0] == "Beto\ttrue"
    assert s[1] == "Tinta na mochila de Beto. 20 de ouro por parte. A equipe tem 40."
    assert s[2:4] == ["false\tSair", "false\tBeto: 3 partes, 60 de ouro. Faltam 20."]
    assert re.findall(r'"(\w+#?\w+)"', s[4]) == ["JL#PF100", "UVTS05", "UVTPB4"] and s[4].count("PartySlot2") == 4 and "TakePartyGold(60)" in s[4]


def test_usar_a_tinta_so_muda_a_parte_dela_e_cancelar_nao_gasta():
    s = lua("""tela = 'inv' itemDesc = { mode = 0, item = { res = 'JL#PC040', identified = 1 } } print(uvTinta()) uvTintaUsa()
      uvAparParte(1) uvAparPinta(5) print(uvModoTexto(), uvModoPode(), uvEsc.L == cor(40)) print(uvAparVolta()) print(#uvFila, uvModo)
      uvTintaUsa() uvAparPronto()() uvAparTick() print(tela, table.concat(feito, ' '))
      itemDesc.item.res = 'POTN08' print(uvTinta()) itemDesc.item.res = 'JL#PA001' itemDesc.mode = 2 print(uvTinta())""")
    assert s[0] == "true"
    assert s[1] == "Esta tinta muda: Couro. Cancelar guarda a tinta.\ttrue\ttrue"
    assert s[3] == "0\tnil"
    assert s[4] == 'mundo\tActionOverride(PartySlot1,DestroyItem("JL#PC040")) ActionOverride(PartySlot1,ApplySpellRES("UVKL28",Myself))'
    assert s[5:] == ["false", "false"]


def test_inventario_sabe_a_raca_e_so_entrega_o_que_mudou():
    s = lua("""tela = 'inv' Infinity_PushMenu('CHARACTER_COLOR') print(uvModo, uvTodas, #uvVistos, uvEsc.N == cor(200))
      uvAparParte(4) uvAparPinta(cor(1)) print(uvAparPronto()) tela = 'mundo' uvAparTick() print(table.concat(feito, ' '))""")
    assert s == ["nil\tfalse\t1\ttrue", "", 'ActionOverride(PartySlot1,ApplySpellRES("UVKN01",Myself))']


def test_lua_e_gerador_dao_o_mesmo_nome_a_cada_tinta():
    s = lua("for _, p in ipairs(uvPartes) do for c = 0, 255 do local n = uvTintaItem(p[1], c) local q, d = uvTintaQual(n) assert(q == p[1] and d == c) print(p[1], c, n) end end")
    assert len(s) == 7 * 256
    for x in s:
        p, c, n = x.split("\t")
        assert n == t.nome(p, int(c))


def test_nome_da_loja_no_lua_e_no_tp2():
    n = re.search(r"uvRupertLoja = '(.*?)'", (MOD / "m_uvrupe.lua").read_text(encoding="utf-8"))[1]
    assert f"~{n}~" in (MOD / "univo_aparencia.tp2").read_text(encoding="utf-8")


def test_item_nao_tem_o_que_beber():
    molde = bytearray(0xDA)
    struct.pack_into("<IH", molde, 0x64, 0x72, 1)
    b = t.item(bytes(molde), 200)
    assert len(b) == 0x72 and struct.unpack_from("<H", b, 0x68)[0] == 0 and b[0x3A:0x42] == b"UVTIC8\0\0"


def test_icone_novo_pinta_so_o_que_muda_de_um_frasco_para_outro():
    pal = [[((n * 90 + 20 * d) % 256, 20 * d, 255 - 20 * d) for d in range(12)] for n in range(3)]
    ims = []
    for n in range(3):
        im = Image.new("RGBA", (3, 1), (9, 9, 9, 255))
        im.putpixel((1, 0), (*pal[n][7], 255))
        im.putpixel((2, 0), (0, 0, 0, 0))
        ims.append([im])
    m = t.aprende(pal, ims)
    assert m == [{1: 7}]
    novo = t.pinta(ims[0][0], m[0], [(d, d, d) for d in range(12)])
    assert list(novo.get_flattened_data()) == [(9, 9, 9, 255), (7, 7, 7, 255), (0, 0, 0, 0)]
    b = iwd2_ui.gravar_bam([[(novo, 17, 16)]])
    assert t.centros(b) == [(17, 16)] and bam_foto.ciclos(b) == [[0]]


def test_ordem_das_cores_e_a_do_motor():
    """pares (posicao no Lua, cor na ficha do save) medidos com o Abdel e a Imoen em 24/12/2026"""
    jogo = Path.home() / "Jogos/_prova-iwd2ui"
    if not (jogo / "BaldursGateII").is_file():
        pytest.skip("sem a copia do jogo")
    o = t.ordens(jogo)
    assert [o["hair"][i] for i in (8, 4)] == [2, 4]
    assert [o["skin"][i] for i in (10, 17)] == [84, 157]
    assert [o["cloth"][i] for i in (3, 86, 98, 115)] == [47, 132, 66, 151]
    assert [len(o[n]) for n in ("hair", "skin", "cloth")] == [33, 52, 126]
