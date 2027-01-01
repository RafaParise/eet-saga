"""m_uvtale.lua com um motor de mentira: quem pode pegar o que, quantos faltam, e o pedido ate o espelho confirmar (P89)"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_pericias as gp  # noqa: E402
import gerar_talentos as g  # noqa: E402

LUA = (Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/m_uvtale.lua").read_text(encoding="utf-8")
MOTOR = r"""
glob, retratos = { UVQVEZ = 1 }, { 'Abdel', 'Imoen' }
worldScreen, tela = {}, nil
e = { GetActiveEngine = function() return tela or worldScreen end }
function Infinity_GetScriptVarInt(n) return glob[n] or 0 end
function Infinity_GetNumCharacters() return #retratos end
function Infinity_GetPortraitTooltip(i) return retratos[i + 1] and retratos[i + 1] .. '\nVida: 10' end
function Infinity_FetchString(t) return t end
uvRacas = { ['Humano(a)'] = 1, ['Anão'] = 4, Elfo = 2 }
uvClasses = { Guerreiro = 2, Lutador = 2, ['Bárbaro'] = 2, Mago = 1, ['Ladrão'] = 4, Druida = 11, Paladino = 6, Bardo = 5, ['Clérigo'] = 3 }
uvFila = {}
function uvAparTick() return 'velho' end
function uvAparEntrega(nome, acoes, vaga) uvFila[#uvFila + 1] = { nome = nome, acoes = acoes, vaga = vaga } end
function ficha(nome, classes, mais)
  local c = { name = nome, race = 'Humano(a)', classlevel = {}, proficiencies = { baseTHAC0 = { current = 20 }, weapons = { current = '' } }, attr = {} }
  for _, a in ipairs({ 'str', 'dex', 'con', 'int', 'wis', 'cha' }) do c.attr[a] = { base = 10, current = 18 } end
  for i, k in ipairs({ 'first', 'second', 'third' }) do if classes[i] then c.classlevel[k] = { details = classes[i][1] .. ': Nível ' .. classes[i][2] .. '\nExperiência: 99' } end end
  for k, v in pairs(mais or {}) do if c.attr[k] then c.attr[k].base = v else c[k] = v end end
  return c
end
function volta() for _, v in ipairs({ 1, 2, 3, 4, 5, 6, 1 }) do glob.UVQVEZ = v uvAparTick() uvAparTick() end end -- o roteiro da a volta nas vagas
function tal(n) for i, t in ipairs(uvTal) do if t.n == n then return t, i end end end
function clica(n, coluna) for l, i in ipairs(uvTalVistos) do if uvTal[i].n == n then uvTalClica(l, coluna or 2) return l end end end
currentID = 7
"""


def roda(caso):
    lua = shutil.which("luajit") or shutil.which("lua")
    if not lua:
        pytest.skip("sem Lua")
    p = subprocess.run([lua, "-"], input=MOTOR + g.dados_lua() + gp.dados_lua() + LUA + "\n" + caso, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return p.stdout.split("\n")[:-1]


@pytest.mark.parametrize("classes, quantos", [
    ("{'Druida', 1}", 1), ("{'Druida', 3}", 2), ("{'Druida', 5}", 2), ("{'Druida', 30}", 11), ("{'Druida', 40}", 11),
    ("{'Lutador', 1}", 2), ("{'Guerreiro', 6}", 3 + 4), ("{'Bárbaro', 6}", 3), ("{'Mago', 5}", 2 + 2), ("{'Ladrão', 13}", 5 + 2),
    ("{'Guerreiro', 6}, {'Mago', 5}", 3 + 4 + 2)])  # multiclasse: o nivel da maior, e o que cada classe da
def test_quantos_talentos(classes, quantos):
    assert roda(f"characters = {{ [7] = ficha('Abdel', {{ {classes} }}) }} volta() print(uvTalDevidos(characters[7]), uvTalRestam())") == [f"{quantos}\t{quantos}"]


@pytest.mark.parametrize("n, pessoa, falta", [
    (13, "{'Druida', 1}", "Destreza 13"), (13, "{'Druida', 1}}, {dex = 13", ""),
    (7, "{'Druida', 1}}, {race = 'Elfo'", "humano ou anão"), (7, "{'Druida', 1}}, {race = 'Anão'", ""),
    (11, "{'Ladrão', 9}", "ladrão de nível 10"), (11, "{'Ladrão', 10}", ""), (20, "{'Lutador', 5}", "bárbaro"), (20, "{'Bárbaro', 5}", ""),
    (33, "{'Paladino', 2}", "clérigo ou paladino"), (33, "{'Paladino', 3}", ""), (0, "{'Mago', 6}", "lançar magias de 4º círculo"), (0, "{'Mago', 7}", ""),
    (68, "{'Lutador', 9}", "lançar magias"), (28, "{'Bardo', 9}}, {proficiencies = {baseTHAC0 = {current = 10}}", "lançar magias divinas"),
    (30, "{'Lutador', 5}", "TAC0 12 ou melhor"), (59, "{'Druida', 2}", "só no primeiro nível"),
    (45, "{'Lutador', 5}}, {proficiencies = {weapons = {current = 'Adaga ++\\nMachado +'}}", "duas estrelas em 2 armas"),
    (45, "{'Lutador', 5}}, {proficiencies = {weapons = {current = 'Adaga ++\\nMachado +++'}}", "")])
def test_o_que_falta(n, pessoa, falta):
    assert roda(f"characters = {{ [7] = ficha('Abdel', {{ {pessoa} }}) }} print(table.concat(uvTalFalta(tal({n}), characters[7]), '; '))") == [falta]


ABRE = "characters = { [7] = ficha('Abdel', { {'Lutador', 1} }, {dex = 14}) } volta() uvTalAbre() "


def test_marca_entrega_e_espera_o_espelho():
    assert roda(ABRE + """print(uvTalTitulo()) clica(16) clica(69) print(uvTalTitulo(), uvTalBotao()) clica(12) print(uvTalMarcado[12]) uvTalPronto()
print(table.concat(uvFila[1].acoes, ' '), uvFila[1].vaga) uvTalAbre() print(uvTalTem(16), uvTalTem(69), uvTalRestam())
uvFila, glob.UVQP1 = {}, 1 print(uvTalTem(16)) glob.UVQE116, glob.UVQE169, glob.UVQP1 = 1, 1, 0 print(uvTalTem(16), uvTalRestam())""") == [
        "2 talentos a escolher", "Nenhum talento a escolher\tPerícias (6)", "nil",
        'ApplySpellRES("UVQ691",Myself) ApplySpellRES("UVQ161",Myself) SetGlobal("UVQP1","GLOBAL",1)\t0', "1\t1\t0", "1", "1\t0"]


def test_pedido_de_um_jogo_que_foi_trocado_cai_sozinho():
    assert roda(ABRE + "clica(16) uvTalPronto() uvFila = {} glob.UVQP1 = 0 print(uvTalTem(16), uvTalRestam())") == ["0\t2"]


def test_mais_e_menos_da_linha():
    assert roda(ABRE + """glob.UVQE169 = 1 local l = clica(69) print(uvTalMarcado[69], uvTalAcoes()[1], uvTalNome(l), uvTalGrau(l), uvTalGraus(l), uvTalPodeMais(l), uvTalPodeMenos(l))
clica(69, 1) print(uvTalMarcado[69]) clica(69, 3) print(uvTalMarcado[69], uvTalPodeMenos(l), uvTalGrau(l)) clica(69, 3) print(uvTalGrau(l), uvTalMudou(), uvTalDela()[1])""") == [
        '1\tApplySpellRES("UVQ692",Myself)\tDureza\t2\t5\tfalse\ttrue', "1", "nil\tfalse\t1", "1\tfalse\tDureza +"]


def test_dois_de_mesmo_nome_vale_a_vida_do_balao():
    assert roda("retratos = { 'Abdel', 'Abdel' } function Infinity_GetPortraitTooltip(i) return 'Abdel\\nVida: ' .. (i + 1) .. '0 / 40' end "
                "characters = { [7] = { name = 'Abdel', HP = { current = 20, max = 40 } } } print(uvTalAchaVaga('Abdel')) characters[7].HP.current = 33 print(uvTalAchaVaga('Abdel'))") == ["2", "1"]


def test_trocar_a_ordem_com_o_jogo_pausado_nao_engana():
    """a vez para na vaga 2 (pausa) e as duas trocam de lugar: nem uma nem outra conta como lida ate a volta seguinte"""
    assert roda(ABRE + "uvTalLidoDe = {} glob.UVQVEZ = 2 uvAparTick() retratos = { 'Imoen', 'Abdel' } for _ = 1, 9 do uvAparTick() end print(uvTalCerto()) glob.UVQVEZ = 3 uvAparTick() print(uvTalCerto()) "
                "volta() print(uvTalCerto())") == ["false", "false", "true"]


def test_depois_de_trocar_a_ordem_so_vale_na_volta_seguinte():
    assert roda(ABRE + "glob.UVQE116 = 1 print(uvTalCerto()) retratos = { 'Imoen', 'Abdel' } print(uvTalCerto(), uvTalRestam(), uvTalTitulo()) volta() print(uvTalCerto(), uvTalTem(16))") == [
        "true", "false\t0\tLendo os talentos da equipe...", "true\t0"]


def test_so_os_que_pode_e_o_texto_diz_o_que_falta():
    x = roda(ABRE + "uvTalSoPode = true uvTalFiltra() for _, i in ipairs(uvTalVistos) do assert(uvTalEstado(uvTal[i]) == 'pode') end print(#uvTalVistos > 5) uvTalSoPode = false uvTalFiltra() "
             "uvTalLinha = select(2, tal(20)) print((string.gsub(uvTalTexto(), '\\n', '|')))")
    assert x[0] == "true" and x[1].endswith("||Falta: bárbaro.")


def test_trocar_o_filtro_nao_troca_o_talento_escolhido():
    """Achado do Duet de 27/12: a linha e uma posicao na lista mostrada; refeita a lista, ela apontava para outro talento"""
    pega = "local function escolhido() return uvTalLinha and uvTal[uvTalVistos[uvTalLinha]].n or 'nada' end local pode, falta "
    pega += "for _, t in ipairs(uvTal) do local x = uvTalEstado(t) == 'pode' if x then pode = t.n elseif not pode and not falta then falta = t.n end end assert(pode and falta) "
    assert roda(ABRE + pega + "clica(pode, 1) print(escolhido() == pode) uvTalSoPode = true uvTalFiltra() print(escolhido() == pode, #uvTalVistos < #uvTal) uvTalSoPode = false uvTalFiltra() print(escolhido() == pode) "
                "clica(falta, 1) uvTalSoPode = true uvTalFiltra() print(escolhido())") == ["true", "true\ttrue", "true", "nada"]


def test_sem_ponto_o_filtro_desliga_e_mostra_os_que_ela_tem():
    assert roda(ABRE + "uvTalSoPode = true glob.UVQE169 = 2 uvTalFiltra() print(uvTalRestam(), #uvTalVistos, uvTal[uvTalVistos[1]].n) uvTalAbre() print(uvTalSoPode, #uvTalVistos == #uvTal)") == ["0\t1\t69", "false\ttrue"]


def test_a_fila_da_aparencia_continua_igual():
    assert roda("print(uvAparTick())") == ["velho"]


def test_os_menus_chamam_so_funcao_que_existe():
    import re  # noqa: PLC0415
    import iwd2_menus  # noqa: PLC0415
    import iwd2_talentos  # noqa: PLC0415
    dois = iwd2_menus.menus()
    for texto in (dois["UV_TALENTOS"], dois["CHARACTER"], iwd2_talentos.escura(), iwd2_talentos.ARQUIVOS["talentosbotao.menu"]()):
        chama = set(re.findall(r"(uv(?:Tal|Per)[A-Z]\w+)\(", texto))
        assert chama and chama <= set(re.findall(r"function (uv(?:Tal|Per)\w+)", LUA))
        assert texto.count("{") == texto.count("}")
    for n, f in iwd2_talentos.ARQUIVOS.items():
        assert (iwd2_talentos.LIB / n).read_text(encoding="utf-8") == f()


def test_nome_de_poder_cabe_no_instalador():
    assert g.textos() and all(g.fala(a) and g.fala(b) for a, b in g.textos().values())


@pytest.mark.parametrize("quem, pontos", [
    ("{'Ladrão', 1}", 4 * 4 + 2), ("{'Ladrão', 5}", 4 * 8 + 6), ("{'Lutador', 1}", 4 + 2), ("{'Lutador', 1}}, {int = 6", 4 + 2), ("{'Mago', 3}}, {int = 18, race = 'Elfo'", 5 * 6),
    ("{'Bárbaro', 2}}, {race = 'Elfo'", 2 * 5), ("{'Guerreiro', 6}, {'Ladrão', 7}}, {race = 'Elfo'", 4 * 10), ("{'Ladrão', 40}}, {race = 'Elfo'", 4 * 33)])
def test_pontos_de_pericia(quem, pontos):
    assert roda(f"characters = {{ [7] = ficha('Abdel', {{ {quem} }}) }} volta() print(uvPerDevidos(characters[7]), uvPerRestam())") == [f"{pontos}\t{pontos}"]


@pytest.mark.parametrize("n, quem, regra", [
    (10, "{'Ladrão', 5}", "1\t8"), (10, "{'Mago', 5}", "nil\t0"), (7, "{'Mago', 5}", "2\t4"), (7, "{'Lutador', 5}", "1\t8"), (15, "{'Bárbaro', 5}", "1\t8"), (15, "{'Lutador', 5}", "2\t4"),
    (10, "{'Guerreiro', 9}, {'Ladrão', 5}", "1\t8"), (4, "{'Guerreiro', 9}, {'Clérigo', 5}", "1\t12"), (6, "{'Bardo', 5}", "nil\t0"), (2, "{'Ladrão', 40}", "1\t33")])
def test_custo_e_teto_da_pericia(n, quem, regra):
    assert roda(f"characters = {{ [7] = ficha('Abdel', {{ {quem} }}) }} for _, p in ipairs(uvPer) do if p.n == {n} then print(uvPerRegra(p, characters[7])) end end") == [regra]


def test_marca_pericia_ate_o_teto_e_entrega_junto_com_o_talento():
    assert roda("""characters = { [7] = ficha('Abdel', { {'Ladrão', 1} }, {race = 'Elfo'}) } volta() uvTalAbre() print(uvPerAba, uvPerRestam())
local function linha(n) for i, p in ipairs(uvPer) do if p.n == n then return i end end end
for _ = 1, 9 do uvPerClica(linha(10), 2) end print(uvPerValor(linha(10)), uvPerRestam(), uvPerPodeMais(linha(10)), uvPerPodeMenos(linha(10)))
uvPerClica(linha(8), 2) uvPerClica(linha(8), 2) uvPerClica(linha(8), 2) print(uvPerValor(linha(8)), uvPerRestam()) uvPerClica(linha(8), 3) print(uvPerValor(linha(8)), uvPerRestam())
clica(69) uvTalPronto() print(table.concat(uvFila[1].acoes, ' ')) print(uvPerTem(10), uvPerRestam(), uvPerValor(linha(10))) uvFila = {} print(uvPerTem(10))
glob.UVPE110, glob.UVPE108 = 4, 1 print(uvPerTem(10), uvPerRestam()) print(table.concat(uvPerDela(), '; '))""") == [
        "false\t16", "4\t12\tfalse\ttrue", "2\t8", "1\t10", 'ApplySpellRES("UVQ691",Myself) ApplySpellRES("UVP1004",Myself) ApplySpellRES("UVP0801",Myself) SetGlobal("UVQP1","GLOBAL",1)', "4\t10\t4", "0", "4\t10", "Abrir Trancas: 4; Conhecimento Arcano: 1"]


def test_empatia_passa_por_todos_os_pontos_que_dao_uso():
    assert roda("characters = { [7] = ficha('Abdel', { {'Druida', 1} }) } volta() uvTalAbre() for i, p in ipairs(uvPer) do if p.n == 1 then uvPerClica(i, 2) uvPerClica(i, 2) end end print(table.concat(uvPerAcoes(), ' '))") == [
        'ApplySpellRES("UVP0101",Myself) ApplySpellRES("UVP0102",Myself)']
