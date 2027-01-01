"""m_uvapar.lua com um motor de mentira: quem veio importado leva a ficha dele, e so o que a pessoa mudou (P97, P38)"""
import shutil
import struct
import subprocess
from pathlib import Path

import equipe_padrao
import pytest

MODS = Path(__file__).resolve().parent.parent / "mods/univo_aparencia"
MOTOR = r"""
local passo, ini, corre = 0, {}, {}
createCharScreen = setmetatable({}, { __index = nil })
local mt = { GetCurrentStep = function() return passo end, OnPrerollCharacterPick = function() passo = 15 end,
  OnDoneButtonClick = function() passo = passo == 19 and 15 or passo + 1 end }
mt.__index = mt
setmetatable(createCharScreen, mt)
worldScreen, e = {}, { GetActiveEngine = function() return createCharScreen end }
function Infinity_SetINIValue(s, k, v) ini[k] = v end
function Infinity_GetINIValue(s, k, d) return ini[k] or d end
function Infinity_FetchString(t) return t end
uvPaleta, uvModelos = {}, {}
for i = 0, 255 do uvPaleta[i + 1] = i end
for i, n in ipairs({ 0x6100, 0x6301, 0x6101 }) do uvModelos[i] = { id = n, raca = n % 16, sexo = 1, tipo = 0, figs = { 1, 1, 1, 1 }, nome = 'M' .. i } end
uvHair, uvSkin, uvCloth = { [8] = 100 }, { [10] = 101 }, { [3] = 102, [58] = 57, [98] = 66 }
uvRacas, uvClasses = { Elfo = 2, Humano = 1 }, { Espadachim = 5, Lutador = 2 }
uvProntos = { Rafael = { modelo = 0x5301, M = 68, N = 66, P = 57, S = 65, L = 136, A = 68, H = 196 } }
characters = { [7] = { name = 'Rafael', race = 'Elfo', gender = 'Masculino', class = 'Espadachim', colors = { hair = -1, skin = -1, major = 58, minor = 98 } } }
id, gender, chargen, charNameEdit = 7, 2, { races = {} }, 'Rafael'
function orc() for i = 1, 5 do createCharScreen:OnDoneButtonClick() end chargen.races, chargen.class = { { id = 1, uv = { corpo = 6, pele = 9 } } }, { { id = 2 } } currentChargenRace, currentChargenClass = 1, 1 end
function etapa(n) passo = n end
function acoes() return uvFila[1] and table.concat(uvFila[1].acoes, ' ') or 'nada' end
function cor(l) return uvPaleta[uvEsc[l]] end
"""
CORPO = (MODS / "m_uvapar.lua").read_text(encoding="utf-8")


def roda(caso):
    lua = shutil.which("luajit") or shutil.which("lua")
    if not lua:
        pytest.skip("sem Lua")
    p = subprocess.run([lua, "-"], input=MOTOR + CORPO + "\nuvAparZera()\n" + caso, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return p.stdout.split("\n")[:-1]


PEGA = "createCharScreen:OnPrerollCharacterPick(1) "


def test_importado_sem_mexer_nao_entrega_nada():
    assert roda(PEGA + "uvAparAbre() print(cor('H'), cor('S'), cor('P'), cor('N'), cor('M')) uvAparPronto() uvAparAceita() print(acoes())") == ["196\t65\t57\t66\t68", "nada"]


def test_importado_entrega_so_o_que_mudou():
    assert roda(PEGA + "uvAparAbre() uvAparPinta(31) uvAparAceita() print(acoes())") == ['ApplySpellRES("UVKH1E",Myself)']


def test_corpo_fora_da_lista_nao_aparece_marcado():
    assert roda(PEGA + "uvAparAbre() print(uvLinha, uvAparNome()) uvAparModelo(1) uvAparFiltra() print(uvLinha, uvAparNome())") == ["nil\tO corpo fica como está; o boneco é só exemplo", "1\tM2"]


def test_raca_de_quem_se_criava_antes_nao_passa_ao_importado():
    assert roda("orc() uvAparAbre() uvAparPinta(5) " + PEGA + "print(uvAberta, uvImportado) uvAparAbre() print(cor('H')) uvAparAceita() print(acoes())") == ["nil\ttrue", "196", "nada"]


def test_jogo_gravado_conta_como_importado_e_criar_de_novo_desfaz():
    assert roda("etapa(19) createCharScreen:OnDoneButtonClick() print(uvImportado) etapa(0) createCharScreen:OnDoneButtonClick() print(uvImportado)") == ["true", "false"]


def test_cancelar_devolve_a_escolha_e_reabrir_a_mantem():
    assert roda(PEGA + "uvAparAbre() uvAparPinta(31) uvAparPronto() uvAparAbre() uvAparPinta(41) uvAparVolta() uvAparAceita() print(acoes())") == ['ApplySpellRES("UVKH1E",Myself)']


def test_pessoa_nova_continua_levando_tudo():
    assert roda("orc() chargen.races[1] = { id = 1 } gender = 1 uvAparAbre() uvAparAceita() print(#uvFila[1].acoes, uvFila[1].acoes[1])") == ["8\tPolymorph(24832)"]


def test_lista_dos_prontos_le_corpo_e_cores_da_ficha():
    b = bytearray(0x200)
    b[8:14] = b'Ana"X\0'
    struct.pack_into("<I", b, 0x28, 0x64)
    struct.pack_into("<I", b, 0x64 + 0x28, 0x5301)
    b[0x64 + 0x2C:0x64 + 0x33] = bytes((68, 66, 57, 65, 136, 69, 196))
    assert '["Ana\\"X"] = { modelo = 21249, M = 68, N = 66, P = 57, S = 65, L = 136, A = 69, H = 196 },' in equipe_padrao.lista_lua([bytes(b)]).decode()


def test_carregar_outro_jogo_esquece_o_que_estava_por_entregar():
    """Achado do Duet de 27/12: o pedido feito num jogo caia no save carregado depois, que tem gente com o mesmo nome"""
    import iwd2_menus  # noqa: PLC0415
    assert roda("uvAparEntrega('Rafael', { 'X' }) uvAparEntrega('Ana', { 'Y' }) uvAparCarregou(1) print(#uvFila) uvAparCarregou(0) print(#uvFila)") == ["2", "0"]
    botoes = [b for b in iwd2_menus.menus()["LOAD"].split("button\n") if "loadScreen:LoadGame(" in b]
    assert len(botoes) == 5 and all(b.index("uvAparCarregou(gameSaves.isImporting)") < b.index("loadScreen:LoadGame(") for b in botoes)
